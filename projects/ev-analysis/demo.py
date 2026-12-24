"""Recompute charging-station utilization and check the course team's PCA/CCA summaries."""
import csv
from math import isclose
from pathlib import Path


def check_model_summaries():
    """Recalculate diagnostic metrics from July aggregates, without fitting a model."""
    # Team report: PCA eigenvalues, loadings for peak share, CCA demand cross-loadings.
    eigenvalues = (4.40729060369, 1.40811459721, 1.06369693471)
    peak_loadings = (-0.376205918455, 0.249817527045, 0.0636547913083)
    demand_cross_loadings = (0.768475719851, 0.751283165952, -0.213321832092)
    total_explained = sum(eigenvalues) / 8  # Eight standardized variables.
    peak_explained = sum(x * x for x in peak_loadings)
    redundancy = sum(x * x for x in demand_cross_loadings) / 3
    assert round(total_explained, 4) == 0.8599
    assert round(peak_explained, 4) == 0.2080
    assert round(redundancy, 4) == 0.4002
    print(f"7 月 PCA 前三维 ｜ 总方差解释率 {total_explained:.2%}，高峰占比共同度 {peak_explained:.2%}")
    print(f"7 月 CCA 第一对 ｜ 需求侧冗余度 {redundancy:.2%}")


def metrics(row):
    """Return orders per connector-day, minutes per order and utilization."""
    orders, minutes = int(row["orders"]), float(row["minutes"])
    connector_days = int(row["guns"]) * int(row["days"])
    assert min(orders, minutes, connector_days) > 0
    frequency = orders / connector_days
    duration = minutes / orders
    utilization = minutes / (connector_days * 1440)
    assert isclose(frequency * duration / 1440, utilization)
    return frequency, duration, utilization


def main():
    cohorts = {"all": "全部观测站", "matched": "共同站点", "consistent": "设施计数一致的共同站点"}
    months = ["2025-01", "2025-07"]
    with Path(__file__).with_name("results.csv").open(encoding="utf-8", newline="") as f:
        records = list(csv.DictReader(f))
    data = {(r["cohort"], r["month"]): r for r in records}
    assert len(records) == len(data) == 6
    assert sum(int(data["all", m]["orders"]) for m in months) == 8_530_003
    for m in months:
        for field in ("stations", "guns", "orders", "minutes"):
            total, matched, consistent = [float(data[c, m][field]) for c in cohorts]
            assert total >= matched >= consistent > 0

    for key, label in cohorts.items():
        jan, jul = [data[key, m] for m in months]
        if key != "all":
            assert all(jan[f] == jul[f] for f in ("stations", "guns", "days"))
        f1, t1, u1 = metrics(jan)
        f2, t2, u2 = metrics(jul)
        print(f"{label} ｜ 1 月 {u1:.3%} → 7 月 {u2:.3%}，相差 {(u2 - u1)*100:+.3f} 个百分点")
        if key == "matched":
            print(f"  每枪日均订单 {f1:.3f} → {f2:.3f}（{f2/f1 - 1:+.1%}）")
            print(f"  每单平均分钟 {t1:.2f} → {t2:.2f}（{t2/t1 - 1:+.1%}）")
    check_model_summaries()


if __name__ == "__main__":
    main()
