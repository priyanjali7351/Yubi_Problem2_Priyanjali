**Submission Header:** Problem 2 — Illiquid Asset Valuation & Uncertainty Calibration

**Candidate Name:** Aditya Choudhary

**Institution & Roll Identifier:** Candidate to supply college and roll number

**GitHub Repository Link:** Candidate to supply reviewer-accessible URL

**Target Commit Hash:** Supply the exact frozen SHA in the coordinator handoff

## 1. Problem Definition

Estimate a previously observed corporate bond's retained daily clean price per
100 par when its own observation is stale. The empirical target is the cleaned
transaction-derived price on observed bond-days.

## 2. Solution Approach with usecase

Replay bond-day observations in historical order. For each supported query,
report a point estimate, prediction interval, earlier input dates, peer evidence,
and any fallback. Compare the outputs with carrying forward the last own price.

## 3. User Interface Design wherever applicable

Use `python run.py --demo` for a bundled offline example or `python run.py --phase5`
with the pinned OSBAP cache for market evaluation. The CLI returns summaries and
can export per-query results in Parquet.

## 4. System Architecture & Technical Approach

Standardized ridge estimates a correction to the last observed own price.
It uses prior own history and the sum of daily median same-industry peer log
price changes inside the retained observation gap. Training uses 2019–2021,
with alpha selected on 2022. Missing peer evidence or an invalid modeled price
triggers the stale fallback.

For each serving rule, split conformal uses the `ceil(0.9 * (n + 1))`-th
sorted absolute 2023 residual as the symmetric radius. The nominal 90% level
depends on exchangeability. Repeated observations and market shifts limit
this assumption. [Method and results](docs/phase-5-results.md).

## 5. Invariants, Concurrency & Edge Conditions

Input validation handles nonfinite prices and conflicting duplicates. Feature
construction excludes same-day observations and the target bond's own peer
contribution. A first observation has no price or interval. Automated fixtures
check strict temporal ordering, holdout mutation invariance, and exact conformal
ranks and endpoint inclusion. Replay is a single-process batch experiment.

## 6. Empirical Benchmarks & Performance Metrics

On 70,812 supported final bond-days (January 2024–November 2025), stale and peer
MAE were 0.36445 and 0.35455. On 2,127 gaps of eight calendar days or more,
MAE was 1.12378 and 1.02362. Peer interval coverage was 94.63% overall and 71.65%
on those longer gaps. Peer interval width was 2.28979 points. The full cached
run took 23.8 seconds on Windows, Python 3.13.5, PyArrow 26.0.1 and scikit-learn
1.9.1. [Benchmark protocol and limitations](docs/phase-5-results.md).

## 7. Trade-Off Analysis & Scalability Limits

Industry medians are interpretable but mix credit and maturity profiles.
A global radius is simple to reproduce and undercovers longer gaps. At 10×
scale, the expected bottleneck is in-memory history and per-query gap scans.
Date partitioning and indexed daily summaries are proposed. The 10× case
was not benchmarked.

## 8. AI Assistance Audit Log (Mandatory)

Codex assisted with design, implementation and validation. A Phase 1 generated
rounding check used the normal-number bound at zero because `frexp(0)` returns
exponent zero. The fix applies the binary32 subnormal half-step and is covered
by a regression test. [Tool and verification log](docs/ai-assistance-audit.md).
