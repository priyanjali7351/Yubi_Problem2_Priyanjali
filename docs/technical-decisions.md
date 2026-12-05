# Technical decisions

Updated 2026-12-05. Context and sources: `project-memory.md`.

| Decision | Status and rationale |
| --- | --- |
| Problem | Confirmed: Problem 2 |
| Scope | MVP with experimental evidence, not production readiness |
| Data | OSBAP 2026 daily panel pinned and verified. See Phase 1 results for audit and limitations |
| Initial use case | Previously observed bond whose latest own-price evidence is stale |
| Target | Retained daily clean price per 100 par, conditional on observed row |
| Cutoff | Start of target day; own observations strictly earlier than day |
| Eligibility | Follow verified fields; no unsupported non-callable/non-defaulted claim |
| Baseline | Previous retained clean price, with retained-observation gap reported |
| First estimator | Proposed ridge price correction; pending Phase 1 feasibility |
| Peers | Numerical/industry evidence through ablation; semantic retrieval deferred |
| Uncertainty | Proposed split conformal on price errors; assumptions separate from empirical coverage |
| Financial engine | Conditional on verified terms; YTM spread is not Z-spread |
| Explanation | Raw freshness, peer and source diagnostics; no fabricated accuracy probability |
| Deferred | Semantic/RAG/knowledge graph, RFQ inference, size impact, liquidation forecasts, live streaming, dashboard |
| Novelty | No new algorithm claimed; empirical contribution must earn its claims |
| Dependencies | Phase 1 isolated environment verified with PyArrow 26.0.1; see requirements-phase1.lock |
| Runtime | Scaffold 3.13.5; update declarations together if compatibility requires change |
| Current state | Phase 1 complete. Proceed with a development experiment for the clean-price target |

## Corrections that must persist

Semantic retrieval was promoted into core scope before validating its required data
and downstream value. Corrected to numerical peers first; defer semantics.

The public panel omits coupon/callability and uses a YTM-based credit spread.
A complete empirical Z-spread/cash-flow pipeline cannot be claimed from it alone.

Same-day price-derived fields must not predict same-day price. Source-level retrospective
cleaning, filtered rows, and conditional trade-day labels limit historical realism.
