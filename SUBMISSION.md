**Submission Header:** Problem 2 — Illiquid Asset Valuation & Uncertainty Calibration

**Candidate Name:** TODO: Full name

**Institution & Roll Identifier:** TODO: College name | Roll number

**GitHub Repository Link:** TODO: Accessible repository URL

**Target Commit Hash:** TODO: Frozen target SHA

## 1. Problem Definition

Estimate prices of non-actively traded fixed-income instruments and accompany
point estimates with rigorous, mathematically sound confidence metrics.

## 2. Solution Approach with usecase

TODO: Describe the user's steps from input to valuation and uncertainty output.
Explain the selected approach, decision trade-offs, and rationale.

## 3. User Interface Design wherever applicable

The current CLI runs the data audit and paired estimator comparison with
`python run.py --phase1` and `python run.py --phase2`.

## 4. System Architecture & Technical Approach

The estimator uses the last strictly earlier retained clean price per 100 par.
The experimental ridge model fits the observed price minus that stale price using
standardized history features. It exposes additive corrections in price units.

## 5. Invariants, Concurrency & Edge Conditions

TODO: State implemented invariants and link their automated tests. Cover invalid
inputs, sparse/stale evidence, unseen instruments, and stress conditions.
Document concurrency behavior if applicable. No financial guarantees exist yet.

## 6. Empirical Benchmarks & Performance Metrics

On 34,925 matched OSBAP validation bond-days in 2022, stale-price MAE was
0.6570 and own-history ridge MAE was 0.6728. For the 1,199 gaps of eight days
or longer, the MAEs were 2.4632 and 2.4850. The stale estimator remains the
reference. See [Phase 2 validation results](docs/phase-2-results.md).

## 7. Trade-Off Analysis & Scalability Limits

TODO: Explain actual architectural trade-offs, observed bottlenecks at 10x scale,
and proposed remediation. Distinguish measured limits from hypotheses.

## 8. AI Assistance Audit Log (Mandatory)

Codex assisted with repository scaffolding and this template. Exact LLM engine
identifiers and other tools used throughout development must be recorded before
submission; see docs/ai-assistance-audit.md.

TODO: Document at least one actual AI-generated error, its technical diagnosis,
and verified fix. No example is fabricated here.
