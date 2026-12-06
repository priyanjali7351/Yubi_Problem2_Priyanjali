# Problem 2 — Illiquid Asset Valuation & Uncertainty Calibration

**Candidate:** Priyanjali | **Institution:** Vellore Institute of Technology, Chennai | **Roll:** 23BRS1008

**Repository:** [Yubi_Problem2_Priyanjali](https://github.com/priyanjali7351/Yubi_Problem2_Priyanjali)

## 1. Problem Definition

Estimate a previously observed corporate bond's daily clean price per 100 par when its latest observation is stale. Evaluation uses retained transaction-derived prices in the retrospectively cleaned OSBAP panel. Never-observed bonds remain unsupported.

## 2. Solution Approach with Use Case

An illiquid bond can have an old recorded price while other bonds continue to trade. The question is whether those earlier market observations can help update its price. Our approach starts with the bond's last price, estimates a correction from available evidence, and reports an interval based on past prediction errors.

1. **Start with the last known price.** Carrying the most recent price forward gives a simple starting estimate and a baseline for comparison. In the bundled synthetic example, bond DEMO-A was last observed at 103 on December 29, 2023. For January 10, 2024, the baseline is therefore 103. Technically, the data pipeline sorts observations by bond and date, then links each query to its strictly earlier own observation. A bond without that history receives an unavailable result. See [history linkage](src/yubi_challenge/data/prepare.py).

2. **Describe how stale that information is.** A price from yesterday and a price from several weeks ago provide different amounts of information about today's value. We record the calendar-day gap, the last observed price change and whether a second earlier observation is missing. The implementation combines these with the last price into four numerical features. It uses `log1p(gap_days)` to reduce the influence of exceptionally long gaps. See [own-history features](src/yubi_challenge/valuation/features.py).

3. **Look for movement in comparable bonds.** Use the target bond's last recorded FF12 industry group to identify peers. For each eligible date after its last observation and before the query, calculate other bonds' log price changes and take their median. The median reduces the influence of unusually large movements in individual peers. Sum the daily medians to describe movement during the gap. A peer must appear on consecutive dates in the selected panel, and the target bond is excluded. The implementation records the contributing dates, counts and latest evidence date alongside this fifth feature. See [peer construction](src/yubi_challenge/valuation/peers.py).

4. **Learn how the evidence relates to price changes.** Historical examples provide both an earlier price and a later observed price. Their difference is the correction we want to predict. Standardized ridge regression learns how the five features relate to that correction. Standardization puts the inputs on comparable scales, while the ridge penalty limits coefficient size. The final estimate is `last_price + learned_correction`. Exported coefficients and feature contributions explain the adjustment. See [model fitting and prediction](src/yubi_challenge/valuation/ridge.py).

5. **Use a clear fallback when evidence is missing.** If no peer signal is available, serve the last own price. If the model produces a nonfinite or nonpositive price, also fall back to that price. In the synthetic example, the computed correction is approximately +0.78610, giving `103 + 0.78610 = 103.78610`. The CLI displays this arithmetic and its evidence dates. See [serving rule](src/yubi_challenge/phase3.py).

6. **Express uncertainty using earlier errors.** An estimate alone hides how wrong it could be. After fixing the point model, collect absolute prediction errors from the separate 2023 calibration period, including stale-fallback cases. Split conformal calibration selects an ordered error as the radius around future estimates. The synthetic example produces approximately `[101.61784, 105.95435]` using its own calibration data. The nominal 90% level depends on exchangeability, and the market evaluation exposes weaker coverage on long gaps. See [interval calculation](src/yubi_challenge/uncertainty/conformal.py).

7. **Check whether the approach improves on carrying prices forward.** Fit on 2019–2021, choose the penalty on 2022, calibrate on 2023 and evaluate the frozen rule on 2024–November 2025. Compare both methods on identical supported bond-days. Own-history ridge alone worsened validation error, while the peer feature improved it. Section 6 reports the final comparison. The final period has already been evaluated, so further tuning needs fresh evaluation data.

Industry-aware proxy research informed the choice to investigate peers, and BVAL informed the presentation of evidence and freshness. The implementation's specific peer rule is assessed through its own comparisons. [Proxy research](https://aclanthology.org/2026.emnlp-industry.23/), [BVAL](https://professional.bloomberg.com/products/data/enterprise-catalog/pricing/evaluated-pricing/).

## 3. Interactive CLI

Run `python -m yubi_challenge --demo` for a synthetic walkthrough, or `--interactive` for the menu. The report shows the estimate, interval, earlier evidence dates and fallback reason. Use `--json` for complete output. Installation, tests and replay commands are in [README](README.md).

![Actual synthetic-demo terminal output](src/submission/assets/cli-demo.png)

## 4. System Architecture & Technical Approach

![Source, historical features, frozen model, calibration and evaluation](src/submission/assets/system-architecture.svg)

The implementation is an offline Python pipeline. PyArrow reads the market panel, Python builds chronological features, NumPy and scikit-learn fit the correction model, and separate calibration/evaluation modules calculate uncertainty and performance. The CLI runs this pipeline and exports its evidence.

**1. Prepare a reproducible dataset.** The acquisition module checks the pinned OSBAP file's expected size and SHA-256. PyArrow reads selected Parquet columns in batches and checks their schema. A stable identifier hash selects approximately 1/64 of bonds, giving 495,351 accepted observations across 1,079 bonds. This bounds the experiment without selecting bonds by prediction performance. Validation rejects invalid prices and conflicting duplicates. Sorting by identifier and date preserves earlier context for each query. See [acquisition](src/yubi_challenge/data/acquire.py), [panel reading](src/yubi_challenge/data/audit.py) and [validation](src/yubi_challenge/data/schema.py).

**2. Construct five inputs available before the query.**

| Input | Implementation | Reason for inclusion |
| --- | --- | --- |
| Last clean price | Most recent strictly earlier own observation | Anchors the correction at the bond's price level. |
| Observation gap | `log1p(calendar_days_since_prior)` | Describes staleness while compressing long gaps. |
| Previous price change | Last own price minus second-last, or zero when unavailable | Supplies recent own-price movement. |
| Missing-history flag | One when the second prior is absent, otherwise zero | Distinguishes missing history from a genuine zero change. |
| Peer movement | Sum of earlier daily median same-industry log returns | Supplies observed movement while the own price is stale. |

`PeerIndex` stores industry/date return groups and uses binary search to locate each query's open date window. Peer returns require observations on consecutive selected-panel dates. The target's industry comes from its prior record, and its own identifier is excluded from peer medians. Evidence counts and source dates accompany the numerical signal. See [feature construction](src/yubi_challenge/valuation/features.py) and [peer index](src/yubi_challenge/valuation/peers.py).

**3. Fit a standardized ridge regression.** The training target is `observed_price - last_price`. A scikit-learn pipeline applies `StandardScaler` followed by `Ridge(solver="cholesky")`. Both scaling and coefficients are fitted exclusively on training rows. Ridge minimizes squared correction errors plus an L2 penalty on coefficients. This provides a small, auditable model whose feature contributions can be reconstructed.

For input `x_j`, training mean `mean_j` and scale `scale_j`, prediction uses:

```text
contribution_j = coefficient_j * (x_j - mean_j) / scale_j
correction = intercept + sum(contribution_j)
estimate = last_price + correction
```

Supported training rows without peers use zero for the peer input. At serving time, missing peer evidence explicitly selects the stale fallback. Nonfinite or nonpositive modeled prices also select that fallback. Exported means, scales, coefficients and intercept reproduce the calculation. See [ridge implementation](src/yubi_challenge/valuation/ridge.py) and [serving rule](src/yubi_challenge/phase3.py).

**4. Select and freeze the model chronologically.** Fit on 2019–2021 and compare nine penalties from 0.0001 to 10,000 on paired 2022 observations. Selection minimizes the complete served rule's MAE, including fallbacks. The chosen peer alpha is 0.0001. The peer candidate also passed the comparison against stale and own-history methods overall and on gaps of eight or more days. Freeze this training recipe before using 2023 for calibration. Final evaluation covers January 2024–November 2025. Earlier final-period observations may enter later histories while model parameters remain fixed.

**5. Calibrate the rule that is actually served.** For each supported 2023 observation, calculate the absolute error of the corrected or fallback estimate. Sort these errors and select the one-based rank `ceil(0.9 * (n+1))`. The peer rule has 36,250 scores, rank 32,626 and radius 1.1448974609375. Future bounds are `estimate - radius` and `estimate + radius`. Inclusive endpoints and integer rank arithmetic make this reproducible. Financial dependence weakens exchangeability, so subgroup coverage must be measured. See [calibration orchestration](src/yubi_challenge/phase4.py) and [interval arithmetic](src/yubi_challenge/uncertainty/conformal.py).

**6. Check technical viability and retain inspectable outputs.** Five features make CPU ridge fitting practical. The cached end-to-end market replay completed in 23.8 seconds on the environment in section 6. The current in-memory indexes and repeated gap scans need profiling before scaling up. The approach fits the available daily clean-price data, while contractual cash-flow valuation would require missing coupon/callability information.

The final runner exports `model.json`, `calibration.json`, `final_metrics.json`, `run_manifest.json` and per-query Parquet predictions. These retain the fitted rule, input provenance, earlier evidence dates, contributions and interval results for review. Exact dependencies are pinned in `src/pyproject.toml`, and the Dockerfile pins the Python base image. See [final replay/export](src/yubi_challenge/phase5.py).

[Explore the architecture](src/submission/assets/system-architecture.html). The 2-minute 19-second video explains what each component receives, does and produces.

https://github.com/user-attachments/assets/54e8013e-1666-44ce-991d-4baf2f92db1d

[Offline MP4](src/submission/assets/solution-walkthrough.mp4)

## 5. Invariants, Concurrency & Edge Conditions

- Own and peer input dates precede the query. Same-day target mutation preserves its prediction and frozen parameters.
- Reject invalid prices and conflicting duplicates. Deduplicate identical rows.
- Missing own history gives no estimate or interval. Missing peers trigger stale fallback.
- Interval ranks use integer arithmetic, endpoints are inclusive and insufficient calibration scores produce no interval.
- Replay runs in one process. Concurrent runs require separate output directories and a pre-acquired cache.

Tests cover chronology, self-exclusion, missing/zero peer signals, duplicate conflicts, corrupted downloads, invalid modeled prices and exact interval boundaries. All 28 tests passed in Windows, a clean installed snapshot and Linux Docker. [Tests](tests/)

## 6. Empirical Benchmarks & Performance Metrics

| Final cohort | Supported | Stale MAE | Peer MAE | Peer coverage |
| --- | ---: | ---: | ---: | ---: |
| Overall | 70,812 | 0.36445 | 0.35455 | 94.63% |
| Gaps of 8+ days | 2,127 | 1.12378 | 1.02362 | 71.65% |

MAE improves 2.72% overall. Interval width is 2.28979 points, but long-gap coverage falls below nominal 90%. Stale fallback serves 84.16% of supported cases.

Cached market replay took 23.8 seconds, excluding setup/download. Environment was Windows, Ryzen 7 7435HS, Python 3.13.5, PyArrow 26.0.1, NumPy 2.5.5 and scikit-learn 1.9.1.

On the 30-row synthetic fixture, 50 warm in-process runs gave p50/p95 of 2.13/2.93 ms. Ten CLI runs including imports gave 3.13/3.76 seconds. [Source identity, protocols and complete results](src/submission/results.md)

## 7. Trade-Off Analysis & Scalability Limits

| Design choice | Benefit | Limitation |
| --- | --- | --- |
| FF12 industry medians | Simple, robust peer signal | Bonds within an industry differ in credit quality and maturity. |
| Linear ridge correction | Exported coefficients explain each adjustment | Limited ability to represent nonlinear price behavior. |
| Stale-price fallback | Produces an estimate when peers are missing | Used for 84.16% of supported final cases, limiting the model's reach. |
| Global conformal radius | One reproducible calibration rule | Long-gap coverage is 71.65%, below nominal 90%. |
| In-memory batch processing | Straightforward history lookup and inspection | Row copies and indexes increase memory use. |

At 10x observations, these code paths are expected scaling constraints.

| Pressure point | Proposed improvement |
| --- | --- |
| Multiple row lists and bond/date dictionaries | Partitioned columnar reads, compact indexes and streamed prediction exports. |
| Scanning each query's historical gap | Cumulative daily peer summaries with exact target-bond exclusion. |
| Concurrent runs writing shared paths | Separate run directories and atomic artifact publication. |

The 10x workload and remedies remain unbenchmarked. Profiling must establish which stage dominates. Changes to the model or interval calibration require fresh evaluation data because the final period has already been used.

## 8. AI Assistance Audit Log

| Engine or utility | Contribution | Verification |
| --- | --- | --- |
| Codex, including recorded GPT-6.2 Sol agents | Experiment planning, implementation and review | Chronology tests, independent metric reconstruction and frozen-output comparisons. |
| Codex sessions including GPT-6.1 Sol | Submission editing and presentation work | Document checks and staged-diff review. |
| Archify | Architecture diagram and video walkthrough | Source-reference checks, browser checks and media inspection. |

Some earlier Codex engine identifiers were not recorded and remain unknown. Review found and corrected these AI-generated errors.

| Error | Correction |
| --- | --- |
| Rounding helper used an excessive tolerance at zero because `frexp(0)` returns exponent zero | Apply the binary32 subnormal half-step at zero. |
| Duplicate-row test expected identical rows to fail | Align the test with the ingestion contract, which deduplicates identical rows and rejects conflicts. |

The automated suite contains 28 passing tests. Historical engineering notes retain the diagnosis of the zero-tolerance error.
