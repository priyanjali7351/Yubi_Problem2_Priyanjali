# MVP implementation roadmap

Updated 2026-12-05. [Phase 1](phase-1-results.md) is complete. Phases 2–5 are planned.

Objective: test whether prior market/numerical-peer evidence improves stale daily
bond prices, explain the evidence, and evaluate uncertainty under sparse observations.

Every phase: identify reference data -> predefine tests -> implement -> resolve
validation failures -> record gate decision. Proceed only after the current gate passes.

| Phase | Implementation | Completion gate |
| --- | --- | --- |
| 1. Data audit and baseline | Pin source, inspect schema/terms, curate historical subset, validate temporal joins, profile gaps, stale-price baseline | Real-data feasibility report, integrity tests, independently checked baseline errors, go/no-go |
| 2. Explainable first model | Lagged own-history/market inputs, training-only preprocessing, ridge price correction, chronological tuning | No leakage; same-case baseline comparison; keep simpler method if no useful improvement |
| 3. Comparable evidence | Historical industry/numerical-peer summaries excluding target; ablation; provenance/freshness outputs | Demonstrated benefit or documented negative result; no semantic feature required |
| 4. Prediction intervals | Frozen point model, distinct calibration period, exact conformal rank and insufficient-data handling | Interval arithmetic verified; coverage/width/support by gap reported without unsupported guarantees |
| 5. Integration and final evaluation | Offline daily replay/CLI, manifests, final frozen holdout, demo and technical report | Reproducible sample within assignment limit; measured errors/coverage/query support and limitations |

## Conditional financial branch

If verified coupon schedules, settlement rules, day counts, maturity, callability and
instrument status are obtained for a coherent subset: validate cash-flow/clean-dirty/
Z-spread routines against analytic and QuantLib references, then compare spread-based
valuation against the empirical model. Without these inputs this branch stays deferred.
Synthetic pricing tests establish numerical correctness, not market accuracy.

## Constraints

- Daily retained observations are the initial target, not intraday execution or unique
  true fair value. No-history bonds are not promised.
- Missing rows can arise from filtering; do not label all retained gaps 'no trades'.
- Current-vintage retrospective data are not a historical dissemination feed.
- Final test data must not steer development or model selection.
- Scope follows verified fields; do not silently assume bond eligibility.
- RAG, knowledge graph, news-to-price inference, RFQ models, impact/liquidation
  forecasts and production infrastructure are outside this MVP.

Preserve minimal durable validation tests and reproducible configs. Intermediate
experiments can remain local. No expected metric or minimum performance is invented.

Detailed first phase: `phases/01-data-audit-and-baseline.md`.
