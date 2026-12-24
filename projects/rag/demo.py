"""作品集独立示例。用虚构的图书馆调查卡片测试证据引用和拒绝越界。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Card:
    source: str
    topic: str
    scope: str
    metric: str
    value: str


CARDS = (
    Card("A01", "借阅", "甲馆", "月度借阅量", "1,200 册"),
    Card("B01", "借阅", "乙馆", "月度借阅量", "900 册"),
    Card("A02", "访问", "甲馆", "月度到访量", "2,100 人次"),
)


def answer(cards, topic, scope, metric, causal=False):
    retrieved = [c for c in cards if c.topic == topic]
    valid = [c for c in retrieved if c.scope == scope and c.metric == metric]
    if not valid:
        return "缺少证据", f"缺少符合 {scope} 和 {metric} 口径的材料。"
    citations = " ".join(f"[{c.source}]" for c in valid)
    if len({c.value for c in valid}) > 1:
        return "证据冲突", f"{citations} 数值不一致，请核对统计时间和版本。"
    if causal:
        return "不支持因果", f"{citations} 只记录数量，无法识别活动的因果效果。"
    return "可引用", f"{citations} {scope}的{metric}为 {valid[0].value}。"


def main():
    changed = Card("A03", "借阅", "甲馆", "月度借阅量", "1,150 册")
    cases = [
        ("可引用", CARDS, "甲馆", False),
        ("缺少证据", CARDS, "全市", False),
        ("不支持因果", CARDS, "甲馆", True),
        ("证据冲突", CARDS + (changed,), "甲馆", False),
    ]
    for expected, cards, scope, causal in cases:
        state, text = answer(cards, "借阅", scope, "月度借阅量", causal)
        assert state == expected
        assert "[B01]" not in text
        print(f"{state} | {text}")


if __name__ == "__main__":
    main()
