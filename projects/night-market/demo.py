"""对模拟的分时段问卷做直接标准化。只用 Python 3 标准库。"""

from math import isclose


def standardize(buyers, responses, target_share):
    """按相同的目标客流构成比较两个样本的消费率。"""
    if not buyers or buyers.keys() != responses.keys() or responses.keys() != target_share.keys():
        raise ValueError("各表的时段必须一致且非空")
    if not isclose(sum(target_share.values()), 1.0, abs_tol=1e-10):
        raise ValueError("客流占比合计应为 1")

    rates = {}
    for period, n in responses.items():
        if n <= 0 or not 0 <= buyers[period] <= n or not 0 <= target_share[period] <= 1:
            raise ValueError(f"请检查 {period} 的有效答卷数、消费人数或权重")
        rates[period] = buyers[period] / n

    raw = sum(buyers.values()) / sum(responses.values())
    adjusted = sum(target_share[p] * rates[p] for p in rates)
    return raw, adjusted, rates


def main():
    reference = {"傍晚": 0.40, "晚间": 0.45, "深夜": 0.15}
    # 每对数值依次为消费人数、该时段到访者的有效答卷数。
    simulated = {
        "甲": {"傍晚": (12, 40), "晚间": (36, 60), "深夜": (75, 100)},
        "乙": {"傍晚": (42, 120), "晚间": (39, 60), "深夜": (16, 20)},
    }
    results = {}
    print("模拟数据 | 消费人数占到访答卷人数的比例")
    for name, counts in simulated.items():
        buyers = {p: v[0] for p, v in counts.items()}
        responses = {p: v[1] for p, v in counts.items()}
        raw, adjusted, rates = standardize(buyers, responses, reference)
        results[name] = raw, adjusted
        print(f"{name}  样本比例 {raw:.2%}  统一构成后 {adjusted:.2%}")
        print("    " + "    ".join(f"{p} {r:.2%}" for p, r in rates.items()))

    raw_gap, std_gap = (x - y for x, y in zip(results["甲"], results["乙"]))
    print(f"甲减乙的差距从 {raw_gap * 100:+.2f} 变为 {std_gap * 100:+.2f} 个百分点")
    print("统一构成后的差异只用于描述，不推断经营措施的因果效果。")


if __name__ == "__main__":
    main()
