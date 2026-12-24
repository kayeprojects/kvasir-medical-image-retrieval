"""Load the fixed experimental partition independently of the original Colab paths."""
import csv
import os
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = Path(os.environ.get("KVASIR_REFERENCE", ROOT / "results" / "reference"))


def partition(path=REFERENCE / "split_manifest.csv"):
    with open(path, encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    keys = [r["label"] + "/" + Path(r["path"]).name for r in rows]
    labels = sorted({r["label"] for r in rows})
    counts = Counter((r["label"], r["split"]) for r in rows)
    if len(labels) != 8 or len(rows) != 4000 or len(set(keys)) != 4000:
        raise ValueError("Expected 4,000 distinct image paths across eight classes")
    for label in labels:
        if counts[label, "query"] != 100 or counts[label, "gallery"] != 400:
            raise ValueError(f"Unexpected partition for {label}")
    return keys, [r["split"] == "query" for r in rows]

