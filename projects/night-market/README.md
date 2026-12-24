# Shanghai night market survey

Only **365 of 684 respondents** had visited a night market. I restricted questions about the on-site experience to those visitors. Treating the remaining responses as low ratings would measure a mix of awareness and satisfaction.

## Survey design and findings

I led the survey, used foot traffic counts to define strata and sample sizes, and cleaned the questionnaires in SPSS. In AMOS, I modeled how purchase motivation and on-site experience related to overall ratings and intent to return.

The standardized path coefficient from overall rating to return intention was **0.503**. The survey measured stated intentions. Estimating repeat purchases would require observed follow-up behavior.

I also grouped 2,137 cleaned reviews from nine markets by theme. For each theme, I examined how often reviewers mentioned it and the sentiment among people who mentioned it. I compared these patterns with survey themes without matching individual reviewers to respondents.

## Reproduce a sampling effect

[demo.py](demo.py) uses synthetic counts to isolate one source of bias in market comparisons. Run it from this directory with the Python standard library.

```bash
python demo.py
```

| Market | Early evening | Evening | Late night | Pooled purchase rate | Standardized rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 30% | 60% | 75% | 61.50% | 50.25% |
| B | 35% | 65% | 80% | 48.50% | 55.25% |

Market B leads by five percentage points in every time slot. Late-night visitors account for half of A's sample and only a tenth of B's, giving A a 13-point lead in the pooled sample. Applying the same 40%, 45%, and 15% weights to each market reverses the ranking.

The adjustment accounts for sampling time. Voluntary response bias can remain within each time slot. The script runs independently of the private questionnaires, review text, and fitted survey model.

[Project index](../../README.md)
