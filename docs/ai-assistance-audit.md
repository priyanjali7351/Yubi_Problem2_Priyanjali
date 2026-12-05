# AI assistance audit

Phase 1 Codex implementation initially used the normal-number rounding bound for
zero because `frexp(0)` returns exponent zero. The parallel reviewer identified
the incorrect tolerance. The implementation now uses the binary32 subnormal
half-step for zero and retains the real-data reconciliation discrepancies.
See [the engineering log](phase-1-engineering-log.md) for independent checks.

Maintain this record during implementation; summarize it in SUBMISSION.md.

| Tool / engine | Use | Verification |
| --- | --- | --- |
| Codex; exact engine identifier not exposed to this scaffold | Created repository structure, CLI, report template, and bootstrap tests | See bootstrap test execution; financial logic not implemented |
| Prior discussion agent; engine identifier to be supplied | Assignment interpretation and technical research in a separate chat | Reconcile final decisions and sources before implementation |
| Codex in this chat; exact deployment identifier not verified | Reviewed assignment/research, checked primary sources and live OSBAP schema/row preview, wrote memory and phase plans | Complete dataset audit, models and empirical experiments remain pending |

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

No observed implementation error is claimed at bootstrap stage. When one occurs,
record the following rather than inventing an audit example:

- Generated logic or assumption and location:
- Reproduction or evidence of failure:
- Technical diagnosis:
- Fix and verification:
- Remaining limitations:
