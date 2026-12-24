"""Recheck BSD68 configuration selection and paired PSNR intervals from summaries."""
import csv
from math import isclose, sqrt
from pathlib import Path

SIGMAS = (15, 25, 50)
T95_DF19 = 2.0930240544  # Two-sided 95% t interval for 20 paired images.


def main():
    with Path(__file__).with_name("results.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    dev = [r for r in rows if r["phase"] == "development"]
    hold = {(int(r["sigma"]), r["config"]): r for r in rows if r["phase"] == "holdout"}
    assert len(rows) == 39 and len(dev) == 27 and len(hold) == 12
    assert sum(int(r["images"]) * int(r["repeats"]) for r in dev) == 6480
    assert sum(int(r["images"]) * int(r["repeats"]) for r in hold.values()) == 1200

    print("Paired PSNR differences and pointwise 95% t intervals (dB)")
    for sigma in SIGMAS:
        options = [r for r in dev if int(r["sigma"]) == sigma]
        assert len({(r["algorithm"], r["window"]) for r in options}) == 9
        best = max(options, key=lambda r: float(r["psnr_db"]))
        baseline, noisy, chosen, tuned = (hold[sigma, "V" + str(k)] for k in range(4))
        assert all(best[key] == chosen[key] for key in ("algorithm", "window"))
        n = int(tuned["images"])
        assert n == int(chosen["images"]) == 20
        assert float(chosen["psnr_db"]) > float(noisy["psnr_db"])

        diff = float(tuned["psnr_db"]) - float(chosen["psnr_db"])
        margin = T95_DF19 * float(tuned["sd_v3_minus_v2_db"]) / sqrt(n)
        wins = int(tuned["v3_wins_psnr"])
        assert 0 <= wins <= n
        print(
            f"sigma={sigma}  V2={best['config']} {best['algorithm']} {best['window']}x{best['window']}"
            f"  V3-V2={diff:+.2f} [{diff-margin:+.2f}, {diff+margin:+.2f}]  V3 wins {wins}/{n}"
        )
        if sigma == 25:
            fixed = float(tuned["psnr_db"]) - float(baseline["psnr_db"])
            assert isclose(fixed, 2.873, abs_tol=0.0005)
            print(f"       Bilateral filter, fixed 7x7 window: V3-V0={fixed:+.2f} dB")


if __name__ == "__main__":
    main()
