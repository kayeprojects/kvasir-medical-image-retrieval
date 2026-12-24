"""Validate every exported rank, label, cutoff, class and comparison row."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.dataset import ROOT, REFERENCE, partition
from src.retrieval import SCENARIOS, load_features, CUTOFFS

out = ROOT / "results/reproduced"
bundle = load_features(ROOT / "assets/features.npz")
keys, mask = partition()
labels = np.array([s.split("/")[0] for s in keys])
mask = np.array(mask)
top = pd.read_csv(out / "top20.csv")
assert len(top) == 80000 and set(top.scenario) == set(SCENARIOS)
assert mask[top["query"]].all() and not mask[top.gallery].any()
assert np.array_equal(labels[top["query"]] == labels[top.gallery], top.relevant)
assert top.cosine.between(-1.00001, 1.00001).all()
assert not top.duplicated(["scenario", "query", "gallery"]).any()
index = ["scenario", "query"]
assert np.all(top.groupby(index).size() == 20)
assert (top.groupby(index).cumcount() + 1 == top["rank"]).all()
assert top.groupby(index).cosine.diff().dropna().le(0).all()
queries = pd.read_csv(out / "per_query.csv").set_index(index).sort_index()
for k in CUTOFFS:
    hits = top[top["rank"] <= k].groupby(index).relevant.sum()
    np.testing.assert_allclose(hits / k, queries[f"P@{k}"])
    np.testing.assert_allclose(hits / 400, queries[f"R@{k}"])
metrics = pd.read_csv(out / "retrieval_metrics.csv")
counts = pd.read_csv(out / "class_metrics_K10.csv")
assert len(metrics) == 45 and len(counts) == 40
assert ((counts.TP + counts.FP) == 1000).all()
assert ((counts.TP + counts.FN) == 40000).all()
assert ((counts.TP + counts.FN + counts.TN + counts.FP) == 320000).all()
for filename in ("class_metrics_K10.csv", "retrieval_metrics.csv"):
    def numeric(directory, prefix=""):
        df = pd.read_csv(directory / (prefix + filename)).set_index(["scenario","class"])
        return df.select_dtypes("number").sort_index()
    delta = numeric(out) - numeric(REFERENCE)
    np.testing.assert_allclose(delta, numeric(out, "delta_"), atol=1e-12)
    if filename == "retrieval_metrics.csv":
        print("Maximum absolute metric differences", delta.abs().max().to_dict())
        assert delta.abs().max().max() < .005, "Inspect differences before release"
for n in range(40):
    with Image.open(ROOT / f"assets/sheets/{n:02d}.webp") as img:
        assert img.size == (1120, 1120)
        img.load()
print("Verified 4,000 rows, 80,000 ranked items, 45 metric rows, 40 count rows and 40 sheets.")
