"""Test citation scope, contradictory evidence, and abstention with synthetic data."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Card:
    source: str
    topic: str
    scope: str
    metric: str
    value: str


CARDS = (
    Card("A01", "loans", "Branch A", "monthly loans", "1,200"),
    Card("B01", "loans", "Branch B", "monthly loans", "900"),
    Card("A02", "visits", "Branch A", "monthly visits", "2,100"),
)


def answer(cards, topic, scope, metric, causal=False):
    """Check whether records match the requested population and quantity."""
    retrieved = [c for c in cards if c.topic == topic]
    valid = [c for c in retrieved if c.scope == scope and c.metric == metric]
    if not valid:
        return "missing", f"No matching records for {scope} and {metric}."
    citations = " ".join(f"[{c.source}]" for c in valid)
    if len({c.value for c in valid}) > 1:
        return "conflict", f"{citations} Values differ. Check reporting dates and versions."
    if causal:
        return "unsupported", f"{citations} A count alone cannot identify a promotion's effect."
    return "supported", f"{citations} {scope} reported {valid[0].value} {metric}."


def main():
    changed = Card("A03", "loans", "Branch A", "monthly loans", "1,150")
    cases = [
        ("supported", CARDS, "Branch A", False),
        ("missing", CARDS, "citywide", False),
        ("unsupported", CARDS, "Branch A", True),
        ("conflict", CARDS + (changed,), "Branch A", False),
    ]
    for expected, cards, scope, causal in cases:
        state, text = answer(cards, "loans", scope, "monthly loans", causal)
        assert state == expected
        assert "[B01]" not in text and "[A02]" not in text
        assert ("[A03]" in text) == (state == "conflict")
        assert ("[A01]" in text) == (state != "missing")
        if state == "supported":
            assert "1,200" in text
        print(f"{state} | {text}")


if __name__ == "__main__":
    main()
