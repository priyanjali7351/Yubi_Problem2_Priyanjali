# AI assistance audit

Phase 1 Codex implementation initially used the normal-number rounding bound for
zero because `frexp(0)` returns exponent zero. The parallel reviewer identified
the incorrect tolerance. The implementation now uses the binary32 subnormal
half-step for zero and retains the real-data reconciliation discrepancies.
See [Phase 1 validation](phase-1-results.md) for independent checks.

Maintain this record during implementation; summarize it in SUBMISSION.md.

| Tool / engine | Use | Verification |
| --- | --- | --- |
| Codex; exact engine identifier not exposed to this scaffold | Created repository structure, CLI, report template, and bootstrap tests | See bootstrap test execution; financial logic not implemented |
| Prior discussion agent; engine identifier to be supplied | Assignment interpretation and technical research in a separate chat | Reconcile final decisions and sources before implementation |
| Codex | Reviewed the assignment and primary sources, then implemented the data audit and price experiments | Phase 1 and Phase 2 have reproducible validation artifacts |
| Codex parallel reviewer | Reviewed experiment code and independently recalculated errors | Matched Phase 1 and Phase 2 metrics |
| Codex planner, GPT-6.2 Sol (medium) implementation agent, and independent Codex reviewer | Planned, implemented, and checked the Phase 3 industry peer experiment | [Phase 3 validation](phase-3-results.md) records the independent checks and measured comparison |
| Codex planner, GPT-6.2 Sol (medium) executor, and independent Codex reviewer | Planned the Phase 4 calibration and prepared durable fixtures and an independent reference. Main Codex completed the runner and verification. | [Phase 4 validation](phase-4-results.md) records measured coverage and reproducibility |
| Codex (GPT-6.2 Sol) | Integrated the Phase 5 replay, sample, tests and final report | Verified all final rows against saved Phase 4 parameters and separately recomputed headline metrics. See [Phase 5 results](phase-5-results.md). |

## Observed planning corrections

- Semantic retrieval was promoted to core scope before verifying historical issuer
  data and downstream value. Corrected to numerical peers first; semantics deferred.
- A generic cash-flow/Z-spread plan was not matched to the public daily schema.
  The source omits coupon/callability and its credit spread is YTM minus a matched
  Treasury yield. Corrected to an empirical daily estimator first; contractual
  pricing is conditional on verified terms.
- These are planning corrections, not claimed reproduced implementation bugs.

Record all additional LLM engines and AI development utilities actually used.

## Actual AI error and correction — required before submission

In Phase 2 the generated duplicate fixture expected a hard error for identical
rows. Running the test caught the mismatch. The shared ingestion contract
deduplicates identical cases and rejects conflicts. The corrected fixture checks
both behaviors and the full test suite passes.
