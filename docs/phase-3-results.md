# Phase 3 validation results

**Carry the peer ridge model with stale-price fallback into Phase 4.** It had
lower paired 2022 MAE than both prespecified comparators overall and on gaps of
at least eight calendar days. The 2023 calibration and 2024–November 2025 final
test periods remain reserved.

## Method

Use the same pinned OSBAP panel, bond sample, training dates (2019–2021), and
validation dates (2022) as Phase 2. For each target, select the FF12 industry
recorded on its last earlier observation. On each retained panel date strictly
between that observation and the target day, find peer bonds with clean prices
on that date and the preceding panel date. Exclude the target bond. Sum the
daily medians of the eligible peers' log price changes and use this signal as
one additional ridge feature. Report evidence dates, contributions, coverage
and the latest input date. Serve the stale price when peer evidence is absent
or the candidate price is invalid.

The minimum 2022 MAE occurred at alpha 0.0001, the lowest penalty in the
prespecified grid. The next alpha differed by about 2.2e-10 MAE.
These validation scores were used for selection. They are
development estimates and do not establish performance on a subsequent year.

## Paired comparison

MAE is in price points per 100 par. Each row compares the same cases.

| 2022 cases | Count | Stale MAE | Own-history ridge MAE | Peer ridge with fallback MAE |
| --- | ---: | ---: | ---: | ---: |
| All paired | 34,925 | 0.65704 | 0.67283 | **0.62354** |
| Gaps of 8+ days | 1,199 | 2.46321 | 2.48496 | **1.89238** |
| Peer evidence available | 6,520 | 1.27152 | 1.28400 | **1.09209** |

The overall and 8+ day improvements over stale were 5.1% and 23.2%.
Overall peer-model RMSE was 1.04310 and signed bias was +0.10887. MAE
improved over both comparators in each of the four quarters. Carry-forward
handled 28,405 of the 34,925 supported rows because they lacked peer evidence.
There were zero invalid-price fallbacks. The remaining 36 of 34,961 labels
had no own prior and all three methods abstained.

As an additional diagnostic, the independent reviewer fit the own-history model
at the same alpha and applied the same stale fallback on rows without peer
evidence. That control scored 0.65996 overall, 2.49079 on gaps of 8+ days, and
1.28717 with peer evidence, all higher than the peer candidate. This comparison
holds the tuning penalty and fallback policy fixed.

FF12 is a broad industry grouping. It can mix unrelated issuers and different
credit, maturity, and coupon structures. Gaps are measured between retained
observations in a retrospectively cleaned dataset. Results apply to observed
bond-days, with repeated bonds and dates and sparse extreme-gap groups.

## Reproduction and verification

With the locked environment and verified local cache, run `python run.py --phase3`.
The runner exports the model, run manifest, row predictions, and metrics under
`artifacts/phase3/`. The CLI completed in 14.4 seconds, excluding environment
setup and download. All 18 automated tests passed. An independent implementation
checked peer features and provenance from raw Parquet on every validation key,
reconstructed all 6,520 applicable explanations, and recomputed full-precision
aggregate and slice metrics. It reproduced the frozen baseline and own-history
reference and verified that prediction outputs contain only the 2022 validation dates.
Both offline runs produced byte-identical model, prediction, and metric files.
