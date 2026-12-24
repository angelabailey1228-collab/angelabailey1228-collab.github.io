"""Compare accuracy HT estimates using the published aggregate tables."""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent


def read(name):
    with (BASE / name).open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def main():
    results = read("results.csv")
    scores = {(row["design"], int(row["n"])): float(row["rmse"]) for row in results}
    designs = ["B1", "B2", "B3", "RF8_prop", "RF8_neyman", "B6"]
    sizes = [100, 250, 500, 1000]
    assert len(scores) == len(results) == len(designs) * len(sizes)
    assert all(int(r["valid"]) == 1000 and 0 <= float(r["coverage"]) <= 1 for r in results)
    print("Accuracy HT / RMSE (percentage points)")
    print(f"{'Design':14}" + "".join(f"{size:9d}" for size in sizes))
    for method in designs:
        print(f"{method:14}" + "".join(f"{100*scores[method, n]:9.3f}" for n in sizes))
    gain = 100 * (1 - scores["RF8_neyman", 500] / scores["B1", 500])
    delta = 100 * (scores["B3", 500] - scores["RF8_neyman", 500])
    print(f"n=500 / SRS to 8 strata: RMSE reduction {gain:.2f}%")
    print(f"n=500 / 5 to 8 strata: RMSE difference {delta:.4f} pp")
    assert round(gain, 2) == 24.91 and round(delta, 4) == 0.0073
    costs = read("cost.csv")
    assert {r["scenario"] for r in costs} == {"equal", "low_expensive", "high_expensive"}
    for row in costs:
        improvement = 100 * (1 - float(row["mse"]) / float(row["mse_ref"]))
        print(f"Budget {row['budget']} / {row['scenario']:15} MSE reduction {improvement:+.2f}%")


if __name__ == "__main__":
    main()
