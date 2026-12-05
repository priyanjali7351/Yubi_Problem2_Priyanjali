# Technical decisions pending discussion

Selected problem: 2 — Illiquid Asset Valuation & Uncertainty Calibration.

Python 3.13.5 is a provisional scaffold runtime, matching the installed interpreter.
The bootstrap has no third-party dependencies. Change the runtime declaration,
.python-version, Dockerfile, and README together if the chosen stack requires it.

Record confirmed decisions here before implementing:

| Decision | Status |
| --- | --- |
| Instrument scope, currency, financial conventions | Pending |
| Valuation target and observation horizon | Pending |
| Data source, licensing, schema, and as-of information rules | Pending |
| Baseline and point-estimation method | Pending |
| Uncertainty interpretation, method, and assumptions | Pending |
| Evaluation splits, stress cases, and success criteria | Pending |
| User-facing interface and output contract | Pending |

The reserved module directories are organizational placeholders. They do not
establish a chosen pricing model, uncertainty guarantee, or architecture commitment.
