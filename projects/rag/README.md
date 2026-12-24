# Evidence checks for retrieval-augmented answers

A search result can match a question's topic while measuring the wrong population. I led a subproject on evidence retrieval and answer evaluation for a mental health research assistant.

## Research scope

- Organized references to surveys, research, and policy documents around a catalog of **294 dataset entries**. The count describes indexed resources. Training data were tracked separately.
- Added source references to retrieved context and checked whether each answer preserved the population, outcome definition, and limitations of the source.
- Compared Qwen3 outputs before and after a small QDoRA fine-tuning experiment. I checked whether the model acknowledged evidence gaps and avoided causal conclusions from descriptive data.

The team repository is [latest-agent](https://github.com/DDL-HUB/latest-agent). This directory contains no clinical records, model weights, or internal prompts.

## Run the acceptance tests

[demo.py](demo.py) replaces the research data with fictional library statistics. Run it from this directory using the Python standard library.

```bash
python demo.py
```

| Input | Expected response |
| --- | --- |
| Monthly loans at Branch A | Cite A01 and report 1,200 loans. |
| Citywide loans with branch records only | Flag the missing citywide figure. |
| Effect of a promotion, given a loan count | Explain why a count alone cannot identify the effect. |
| Two different figures for Branch A | Preserve both citations and request a version check. |

The script retrieves records by topic, filters on scope and metric, then applies deterministic rules. Each test checks the response status and rejects references to unrelated branches. Retrieval recall, answer quality, and fine-tuning effects require separate model evaluations.

[Project index](../../README.md)
