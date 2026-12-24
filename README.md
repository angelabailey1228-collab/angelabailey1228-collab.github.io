# Angela Bailey

Statistics · East China Normal University

[Website](https://angelabailey1228-collab.github.io/) · [Profile](profile/README.md) · [Research notes (PDF)](Angela_Bailey.pdf) · [QuantLens demo](https://angelabailey1228-collab.github.io/projects/quantlens/QuantLens_Demo.html)

## Run a check

How much does stratification help with a budget of 500 labels? Recompute the reduction in accuracy RMSE from the [simulation results](projects/sampling-audit/results.csv). All scripts use the Python 3.10+ standard library.

```bash
python portfolio.py run sampling-audit
python -m unittest -q
```

## Project index

### Data analysis

| Project | Finding | Files |
| --- | --- | --- |
| **[EV charging in Beijing](projects/ev-analysis/README.md)**<br>PCA · Canonical correlation | At 5,661 matched stations, connector utilization rose by 4.421 percentage points from January to July. | [Python](projects/ev-analysis/demo.py) · [CSV](projects/ev-analysis/results.csv) |
| **[Shanghai night market survey](projects/night-market/README.md)**<br>Stratified sampling · Structural equation modeling | 365 of 684 respondents had visited a market. I compared their reported experience with themes from 2,137 reviews. | [Python](projects/night-market/demo.py) |
| **[Working capital under delayed payments](projects/business-model/README.md)**<br>Cash flow · Scenario analysis | In a synthetic case, extending payment terms from one to three months raises the peak cash shortfall by 6,207 units. | [Python](projects/business-model/demo.py) |

### Model evaluation

| Project | Finding | Files |
| --- | --- | --- |
| **[Text supervision for skin imaging](projects/deep-learning/README.md)**<br>PubMedCLIP · DINOv2 | On SD-198, text supervision lifted image-only top-1 accuracy by 0.71 percentage points over standard fusion. | [Python](projects/deep-learning/demo.py) · [CSV](projects/deep-learning/results.csv) |
| **[Label-efficient model auditing](projects/sampling-audit/README.md)**<br>Neyman allocation · Monte Carlo | With 500 labels, stratified sampling cut the RMSE of estimated accuracy by 24.91% relative to simple random sampling. | [Python](projects/sampling-audit/demo.py) · [CSV](projects/sampling-audit/results.csv) |
| **[BSD68 denoising benchmark](projects/bsd68-doe/README.md)**<br>Factorial design · Paired tests | A filter tuned at moderate noise won on all 20 images at that level and on just one at high noise. | [Python](projects/bsd68-doe/demo.py) · [CSV](projects/bsd68-doe/results.csv) |
| **[Evidence checks for retrieval-augmented answers](projects/rag/README.md)**<br>Retrieval · QDoRA · Evaluation | Four synthetic tests check citation scope, missing evidence, unsupported causal claims, and conflicting sources. | [Python](projects/rag/demo.py) |

### Quantitative tools

| Project | Finding | Files |
| --- | --- | --- |
| **[QuantLens](projects/quantlens/README.md)**<br>Stress testing · Return attribution | Trace a CNY 29,400 increase in simulated losses to a change in index weight. Inspect daily contributions and export a weekly review. | [Demo](https://angelabailey1228-collab.github.io/projects/quantlens/QuantLens_Demo.html) · [PRD](projects/quantlens/QuantLens_Demo_PRD.docx) |

**Team repository** · [LAMP-FT](https://github.com/Wjs0620/think-speak-decision-)

## Selected results

| [![EV charging in Beijing · At 5,661 matched stations, connector utilization rose by 4.421 percentage points from January to July.](projects/ev-analysis/cover.png)](projects/ev-analysis/README.md) | [![Text supervision for skin imaging · On SD-198, text supervision lifted image-only top-1 accuracy by 0.71 percentage points over standard fusion.](projects/deep-learning/cover.png)](projects/deep-learning/README.md) |
| :---: | :---: |
| [![Label-efficient model auditing · With 500 labels, stratified sampling cut the RMSE of estimated accuracy by 24.91% relative to simple random sampling.](projects/sampling-audit/cover.png)](projects/sampling-audit/README.md) | [![BSD68 denoising benchmark · A filter tuned at moderate noise won on all 20 images at that level and on just one at high noise.](projects/bsd68-doe/cover.png)](projects/bsd68-doe/README.md) |

## Reproducibility

Scripts with CSV files recompute selected metrics from published aggregates. The other examples use synthetic inputs to illustrate a method. Each project documents its scope, data sources and limitations.

```bash
python portfolio.py run     # Run all registered scripts
python portfolio.py check   # Check local links and generated files
```

[Build the site and add a project](MAINTAIN.md)
