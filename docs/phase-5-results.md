# Phase 5 final evaluation

The peer model with stale fallback reduced mean absolute error on the reserved
January 2024 through November 2025 period. Its global interval covered 94.63%
overall and 71.65% on gaps of eight calendar days or more. The long-gap
coverage is below the nominal 90% level.

## Protocol

The rules were fixed before evaluating the final period. Standardized ridge uses
alpha 0.0001 selected in 2022 and fits 2019–2021 rows only. The two absolute-error
conformal radii come from 2023, using rank 32,626 of 36,250. Their values are
1.1448974609375 for peer ridge with fallback and 1.180999755859375 for stale.
Earlier observations can inform later test-day features. The current day is
strictly excluded from the point prediction's own and peer inputs.
[Split-conformal method](https://arxiv.org/html/2107.07511v6).

## Paired final results

Prices, errors and widths are in points per 100 par. Coverage uses issued intervals
as its denominator. Signed bias is prediction minus observed price.

| Cohort | Issued per method | Stale MAE | Peer MAE | Stale coverage | Peer coverage |
| --- | ---: | ---: | ---: | ---: | ---: |
| All supported | 70,812 | 0.36445 | **0.35455** | 94.58% | 94.63% |
| Gaps of 8+ days | 2,127 | 1.12378 | **1.02362** | 69.96% | 71.65% |

Overall RMSE was 0.65646 for stale and 0.62796 for peer. Bias was -0.00628 and
-0.00383, respectively. Interval widths were 2.36200 and 2.28979 throughout.
Both methods supported 70,812 of 70,934 labels (99.83%). The peer rule had
11,214 cases with peer evidence and 59,598 stale fallbacks. The 122 remaining
cases lacked an earlier own price and received neither a price nor an interval.
Peer coverage fell to 76.27% on 8–30 day gaps, 55.99% on 31–90 day gaps,
and 45.45% on gaps of 91 days or more.

The results concern retained transaction-derived clean prices on a retrospectively
cleaned US corporate-bond panel. Missing rows can reflect source filtering.
FF12 groups can contain bonds with different issuer and credit characteristics.
Dependence across dates and issuers limits the exchangeability assumption.
The global interval's nominal level provides no reliability claim for individual
gap groups or for a unique unobserved fair value.

## Reproduction and scaling

Run `python run.py --demo` in the locked environment for the bundled synthetic
walkthrough, or `python run.py --phase5` with the verified OSBAP cache for these
market results. Phase 5 took 23.8 seconds using Python 3.13.5, PyArrow 26.0.1
and scikit-learn 1.9.1 on Windows with an AMD Ryzen 7 7435HS, excluding installation
and download. It writes the point model, calibrators, metrics, predictions and
source manifest under `artifacts/phase5/`.

All 25 automated tests passed on Windows and in the Linux container.
The native sample ran in 3.0 seconds after setup and the built container ran
it in 3.7 seconds. The first Docker build and run took 254.6 seconds including
the image pull and dependency downloads. This exceeded three minutes for the
cold container path on the measured connection.

Two market runs produced byte-identical model,
calibration, metric and prediction files. Verification matched the fitted model
and radii to Phase 4, checked all 70,934 final rows for date ordering and interval
arithmetic, and independently recomputed the headline metrics from the export.

The bounded sample keeps the in-memory chronological replay tractable. At 10×
scale, the Python row lists, peer-return index and per-query gap scans are
likely bottlenecks. Partitioning projected data by date, reusing indexed daily
peer medians, and streaming predictions would reduce memory and repeated work.
The 10× case was not benchmarked.
