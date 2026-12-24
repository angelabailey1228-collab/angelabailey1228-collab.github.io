"""作品集独立示例。合成事件与参与者，演示时间切分和事件留出。"""

from collections import Counter
from statistics import fmean


def eligible_events(rows, cutoff):
    """特征窗口要在切分前结束，标签也必须在切分前可知。"""
    train = [r for r in rows if r["end"] < cutoff and r["label_day"] < cutoff]
    test = [r for r in rows if r["start"] >= cutoff]
    assert not ({r["event"] for r in train} & {r["event"] for r in test})
    return train, test


def macro_hit(rows):
    """先在事件内计算命中比例，再对事件等权，防止单一热门事件主导。"""
    if not rows:
        raise ValueError("无可评估事件")
    groups = Counter(r["event"] for r in rows)
    return fmean(sum(r["hit"] for r in rows if r["event"] == e) / n
                 for e, n in groups.items())


def main():
    # 纯模拟记录。每个事件的起止日、结果可知日及每名参与者的命中标签。
    calendar = [
        ("A", 1, 2, 3, [1, 0]),
        ("B", 3, 5, 6, [0, 1]),
        ("C", 6, 8, 12, [1, 1]),  # 切分时结果未知
        ("D", 9, 11, 13, [0]),   # 跨越切分点
        ("E", 10, 14, 15, [1] * 9),
        ("F", 12, 15, 16, [0]),
    ]
    rows = [dict(event=e, start=s, end=t, label_day=d, actor=i, hit=h)
            for e, s, t, d, labels in calendar for i, h in enumerate(labels)]
    train, test = eligible_events(rows, cutoff=10)
    used = {r["event"] for r in train + test}
    assert used == {"A", "B", "E", "F"}
    assert max(r["label_day"] for r in train) < min(r["start"] for r in test)
    micro = fmean(r["hit"] for r in test)
    macro = macro_hit(test)
    assert micro == 0.9 and macro == 0.5
    print("训练事件 A、B | 留出事件 E、F | 排除事件 C、D")
    print(f"按参与记录等权 {micro:.0%} | 按事件等权 {macro:.0%}")


if __name__ == "__main__":
    main()
