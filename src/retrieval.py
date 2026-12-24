"""Fixed-partition cosine retrieval and label-based evaluation."""
from collections import Counter

import numpy as np

from .dataset import partition

SCENARIOS = {
    "HSV_joint_1024": ("joint",),
    "HSV_concat_32": ("marginal",),
    "ResNet50_frozen": ("cnn",),
    "Fusion_HSV1024_ResNet50": ("joint", "cnn"),
    "Fusion_HSV32_ResNet50": ("marginal", "cnn"),
}
CUTOFFS = (5, 10, 20)


def load_features(path):
    """Reject inconsistent dimensions, reordered rows and duplicate leakage."""
    keys, mask = partition()
    with np.load(path, allow_pickle=False) as bundle:
        data = dict(bundle)
    if not (np.array_equal(data["keys"], keys) and np.array_equal(data["query"], mask)):
        raise ValueError("Feature rows disagree with the reference partition")
    hashes = data["hashes"]
    q = data["query"]
    if q.dtype != bool or hashes.shape != (4000,) or (
        Counter(Counter(hashes).values()) != {1: 3992, 2: 4}
        or set(hashes[q]).intersection(hashes[~q])
    ):
        raise ValueError("Content hash or partition audit failed")
    for name, width in (("joint", 1024), ("marginal", 32), ("cnn", 2048)):
        x = data[name]
        if x.shape != (4000, width) or not np.allclose(np.linalg.norm(x, axis=1), 1):
            raise ValueError(f"Invalid {name} matrix")
    return data


def representation(data, scenario):
    """Fusion gives each unit-length descriptor equal influence on cosine similarity."""
    blocks = [data[name] for name in SCENARIOS[scenario]]
    if len(blocks) == 1:
        return blocks[0]
    x = np.concatenate(blocks, axis=1)
    return x / np.linalg.norm(x, axis=1, keepdims=True)


def rank(x, queries, gallery):
    """Rank the entire gallery before computing AP or truncating the display."""
    scores = x[queries] @ x[gallery].T
    order = np.argsort(-scores, axis=1)
    return gallery[order], np.take_along_axis(scores, order[:, :20], axis=1)


def measure(relevant):
    """Each row marks the relevant gallery entries in descending score order."""
    totals = relevant.sum(axis=1)
    if (totals == 0).any():
        raise ValueError("Each query requires at least one relevant gallery image")
    hits = relevant.cumsum(axis=1)
    precision = hits / np.arange(1, relevant.shape[1] + 1)
    return {
        **{f"P@{k}": precision[:, k - 1] for k in CUTOFFS},
        **{f"R@{k}": hits[:, k - 1] / totals for k in CUTOFFS},
        "mAP": (precision * relevant).sum(axis=1) / totals,
    }


def counts_at_ten(relevant):
    """Count query-gallery decisions, treating the first ten ranks as selected."""
    n, width = relevant.shape
    tp = int(relevant[:, :10].sum())
    fp = 10 * n - tp
    fn = int(relevant.sum()) - tp
    tn = n * width - tp - fp - fn
    return {"TP": tp, "TN": tn, "FP": fp, "FN": fn, "Precision@10": tp / (tp + fp),
            "Recall@10": tp / (tp + fn), "F1@10": 2 * tp / (2 * tp + fp + fn),
            "Specificity": tn / (tn + fp)}
