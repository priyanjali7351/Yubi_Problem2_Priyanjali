# Phase 4 prediction intervals

The Phase 4 experiment wraps the frozen Phase 3 point estimator, including its
stale-price fallback, in a global prediction interval for retained daily clean
prices. It also fits a separate interval around the stale-price comparator.

## Method and chronology

The runner rebuilds the five-feature ridge at fixed alpha 0.0001 on 2019–2021
observations. It preserves the strictly prior own and industry peer inputs
used in Phase 3. The full-year calibrators use 2023 residuals. The chronological
diagnostic fits temporary radii on January–June 2023 and applies them unchanged
to July–December 2023. Both models are compared on the same bond-days.

For nominal 90% coverage, the radius is the one-based order statistic at rank
`ceil(0.9 * (n + 1))` of the absolute served-price errors. Bounds are the point
estimate plus and minus the radius. First observations without a prior price
remain unavailable. A calibration sample too small to return a finite interval
has an explicit unavailable outcome.
[Split-conformal methodology](https://arxiv.org/html/2107.07511v6).

The nominal level is marginal under exchangeability. The retained panel contains
repeated bonds and dates and may experience market shifts. Coverage can vary
materially with the age of the last observation. Full-year calibration inclusion
is an arithmetic check on the fitted sample. The second-half diagnostic measures
coverage after a chronological split inside 2023.

## Measured calibration and forward diagnostic

Full-year calibration used **36,250 of 36,275** labels. The other 25 had no own
prior and received no point prediction or interval. The peer serving rule used
6,264 modeled prices and 29,986 stale fallbacks. Both full-year calibrators used
rank **32,626**. The peer radius was **1.14489746**, with total width 2.28979492.
The stale radius was 1.18099976, with width 2.36199951. Both covered 32,626 of
their 36,250 calibration scores, as expected from the rank.

For the forward diagnostic, 17,743 first-half scores set the two radii at
rank 15,970. Widths were 2.33881 for peer ridge and 2.41000 for stale price,
in clean-price points per 100 par.

| July–December 2023 cases | Paired intervals | Stale coverage | Peer coverage |
| --- | ---: | ---: | ---: |
| Overall | 18,507 | 90.73% | **90.81%** |
| Gaps of at least eight calendar days | 601 | 54.74% | **59.23%** |
| Peer evidence available | 3,135 | 74.23% | **77.16%** |
| Peer evidence absent | 15,372 | **94.09%** | 93.60% |

Ten of 18,517 second-half labels had no interval. Overall coverage masks
substantial undercoverage on longer gaps. Both methods use one radius across
all groups. Phase 5 should retain this global interval as a benchmark and report
coverage and width by gap. Any adaptive alternative needs a prespecified design
and verification before scoring the final test.

## Reproduction and gate

Run `python run.py --phase4` in the existing locked environment using the pinned
OSBAP cache. Both full runs took about 17 seconds excluding environment setup
and download. The model, calibration, prediction and metric files matched byte
for byte across runs. The independent reference checked all 36,275 exported
2023 predictions and their evidence, ranks and endpoints. All 23 tests passed.

The refitted point parameters match the Phase 3 export. Replay through the
extended reader also matched all 34,961 Phase 3 validation keys, evidence fields,
and served predictions. The Parquet source has
mixed-date row groups, and its checksum covers the entire file. Phase 4 filters
the final period before row validation and feature construction. All scored
rows are from 2023. The 2024–November 2025 evaluation remains reserved.
