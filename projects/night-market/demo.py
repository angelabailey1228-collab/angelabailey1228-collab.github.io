"""Compare purchase rates under a common time-of-day mix using synthetic counts."""

from math import isclose


def standardize(buyers, responses, target_share):
    """Return pooled, standardized, and within-period purchase rates."""
    if not buyers or buyers.keys() != responses.keys() or responses.keys() != target_share.keys():
        raise ValueError("All inputs must have the same nonempty set of periods.")
    if not isclose(sum(target_share.values()), 1.0, abs_tol=1e-10):
        raise ValueError("Target shares must sum to one.")

    rates = {}
    for period, n in responses.items():
        if n <= 0 or not 0 <= buyers[period] <= n or not 0 <= target_share[period] <= 1:
            raise ValueError(f"Invalid count or target share for {period}.")
        rates[period] = buyers[period] / n

    raw = sum(buyers.values()) / sum(responses.values())
    adjusted = sum(target_share[p] * rates[p] for p in rates)
    return raw, adjusted, rates


def main():
    reference = {"early": 0.40, "evening": 0.45, "late": 0.15}
    # Each pair holds the number of buyers and the number of visitor responses.
    simulated = {
        "A": {"early": (12, 40), "evening": (36, 60), "late": (75, 100)},
        "B": {"early": (42, 120), "evening": (39, 60), "late": (16, 20)},
    }
    results = {}
    print("Synthetic purchase rates by market and time of day")
    for name, counts in simulated.items():
        buyers = {p: v[0] for p, v in counts.items()}
        responses = {p: v[1] for p, v in counts.items()}
        raw, adjusted, rates = standardize(buyers, responses, reference)
        results[name] = raw, adjusted
        print(f"{name}  pooled {raw:.2%}  standardized {adjusted:.2%}")
        print("    " + "    ".join(f"{p} {r:.2%}" for p, r in rates.items()))

    raw_gap, std_gap = (x - y for x, y in zip(results["A"], results["B"]))
    assert isclose(raw_gap, 0.13) and isclose(std_gap, -0.05)
    print(f"A minus B in percentage points | pooled {raw_gap * 100:+.2f} | "
          f"standardized {std_gap * 100:+.2f}")


if __name__ == "__main__":
    main()
