"""Recompute the five retrieval experiments and quantify agreement with Colab."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import platform
import time

import numpy as np

from .dataset import ROOT, REFERENCE
from .retrieval import SCENARIOS, counts_at_ten, load_features, measure, rank, representation


def save_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def compare(rows, filename):
    """Report signed differences for every numeric column using matched row keys."""
    with (REFERENCE / filename).open(encoding="utf-8-sig") as source:
        original = {(r["scenario"], r["class"]): r for r in csv.DictReader(source)}
    if len(original) != len(rows):
        raise ValueError("Reference row count mismatch")
    differences = []
    for row in rows:
        ref = original.pop((row["scenario"], row["class"]))
        differences.append({k: v if isinstance(v, str) else v - float(ref[k])
                            for k, v in row.items()})
    return differences


def evaluate(features, output):
    started = time.perf_counter()
    data = load_features(features)
    output.mkdir(exist_ok=True, parents=True)
    labels = np.array([s.split("/")[0] for s in data["keys"]])
    queries, gallery = np.flatnonzero(data["query"]), np.flatnonzero(~data["query"])
    classes = labels[queries]
    metrics, counts, examples, individual = [], [], [], []
    for name in SCENARIOS:
        x = representation(data, name)
        ranked, scores = rank(x, queries, gallery)
        relevant = classes[:, None] == labels[ranked]
        values = measure(relevant)
        for label in ["all", *np.unique(classes)]:
            mask = classes == label if label != "all" else np.ones(len(classes), dtype=bool)
            means = {key: float(v[mask].mean()) for key, v in values.items()}
            scope = "overall" if label == "all" else "class"
            metrics.append({"scenario": name, "scope": scope, "class": label, **means})
            if label == "all":
                print(f"{name:26s} P@10 {means['P@10']:.6f}   mAP {means['mAP']:.6f}", flush=True)
            else:
                counts.append({"scenario": name, "class": label, **counts_at_ten(relevant[mask]),
                               "mAP": means["mAP"], "support_queries": int(mask.sum())})
        for i, q in enumerate(queries):
            individual.append({"scenario": name, "query": q, "class": classes[i],
                               **{("AP" if k == "mAP" else k): v[i] for k, v in values.items()}})
            for j, item in enumerate(ranked[i, :20]):
                examples.append((name, q, item, j + 1, scores[i, j], int(relevant[i, j])))
    with (output / "top20.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["scenario", "query", "gallery", "rank", "cosine", "relevant"])
        writer.writerows(examples)
    save_csv(output / "per_query.csv", individual)
    for rows, filename in [(metrics, "retrieval_metrics.csv"), (counts, "class_metrics_K10.csv")]:
        save_csv(output / filename, rows)
        differences = compare(rows, filename)
        save_csv(output / ("delta_" + filename), differences)
        if rows is metrics:
            errors = {k: max(abs(r[k]) for r in differences) for k in values}
    audit = dict(python=platform.python_version(), numpy=np.__version__, queries=len(queries),
                 gallery=len(gallery), duplicate_groups=4, cross_split_groups=0,
                 features_sha256=hashlib.sha256(features.read_bytes()).hexdigest(),
                 maximum_absolute_difference_across_45_rows=errors, seconds=time.perf_counter()-started)
    (output / "run.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf8")
    from .visualization import plot
    plot(metrics, output)
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--features", type=Path, default=ROOT / "assets/features.npz")
    parser.add_argument("--output", type=Path, default=ROOT / "results/reproduced")
    args = parser.parse_args()
    if args.output.resolve() == REFERENCE.resolve():
        parser.error("Choose a separate output directory for the reproduction")
    evaluate(args.features, args.output)
