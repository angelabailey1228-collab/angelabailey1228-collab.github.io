"""Recompute the course project's reported metrics from aggregate counts."""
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
    print("ISIC 2024 | 按患者五折，合计测试预测")
    for fields in ("7", "9"):
        base, text = [table["ISIC", fields, "pooled", m] for m in ("table", "text")]
        for name, row in (("表格", base), ("文本", text)):
            assert row["targets"] == 393 and row["negatives"] == 400552
            assert 0 <= row["false_positives"] <= row["negatives"]
            fpr = row["false_positives"] / row["negatives"]
            print(f"{fields} 字段{name} | 检出 {row['hits']} / {row['targets']} | 误报率 {fpr:.3%}")
        print(f"文本净增 {text['hits'] - base['hits']:+d} 张")
    delta = table["ISIC", "9", "pooled", "text"]["hits"] - table["ISIC", "7", "pooled", "text"]["hits"]
    print(f"文本从七字段扩至九字段，净增 {delta:+d} 张")


def check_transfer(table):
    print("SD-198 | 三次划分等权平均，先算差值再舍入")
    models = ("dino", "fusion", "fusion_text")
    for cap in ("5", "20", "all"):
        runs = {m: [table["SD198", cap, seed, m] for seed in ("42", "43", "44")] for m in models}
        for rows in zip(*runs.values()):
            assert len({r["targets"] for r in rows}) == 1
            assert all(r["hits"] <= r["top5_hits"] <= r["targets"] for r in rows)
        top1 = {m: mean(r["hits"] / r["targets"] for r in runs[m]) for m in models}
        print(f"训练上限 {cap} | " + " | ".join(f"{m} {top1[m]:.2%}" for m in models))
        if cap == "all":
            gain = 100 * (top1["fusion_text"] - top1["dino"])
            extra = 100 * (top1["fusion_text"] - top1["fusion"])
            top5 = mean(r["top5_hits"] / r["targets"] for r in runs["fusion_text"])
            print(f"融合较 DINOv2 {gain:+.2f} 个百分点，其中加入文本监督 {extra:+.2f} 个百分点")
            print(f"最终模型 Top-5 {top5:.2%}")
            assert round(gain, 2) == 2.76 and round(extra, 2) == 0.71


if __name__ == "__main__":
    counts = load()
    check_fields(counts)
    check_transfer(counts)
