# QuantLens

[Open the demo](https://angelabailey1228-collab.github.io/projects/quantlens/QuantLens_Demo.html) · [Case study](QuantLens_Case.pdf) · [Sample report](QuantLens_Weekly.pdf) · [Product requirements](QuantLens_Demo_PRD.docx)

How much does a higher index weight add to a portfolio's loss? QuantLens lets you change one assumption at a time, inspect the arithmetic and export a one-page review. All observations are synthetic.

## Reproduce the comparison

Open [QuantLens_Demo.html](QuantLens_Demo.html) in a browser. No installation, data files or network connection required. From **Overview**, run **Test 20%**, then return and run **Test 50%**. Both use CNY 1,000,000, a 20% market decline and 50 bp of additional cost.

| Index weight | Assumed sensitivity | Scenario P&L | P&L in CNY | Status |
| ---: | ---: | ---: | ---: | --- |
| 20% | 0.608 | −12.66% | −126,600 | Watch |
| 50% | 0.755 | −15.60% | −156,000 | Alert |

The increase in sensitivity is 0.147. Multiplying by the 20% decline gives **2.94 percentage points of additional loss**, or **CNY 29,400**. The extra cost cancels out in this comparison.

## Inspect the calculations

- **Allocation** compares the selected weight with a 0% index baseline. The three remaining sleeves split the balance 5:3:2. The historical sample resets weights daily.
- **Attribution** exports daily returns, weights, fees, NAV and five contributions. Each contribution includes the previous day's NAV. Summing all five columns across all days recovers the window's net return.
- **Stress** uses fixed sensitivities and a one-time cost. Its comparison baseline is 20%. Changing the weight, shock or cost clears the review flag.
- **Weekly** covers the last five simulated days, regardless of the historical window. Scenario P&L stays separate from weekly performance.

### Check the CSV with Python

Save the daily export as `QuantLens_Daily.csv` and run this snippet in the same directory. It uses only the standard library.

```python
import csv
from math import fsum, isclose

with open("QuantLens_Daily.csv", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

fields = [name for name in rows[0] if name.startswith("contribution_")]
assert len(fields) == 5
total = fsum(float(row[key]) for row in rows for key in fields)
assert isclose(total, float(rows[-1]["nav"]) - 1, abs_tol=1e-9)
print(f"{len(rows)} days, net return {total:+.2%}")
```

With **Full** and **20%** selected, the expected result is `264 days, net return +14.73%`.

The built-in sample, sensitivities and alert thresholds are illustrative. The prototype reads no accounts, submits no orders and stores no approvals.
