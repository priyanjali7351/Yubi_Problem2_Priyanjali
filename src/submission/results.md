# Final results

The frozen peer correction with stale-price fallback improves final-period MAE by **2.72% overall** and **8.91% on gaps of eight calendar days or more**. Its global interval has material long-gap undercoverage. This is a daily retained-price experiment; no trading strategy or executable-price claim is evaluated.

## Dataset identity and audit

| Parameter | Verified value |
| --- | --- |
| Source | OSBAP 2026 daily US corporate-bond panel |
| Release revision | `877076cbc2c0450eae8644bc8bea42bbd836039f` |
| File | `daily/daily_panel/stage1_daily_panel_2026.parquet` |
| Bytes | 1,889,077,120 |
| SHA-256 | `1972c1be8c717b1234412175ea90cbfb5e7c1d01375e0956585e5cc4568beb29` |
| Full Parquet footer | 31,344,732 rows; 32 columns; 32 row groups |
| Deterministic sample | Stable identifier SHA-256 remainder modulo 64; approximately 1/64 of IDs |
| Accepted sample | 495,351 rows; 1,079 bonds; 2002-07-01–2025-11-28 |
| Earlier context | 263,716 rows before 2019 |
| Train / validation / calibration / final labels | 89,465 / 34,961 / 36,275 / 70,934 |
| Quarantine / projected missing or nonfinite diagnostics | Zero in this measured sample |

The [pinned dataset card](https://huggingface.co/datasets/OpenBondAssetPricing/CorporateBonds/blob/877076cbc2c0450eae8644bc8bea42bbd836039f/README.md) and [provenance](https://huggingface.co/datasets/OpenBondAssetPricing/CorporateBonds/blob/877076cbc2c0450eae8644bc8bea42bbd836039f/daily/daily_panel/PROVENANCE.json) declare CC BY 4.0 and request citation to Dickerson, Robotti and Rossetti (2026), *The Corporate Bond Factor Replication Crisis*. Raw observations and generated market artifacts remain local; the bundled sample is synthetic.

A predeclared binary32 storage-rounding audit flagged **328,908** dirty-price identities. Maximum absolute residual was **0.00007879734** points. Publisher code computes dirty price through a yield solver while retaining the original observed clean price, introducing a numerical round trip beyond the storage operations. The flags remain visible; this does not validate dirty-price arithmetic for a cash-flow engine. [Publisher calculation](https://github.com/Alexander-M-Dickerson/trace-data-pipeline/blob/main/stage1/helper_functions.py).

## Frozen evaluation protocol

- Target: retained daily transaction-derived **clean price per 100 par**. Signed bias is prediction minus target.
- Baseline: last strictly earlier retained same-bond price. A first observation receives no price or interval.
- Fit: standardized five-feature ridge correction on **2019–2021** only; 89,336 supported training rows from 89,465 labels. Features are prior price, `log1p(calendar gap)`, prior price change, missing-second-prior indicator, and peer log-return sum.
- Selection: nine powers of ten, **0.0001–10,000**, compared on identical **2022** bond-days. The selected peer alpha is **0.0001**. The next alpha differed by about 2.2e-10 MAE; no unique optimal penalty is claimed.
- Peer construction: use the target's last observed FF12 industry; on retained panel dates strictly inside its own-observation gap, sum daily median log changes of other bonds observed on that date and the preceding panel date. Exclude the target bond. Missing peer evidence or invalid modeled prices use stale fallback.
- Calibration: **2023** absolute served-price errors, including stale fallbacks. At nominal 90%, use the one-based rank `ceil(0.9 × (n + 1))`; no interpolation. Peer radius **1.1448974609375**, stale radius **1.180999755859375**, both at rank **32,626 / 36,250** supported scores.
- Final evaluation: **January 2024–November 2025**, fixed model and radii. Earlier final-period observations may inform later queries; same-day and future own/peer observations cannot. No final-period tuning occurred. The final period is now consumed; subsequent model development needs a new evaluation protocol.

## Final paired benchmark

Errors and widths are clean-price points per 100 par. Coverage denominator is issued intervals. Each comparison uses identical supported keys.

| Cohort | Issued per method | Stale MAE | Peer MAE | Stale coverage | Peer coverage |
| --- | ---: | ---: | ---: | ---: | ---: |
| All supported | 70,812 | 0.36445 | **0.35455** | 94.58% | **94.63%** |
| Gaps of 8+ calendar days | 2,127 | 1.12378 | **1.02362** | 69.96% | **71.65%** |

| Metric | Stale | Peer with fallback |
| --- | ---: | ---: |
| Overall RMSE | 0.65646 | 0.62796 |
| Overall signed bias | -0.00628 | -0.00383 |
| Constant interval width | 2.36200 | 2.28979 |
| Supported labels / all labels | 70,812 / 70,934 | 70,812 / 70,934 |

Support is **99.83%**. The peer rule uses **11,214** peer-evidence cases and **59,598** stale fallbacks (**84.16%** of supported cases). The other **122** labels have no own prior. Peer interval coverage is **85.60% on peer-evidence cases**, **76.27% on 8–30 day gaps**, **55.99% on 31–90 days**, and **45.45% on 91+ days**. Overall coverage therefore masks the weakest cohorts.

## Model-selection evidence

These are development comparisons, not additional independent final tests.

| Paired 2022 cohort | Count | Stale MAE | Own-history ridge MAE | Peer ridge with fallback MAE |
| --- | ---: | ---: | ---: | ---: |
| All supported | 34,925 | 0.65704 | 0.67283 | **0.62354** |
| Gaps of 8+ days | 1,199 | 2.46321 | 2.48496 | **1.89238** |
| Peer evidence available | 6,520 | 1.27152 | 1.28400 | **1.09209** |

Own-history ridge selected alpha **10,000**, had RMSE **1.15041** versus stale **1.14237**, and bias **+0.22727** versus stale **+0.12787**. Its higher error led to rejecting it as the serving default. The 8+ day cohort spans **170 bonds and 244 dates**.

| 2022 quarter | Count | Stale MAE | Own-history ridge MAE |
| --- | ---: | ---: | ---: |
| Q1 | 8,635 | 0.62652 | 0.64496 |
| Q2 | 8,804 | 0.68786 | 0.71242 |
| Q3 | 8,854 | 0.66132 | 0.67530 |
| Q4 | 8,632 | 0.65176 | 0.65780 |

Peer ridge has RMSE **1.04310**, bias **+0.10887**, and improves on both comparators in all four quarters. It uses **28,405** stale fallbacks, **zero** invalid-price fallbacks, and abstains on **36 / 34,961** labels. Its development MAE reductions versus stale are **5.1% overall** and **23.2% on 8+ day gaps**. An independent same-alpha, same-fallback own-history control scores **0.65996 overall**, **2.49079 on 8+ days**, and **1.28717 on peer-evidence cases**, supporting the peer-feature ablation rather than attributing improvement solely to penalty/fallback changes.

The initial 2019–2023 descriptive stale benchmark supports **160,511 / 160,701** labels (**99.88%**), with MAE **0.59847438**, RMSE **1.20386413**, bias **+0.00903532**, and **190** abstentions. This descriptive baseline preceded interval fitting; it did not fit or select a model on calibration errors.

| Retained gap | Supported rows | Initial stale MAE |
| --- | ---: | ---: |
| 1 day | 101,939 | 0.4740 |
| 2–7 days | 52,582 | 0.6922 |
| 8–30 days | 5,037 | 1.6390 |
| 31–90 days | 700 | 2.9526 |
| 91+ days | 253 | 4.0483 |

## Calibration and forward diagnostic

Full-2023 calibration supports **36,250 / 36,275** labels: **6,264** modeled prices, **29,986** stale fallbacks, **25** abstentions. Both calibrated intervals contain **32,626** calibration outcomes. This fitted-sample inclusion is an arithmetic check, not an independent coverage result.

The separate first-half-to-second-half 2023 diagnostic fits radii on **17,743** scores at rank **15,970**, then freezes them. Widths are **2.41000** stale and **2.33881** peer.

| July–December 2023 cohort | Paired issued | Stale coverage | Peer coverage |
| --- | ---: | ---: | ---: |
| Overall | 18,507 | 90.73% | 90.81% |
| Gaps of 8+ days | 601 | 54.74% | 59.23% |
| Peer evidence available | 3,135 | 74.23% | 77.16% |
| Peer evidence absent | 15,372 | 94.09% | 93.60% |

Ten of **18,517** second-half labels have no interval. This diagnostic already exposed long-gap undercoverage before the frozen final evaluation. A global radius remains a benchmark, with no gap-specific 90% guarantee.

## Environment, runtime and verification

Historical measurements: **Windows, AMD Ryzen 7 7435HS, Python 3.13.5, PyArrow 26.0.1, NumPy 2.5.5, scikit-learn 1.9.1**, exact dependencies now consolidated in `src/pyproject.toml`. CPU execution; no accelerator used. For these historical market runs, thread-count settings, peak RSS, RAM allocation, per-query latency samples and repeated-run timing distributions were not recorded, so no market p50/p95/p99 or memory-bound service claim is made. Fresh synthetic timings are recorded separately below.

| Measured path | Elapsed | Boundary |
| --- | ---: | --- |
| Cached source audit and stale replay | 15.9 s | Excludes setup/download |
| Cached own-history experiment | 12.0 s | Excludes setup/download |
| Cached peer development experiment | 14.4 s | Excludes setup/download |
| Cached interval experiment | About 17 s | Excludes setup/download |
| Cached final replay | **23.8 s** | Excludes setup/download; includes replay pipeline, not isolated inference |
| Configured native synthetic sample | 3.0 s | Historical pre-presentation measurement |
| Already-built container sample | 3.7 s | Historical pre-presentation measurement |
| Fresh project venv + sample | 100.99 s | Cached wheels available; metadata still accessed network |
| Repeated one-command setup + sample | 4.60 s | Existing verified environment |
| Initial Docker image pull/build/sample | **254.6 s** | Cold path exceeded three minutes |
| Later Docker rebuild/sample | 110.10 s | Base image retained; dependencies downloaded again |

The final run's **70,934 labels / 23.8 s ≈ 2,980 labels/s** is end-to-end batch throughput, including abstentions; it is not sustained online throughput or a speedup against another implementation. The 10× workload was not measured. Sharpe ratios, returns, precision/recall and profit/risk ceilings are not outputs of this price-regression experiment.

Historical verification passed **25 tests** on Windows, a tracked-files-only snapshot, and Linux container. Two market runs produced byte-identical fitted models, calibrators, metrics and prediction files. Independent arithmetic checked every final row's chronology and interval endpoints, reproduced headline metrics, and matched the earlier frozen model and radii. Earlier independent reviews checked all 2022 peer features/provenance and 2023 calibration rows, reconstructed all 6,520 applicable development explanations, and matched the own-history correction exports within 1e-12. The initial audit independently rebuilt all supported baseline residuals with `math.fsum` and scanned raw records for representative 1-, 30-, 90-day and first-observation examples. These are historical validation counts; current refactor verification is recorded in the submission handoff.

## Current synthetic benchmark and refactor verification

On Windows 11 10.0.26200, Python 3.13.5, AMD Ryzen 7 7435HS (8 physical / 16 logical cores), 25,439,199,232 bytes RAM (23.69 GiB), CPU execution and the exact pinned `src/pyproject.toml` environment:

| Timed scope | Protocol | p50 | p95 |
| --- | --- | ---: | ---: |
| In-process synthetic fit/calibrate/evaluate | One warmup, 50 repetitions; imports excluded | 2.1342 ms | 2.93359 ms |
| Complete CLI `--demo --json` process | One warmup, 10 subprocesses; Python/import startup included | 3.1261 s | 3.7586 s |

The fixture has 30 invented rows and six final queries, five supported. Both scopes exclude installation/download and output export; filesystem is warm. Other agent/build work could introduce load. These are descriptive synthetic percentiles, not market latency measurements or an SLA. The current refactor passes **28 tests**: the original 25 plus three CLI presentation checks. The clean noneditable wheel installation and rebuilt Linux container also pass all 28 tests; the synthetic demo matches across Windows/Linux. The relocated fixture is byte-identical. No point-model rule, numerical calibration rule or frozen market result was changed.

## Interpretation limits

The public panel is retrospectively cleaned; chronological joins cannot undo source-level revisions or filtering. Missing retained rows do not prove that a bond did not trade. Coupon, callability and detailed ratings are unavailable, so contractual eligibility and Z-spread pricing cannot be inferred. `credit_spread` is YTM minus a maturity-matched Treasury yield. Dealer-side transaction aggregates are not live quotes or unexecuted RFQs.

FF12 peer groups mix issuer, credit, coupon and maturity characteristics. Repeated bonds/dates and market shifts weaken exchangeability. No dependency-aware significance analysis is supplied; reported gains are descriptive. Results concern observed retained bond-days, not every silent calendar day or never-observed bonds. See [SUBMISSION](../../SUBMISSION.md) for the worked approach, architecture, invariants, scalability proposals, research context and complete AI assistance audit.
