# Label-efficient model auditing

How accurately can we estimate a classifier's accuracy if we can check only 500 of its 6,513 predictions? Across 1,000 simulated audits, eight strata with Neyman allocation reduced root mean squared error (RMSE) from **1.479 to 1.110 percentage points**. That is a **24.91% relative reduction** versus simple random sampling. The underlying model stayed fixed.

![Accuracy estimation error under simple random sampling and eight-stratum Neyman allocation at budgets of 100, 250, 500 and 1,000 labels.](cover.png)

## Recompute the comparisons

Run the [verification script](demo.py) from this directory with the Python standard library.

```bash
python demo.py
```

The script converts RMSE from proportions to percentage points for [24 design and sample-size combinations](results.csv). It checks the reduction at 500 labels and recomputes changes in mean squared error (MSE) for [three cost scenarios](cost.csv). The inputs are team simulation summaries. Retraining the model and generating new audit samples require the original pipeline.

## Audit design

Our team split the UCI Adult dataset into 19,536 training records, 6,512 validation records and a fixed audit population of 6,513. We trained a random forest, hid the audit labels during sample selection and revealed only the sampled labels to the estimator. Full-population labels provided the reference accuracy for scoring the simulations.

1. The five-stratum design groups predictions by confidence. The eight-stratum design uses predicted label and within-label confidence quartile.
2. Under equal costs, Neyman allocation assigns labels in proportion to stratum size times the standard deviation of the correctness indicator. We estimated that deviation on the validation set.
3. The Horvitz–Thompson estimator weights each sampled correctness indicator by the inverse of its inclusion probability. Summing these weights for correctly classified records and dividing by 6,513 estimates the population accuracy.
4. Each design used 1,000 simulations at each sample size. Holding the estimator fixed makes the effect of the sampling design easier to isolate.

## Results at 500 labels

| Design | RMSE (pp) | 95% interval coverage | Design effect |
| --- | ---: | ---: | ---: |
| Simple random (B1) | 1.479 | 94.7% | 1.000 |
| Five strata, proportional (B2) | 1.352 | 93.5% | 0.835 |
| Five strata, Neyman (B3) | 1.118 | 94.9% | 0.571 |
| Eight strata, proportional (RF8_prop) | 1.336 | 94.3% | 0.817 |
| Eight strata, Neyman (RF8_neyman) | 1.110 | 94.7% | 0.564 |
| Fixed-size unequal probabilities (B6) | 5.437 | 95.0% | 13.522 |

Changing the allocation rule within five strata reduced RMSE by about 0.234 percentage points. Moving from five to eight strata under Neyman allocation gained only **0.0073 points** using unrounded values. The runs used different random seeds, so the smaller difference may reflect simulation noise.

B6 oversampled uncertain predictions. Some observations with low inclusion probabilities then received large weights. Despite 95% empirical interval coverage, B6 had the highest RMSE. Coverage alone would have missed this loss of precision.

## Unequal labeling costs

With a budget of 500 simulated cost units, we compared cost-adjusted allocation against ordinary Neyman allocation under the same spending limit. Sample counts can differ when costs vary.

- When low-confidence records cost more, cost adjustment reduced MSE by 8.81%.
- When high-confidence records cost more, it increased MSE by 2.19%.
- Under equal costs, the allocations differed by one record but MSE still differed by 4.59%. Finite simulation runs and integer allocation can matter when interpreting small changes.

[Back to projects](../../README.md)
