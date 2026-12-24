"""Educational browser for the fixed Kvasir v1 retrieval experiment."""
import json
import pandas as pd
from PIL import Image
import streamlit as st
import streamlit.components.v1 as components

from src.dataset import ROOT, REFERENCE, partition
from src.previews import SIZE, SIDE
from src.retrieval import SCENARIOS, CUTOFFS

RESULTS = ROOT / "results/reproduced"
SHEETS = ROOT / "assets/sheets"
HAS_PREVIEWS = all((SHEETS / f"{n:02d}.webp").is_file() for n in range(40))
NAMES = ["S1 · Joint HSV", "S2 · Channel-wise HSV", "S3 · Frozen ResNet-50",
         "S4 · Joint HSV + ResNet-50", "S5 · Channel-wise HSV + ResNet-50"]
METHODS = dict(zip(NAMES, SCENARIOS))
CODES = {name: f"S{i}" for i, name in enumerate(SCENARIOS, 1)}

st.set_page_config(page_title="Kvasir | Image retrieval", layout="wide")


@st.cache_data
def tables():
    keys, mask = partition()
    top = pd.read_csv(RESULTS / "top20.csv").set_index(["scenario", "query"]).sort_index()
    per_query = pd.read_csv(RESULTS / "per_query.csv").set_index(["scenario", "query"])
    return keys, mask, top, per_query


@st.cache_data(max_entries=160)
def preview(index):
    number, offset = divmod(int(index), SIDE**2)
    x, y = (offset % SIDE) * SIZE, (offset // SIDE) * SIZE
    with Image.open(ROOT / f"assets/sheets/{number:02d}.webp") as sheet:
        return sheet.crop((x, y, x + SIZE, y + SIZE))


def display_label(label):
    return label.replace("-", " ").capitalize()


def local_gallery(paths):
    """Let the viewer render the study files locally without a server upload."""
    page = (ROOT / "local_gallery.html").read_text(encoding="utf8")
    safe = json.dumps(paths).replace("<", "\\u003c")
    html = page.replace("__FILES__", safe)
    if hasattr(st, "iframe"):
        st.iframe(html, height=340)
    else:
        components.html(html, height=340, scrolling=True)


def retrieval():
    keys, mask, top, per_query = tables()
    labels = [key.split("/")[0] for key in keys]
    a, b, c, d = st.columns([1.3, 1, 1.65, .75])
    label = a.selectbox("Query class", sorted(set(labels)), format_func=display_label)
    options = [i for i, flag in enumerate(mask) if flag and labels[i] == label]
    q = b.selectbox("Query image", options, format_func=lambda i: f"ID {i:04d}")
    scenario = METHODS[c.selectbox("Feature representation", NAMES, index=4)]
    k = d.selectbox("Top K", CUTOFFS, index=1)
    selected = top.loc[(scenario, q)].sort_values("rank").head(k).copy()
    record = per_query.loc[(scenario, q)]
    with st.container(border=True):
        image, caption, prec, recall, ap = st.columns([1, 2.2, 1.1, 1.1, 1.1])
        if HAS_PREVIEWS:
            image.image(preview(q), width=112)
        else:
            image.caption("Query ID")
            image.subheader(f"{q:04d}")
        caption.caption("QUERY  /  " + CODES[scenario])
        caption.markdown(f"**{display_label(label)}**")
        caption.caption(f"{int(selected.relevant.sum())} of {k} results share the query label.")
        prec.metric(f"Precision@{k}", f"{record[f'P@{k}']:.4f}")
        recall.metric(f"Recall@{k}", f"{record[f'R@{k}']:.4f}")
        ap.metric("Full-gallery AP", f"{record['AP']:.4f}")
    st.subheader("Ranked gallery")
    st.caption("Ordered by cosine similarity. A match means the folder labels agree.")
    if not HAS_PREVIEWS:
        st.caption("This public view contains ranking records only. To inspect images, select "
                   "your extracted Kvasir v1 folder below. Files remain in this browser. "
                   "Select the folder again after changing a query.")
        local_gallery([keys[q]] + [keys[i] for i in selected.gallery])
    for start in range(0, k, 5):
        columns = st.columns(5)
        for column, row in zip(columns, selected.iloc[start:start+5].itertuples()):
            with column:
                if HAS_PREVIEWS:
                    st.image(preview(row.gallery), width=140)
                else:
                    st.caption(f"Gallery ID {row.gallery:04d}")
                st.markdown(f"**{row.rank:02d}** · {row.cosine:.4f}")
                st.caption(display_label(labels[row.gallery]))
                st.markdown(":green[Match]" if row.relevant else ":orange[Different label]")
    selected["query_file"] = keys[q]
    selected["gallery_file"] = [keys[i] for i in selected.gallery]
    st.download_button("Download this ranking", selected.reset_index().to_csv(index=False),
                       f"{CODES[scenario]}-query-{q}-top-{k}.csv", mime="text/csv")


def comparison():
    source = st.radio("Evidence", ["Original Colab run", "CPU reproduction"], horizontal=True)
    folder = REFERENCE if source.startswith("Original") else RESULTS
    df = pd.read_csv(folder / "retrieval_metrics.csv")
    df["Model"] = df.scenario.map(CODES)
    overall = df[df.scope == "overall"].set_index("Model").drop(columns=["scope", "class", "scenario"])
    st.subheader("Performance across 800 queries")
    st.dataframe(overall.style.format("{:.5f}").highlight_max(color="#bce9dd"), width="stretch")
    left, right = st.columns([1, 1.6])
    metric = left.selectbox("Metric", ["mAP", "P@5", "P@10", "P@20", "R@5", "R@10", "R@20"])
    left.bar_chart(overall[[metric]], color="#12685c", height=290)
    grid = df[df.scope == "class"].pivot(index="class", columns="Model", values=metric)
    right.markdown("**By query class**")
    right.dataframe(grid.style.format("{:.4f}").highlight_max(axis=1, color="#bce9dd"), width="stretch")
    st.caption(" · ".join(NAMES))
    st.write("The original S5 run achieved the highest mAP. At rank five, S3 retrieved one more "
             "relevant result across 4,000 positions. The two measures describe different ranking depths.")
    for filename, title in [("retrieval_metrics.csv", "All metrics"),
                            ("class_metrics_K10.csv", "Class counts at K = 10"),
                            ("split_manifest.csv", "Partition manifest")]:
        path = REFERENCE / filename if filename.startswith("split") else folder / filename
        st.download_button(title, path.read_bytes(), filename, mime="text/csv")


def methods():
    st.subheader("Study design")
    st.write("Can channel-wise colour frequencies improve retrieval when combined with frozen "
             "ResNet-50 features? All five representations use the same 800 queries and 3,200 "
             "gallery images. Each class contributes 100 queries and 400 gallery images. Four "
             "byte-identical pairs remain intact within partitions. Patient independence is unknown.")
    st.table(pd.DataFrame({"Representation": NAMES, "Dimensions": [1024, 32, 2048, 3072, 2080]}))
    st.write("The joint histogram counts combinations of 16 hue, 8 saturation and 8 value bins. "
             "The marginal descriptor concatenates three independent histograms. Fusion joins "
             "two unit vectors and normalizes the result. Each branch contributes half of the "
             "cosine score. No labels enter the ranking function.")
    st.markdown("**Precision@K** divides relevant hits by K. **Recall@K** divides those hits by 400. "
                "**AP** averages precision at all relevant ranks in the complete gallery. "
                "**mAP** averages AP over queries. Label agreement cannot establish clinical equivalence.")
    st.write("The explorer uses stored CPU rankings. A separate table retains the original T4 "
             "results. The study changed histogram structure and dimensionality together, so "
             "it cannot isolate a causal effect of dimension alone.")
    st.link_button("Source and reproduction instructions",
                   "https://github.com/kayeprojects/kvasir-medical-image-retrieval")


st.caption("KVASIR V1   /   CONTENT-BASED IMAGE RETRIEVAL")
st.title("Endoscopic image retrieval")
st.markdown("Explore visual similarity across **4,000 images** and **eight classes**. "
            "Research and education only. This demonstration has no diagnostic use.")
page = st.radio("View", ["Retrieval", "Results", "Methodology"], horizontal=True, label_visibility="collapsed")
{"Retrieval": retrieval, "Results": comparison, "Methodology": methods}[page]()
st.divider()
st.caption("Study data from [Kvasir v1](https://datasets.simula.no//kvasir/). "
           "K. Pogorelov et al., [KVASIR: A Multi-Class Image Dataset for Computer Aided "
           "Gastrointestinal Disease Detection](https://doi.org/10.1145/3083187.3083212), MMSys 2017. "
           "Research and educational use only. Other uses require prior written permission.")
