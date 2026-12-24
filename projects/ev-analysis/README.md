# EV charging in Beijing

Across **5,661 stations** active in both January and July 2025, connector utilization rose by 4.421 percentage points. Sessions per connector-day more than doubled while the average session shortened by nearly 11 minutes. Tracking the same stations separates this change from the expansion in station coverage.

![At matched stations, sessions per connector-day increased from 0.968 to 2.262 while mean session duration fell from 67.78 to 57.14 minutes.](cover.png)

## Recompute the station metrics

From this directory, run the [verification script](demo.py) with the Python standard library.

```bash
python demo.py
```

The script reads [six cohort totals](results.csv). The `guns` field counts installed connectors. For each cohort it calculates utilization as total session minutes divided by the available connector-minutes. Multiplying sessions per connector-day by mean session duration and dividing by 1,440 yields the same result.

The script also uses the team's reported eigenvalues and loadings to verify three model diagnostics. Fitting the models or recalculating the correlations requires station-level data.

## Station matching

Our team assigned sessions to the month in which charging began. We excluded 1,199 incomplete or extreme January records and set aside 13,493 sessions in the July file that started in June. The remaining **8,530,003 sessions** yielded 14,209 station-month records.

| Cohort | Jan stations | Jul stations | Jan utilization | Jul utilization | Change (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| All active | 6,242 | 7,967 | 4.528% | 8.852% | +4.324 |
| Active in both months | 5,661 | 5,661 | 4.555% | 8.975% | +4.421 |
| Matched, consistent equipment counts | 5,639 | 5,639 | 4.533% | 8.926% | +4.393 |

The cohorts overlap. Changes use unrounded rates. The denominator assumes every installed connector was available throughout the month. Equipment downtime and overlapping sessions could bias utilization. Two months alone cannot establish a seasonal effect.

## Station size and output per kW

For the July analysis, we excluded 42 stations whose totals disagreed with their AC and DC equipment counts. This left 7,925 equally weighted stations and 6,277,497 sessions.

Installed power had a Spearman correlation of **0.747** with energy delivered per day. The correlation fell to **0.107** when we divided daily energy by installed power. Larger stations generally delivered more energy, but total throughput alone says little about output per kW. Capacity also appears in the denominator of that ratio, so these correlations cannot estimate the effect of adding equipment.

## What the multivariate models retain

We log-transformed six non-ratio features and standardized all eight station indicators.

- **Principal component analysis.** Three components captured 85.99% of total variance but only 20.80% of the variation in the share of peak-hour sessions. Keep peak share as a separate metric when assessing commuter demand.
- **Canonical correlation analysis.** The supply variables were installed power, charger count and DC charger share. Demand used daily sessions, daily energy and peak share. The first canonical correlation was 0.770 and ranged from 0.760 to 0.779 in five spatially grouped holdout folds. The first supply score explained 40.02% of the variance in the three standardized demand metrics on average.

Completed sessions omit drivers who queued and left. The demand metrics therefore describe realized use.

## Data and attribution

Wang et al. published the [Beijing public charging transaction and facility data, V2](https://doi.org/10.6084/m9.figshare.31952289.v2) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Our team adapted the cleaning, month assignment and station aggregation steps from the [reference analysis](https://github.com/liann-lab/beijing-ev-charging-analysis/tree/417e429e92c9c4e43805486f453a9fc63012095f). This directory contains aggregated results and a separate verification script.

[Back to projects](../../README.md)
