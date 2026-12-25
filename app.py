"""Educational browser for the fixed Kvasir v1 retrieval experiment."""
import json
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
import zipfile
import streamlit as st
import streamlit.components.v1 as components

from src.dataset import ROOT, REFERENCE, partition
from src.archive_images import picture
from src.retrieval import SCENARIOS, CUTOFFS
from src.ui import header, section, tile

RESULTS = ROOT / "results/reproduced"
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


def load_picture(item):
    index, key = item
    try:
        return index, picture(index, key)
    except (OSError, EOFError, ValueError, KeyError, TypeError, zipfile.BadZipFile):
        return index, None


@st.dialog("Image comparison", width="large")
def compare_images(images, labels, q, row):
    for panel, index in zip(st.columns(2), (q, row.gallery)):
        with panel:
            tile(images[index], index, display_label(labels[index]),
                 row.rank if index != q else None, row.cosine if index != q else None)
    st.caption("Query and match share a dataset label." if row.relevant
               else "Query and match have different dataset labels.")


def retrieval():
    keys, mask, top, per_query = tables()
    labels = [key.split("/")[0] for key in keys]
    left, right = st.columns([3, 7], gap="medium")
    with left, st.container(key="queryrail"):
        section("Query image", "800 queries")
        query_slot = st.empty()
        label = st.selectbox("Query class", sorted(set(labels)), format_func=display_label)
        options = [i for i, flag in enumerate(mask) if flag and labels[i] == label]
        q = st.selectbox("Query image ID", options, format_func=lambda i: f"ID {i:04d}")
        scenario = METHODS[st.selectbox("Feature representation", NAMES, index=4)]
        k = st.selectbox("Top K", CUTOFFS, index=1)
        selected = top.loc[(scenario, q)].sort_values("rank").head(k).copy()
        record = per_query.loc[(scenario, q)]
        ids = [q, *selected.gallery]
        with ThreadPoolExecutor(max_workers=6) as pool:
            images = dict(pool.map(load_picture, [(i, keys[i]) for i in ids]))
        with query_slot.container():
            tile(images[q], q, display_label(label))
            st.markdown('<a class="lab-jump" href="#ranked-gallery">View ranked images ↓</a>',
                        unsafe_allow_html=True)
        section("Query performance", CODES[scenario])
        metrics = [(f"P@{k}", record[f"P@{k}"]), (f"R@{k}", record[f"R@{k}"]), ("AP", record["AP"])]
        cells = "".join(f'<div><span class="lab-small">{name}</span><strong>{value:.4f}</strong></div>'
                        for name, value in metrics)
        st.markdown(f'<div class="lab-metrics">{cells}</div>', unsafe_allow_html=True)
        st.caption(f"{int(selected.relevant.sum())} of {k} share the query label. Recall uses 400 "
                   "relevant gallery images. AP uses the full ranking.")
        selected["query_file"] = keys[q]
        selected["gallery_file"] = [keys[i] for i in selected.gallery]
        st.download_button("Download ranking CSV", selected.reset_index().to_csv(index=False),
                           f"{CODES[scenario]}-query-{q}-top-{k}.csv", mime="text/csv")
    with right, st.container(key="gallery"):
        section("Ranked gallery", f"Top {k} / 3,200")
        if any(data is None for data in images.values()):
            with st.expander("Open a local Kvasir folder to view missing previews"):
                local_gallery([keys[i] for i in ids])
        with st.container(key="matches"):
            for row in selected.itertuples():
                with st.container(key=f"tile_{row.rank}"):
                    tile(images[row.gallery], row.gallery, display_label(labels[row.gallery]), row.rank, row.cosine)
                    if st.button(f"Compare #{row.rank:02d} \u2197", key=f"compare_{row.rank}"):
                        compare_images(images, labels, q, row)


def comparison():
    source = st.radio("Evidence", ["Original Colab run", "CPU reproduction"], horizontal=True)
    folder = REFERENCE if source.startswith("Original") else RESULTS
    df = pd.read_csv(folder / "retrieval_metrics.csv")
    df["Model"] = df.scenario.map(CODES)
    overall = df[df.scope == "overall"].set_index("Model").drop(columns=["scope", "class", "scenario"])
    with st.container(key="results-table"):
        st.subheader("Performance across 800 queries")
        st.caption("The highest value in each column is highlighted.")
        st.dataframe(overall.style.format("{:.5f}").highlight_max(color="#e0e9ff"), width="stretch")
    left, right = st.columns([1, 1.6])
    with left, st.container(key="chart"):
        st.subheader("Compare representations")
        metric = st.selectbox("Metric", ["mAP", "P@5", "P@10", "P@20", "R@5", "R@10", "R@20"])
        st.bar_chart(overall[[metric]], color="#2458d3", height=300)
    grid = df[df.scope == "class"].pivot(index="class", columns="Model", values=metric)
    with right, st.container(key="class-table"):
        st.subheader("Performance by class")
        st.caption("Each row highlights its highest value.")
        st.dataframe(grid.style.format("{:.4f}").highlight_max(axis=1, color="#e0e9ff"), width="stretch")
    st.caption(" · ".join(NAMES))
    st.write("The original S5 run achieved the highest mAP. At rank five, S3 retrieved one more "
             "relevant result across 4,000 positions. The two measures describe different ranking depths.")
    for filename, title in [("retrieval_metrics.csv", "All metrics"),
                            ("class_metrics_K10.csv", "Class counts at K = 10"),
                            ("split_manifest.csv", "Partition manifest")]:
        path = REFERENCE / filename if filename.startswith("split") else folder / filename
        st.download_button(title, path.read_bytes(), filename, mime="text/csv")


def methods():
    left, right = st.columns([1.45, 1])
    with left, st.container(key="study"):
        study_design()
    with right, st.container(key="dimensions"):
        st.subheader("Feature dimensions")
        st.table(pd.DataFrame({"Representation": NAMES, "Dimensions": [1024, 32, 2048, 3072, 2080]}))
    with st.container(key="measures"):
        st.subheader("Reading the metrics")
        precision, recall, ap = st.columns(3)
        precision.markdown("**Precision@K**\n\nRelevant results among the first K positions, divided by K.")
        recall.markdown("**Recall@K**\n\nRelevant results among the first K positions, divided by 400.")
        ap.markdown("**Average precision**\n\nPrecision averaged at every relevant rank in the full gallery. mAP averages AP over queries.")
    with st.container(key="limits"):
        st.subheader("Scope of the experiment")
        st.write("The explorer uses stored CPU rankings. A separate table retains the original T4 "
                 "results. The study changed histogram structure and dimensionality together, so "
                 "it cannot isolate a causal effect of dimension alone. Label agreement cannot "
                 "establish clinical equivalence.")
        st.link_button("Read the source and research protocol",
                       "https://github.com/kayeprojects/kvasir-medical-image-retrieval")


def study_design():
    st.subheader("Study design")
    st.write("Can channel-wise colour frequencies improve retrieval when combined with frozen "
             "ResNet-50 features? All five representations use the same 800 queries and 3,200 "
             "gallery images. Each class contributes 100 queries and 400 gallery images. Four "
             "byte-identical pairs remain intact within partitions. Patient independence is unknown.")
    st.write("The joint histogram counts combinations of 16 hue, 8 saturation and 8 value bins. "
             "The marginal descriptor concatenates three independent histograms. Fusion joins "
             "two unit vectors and normalizes the result. Each branch contributes half of the "
             "cosine score. No labels enter the ranking function.")


page = header()
{"Retrieval": retrieval, "Evaluation": comparison, "Methodology": methods}[page]()
st.divider()
st.caption("Research and educational use. Class agreement describes retrieval relevance and has no diagnostic interpretation.")
st.caption("Study data from [Kvasir v1](https://datasets.simula.no//kvasir/). "
           "K. Pogorelov et al., [KVASIR: A Multi-Class Image Dataset for Computer Aided "
           "Gastrointestinal Disease Detection](https://doi.org/10.1145/3083187.3083212), MMSys 2017. "
           "Research and educational use only. Other uses require prior written permission.")
