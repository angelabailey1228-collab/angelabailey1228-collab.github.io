"""Recompute image classification metrics from aggregate counts."""
import csv
from pathlib import Path
from statistics import mean


def load():
    table = {}
    with Path(__file__).with_name("results.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            key = tuple(row.pop(k) for k in ("task", "setting", "split", "model"))
            assert key not in table, f"Duplicate combination: {key}"
            data = {k: int(v) for k, v in row.items() if v}
            assert 0 <= data["hits"] <= data["targets"] and data["targets"] > 0
            table[key] = data
    assert len(table) == 4 + 3 * 3 * 3
    return table


def check_fields(table):
    print("ISIC 2024 | Pooled test predictions from five patient-grouped folds")
    for fields in ("7", "9"):
        base, text = [table["ISIC", fields, "pooled", m] for m in ("table", "text")]
        for name, row in (("tabular", base), ("text", text)):
            assert row["targets"] == 393 and row["negatives"] == 400552
            assert 0 <= row["false_positives"] <= row["negatives"]
            fpr = row["false_positives"] / row["negatives"]
            print(f"{fields} fields, {name} | detected {row['hits']} / {row['targets']} | FPR {fpr:.3%}")
        print(f"Change in positive images detected with text: {text['hits'] - base['hits']:+d} images")
    delta = table["ISIC", "9", "pooled", "text"]["hits"] - table["ISIC", "7", "pooled", "text"]["hits"]
    print(f"Text, 9 fields vs. 7: {delta:+d} images")


def check_transfer(table):
    print("SD-198 | Equal weights across three splits. Gains use unrounded means.")
    models = ("dino", "fusion", "fusion_text")
    for cap in ("5", "20", "all"):
        runs = {m: [table["SD198", cap, seed, m] for seed in ("42", "43", "44")] for m in models}
        for rows in zip(*runs.values()):
            assert len({r["targets"] for r in rows}) == 1
            assert all(r["hits"] <= r["top5_hits"] <= r["targets"] for r in rows)
        top1 = {m: mean(r["hits"] / r["targets"] for r in runs[m]) for m in models}
        print(f"Images per label (cap): {cap} | " + " | ".join(f"{m} {top1[m]:.2%}" for m in models))
        if cap == "all":
            gain = 100 * (top1["fusion_text"] - top1["dino"])
            extra = 100 * (top1["fusion_text"] - top1["fusion"])
            top5 = mean(r["top5_hits"] / r["targets"] for r in runs["fusion_text"])
            print(f"Text-supervised fusion vs. DINOv2: {gain:+.2f} pp | vs. standard fusion: {extra:+.2f} pp")
            print(f"Text-supervised fusion, top-5 accuracy: {top5:.2%}")
            assert round(gain, 2) == 2.76 and round(extra, 2) == 0.71


if __name__ == "__main__":
    counts = load()
    check_fields(counts)
    check_transfer(counts)
