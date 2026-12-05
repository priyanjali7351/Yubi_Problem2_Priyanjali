# Phase 1 engineering log

This record follows Phase 1 implementation and validation. The phase plan defines
the acceptance criteria, and the results report will hold the evidence and gate decision.

## Decisions at the start of implementation

| Decision | Rationale and consequence |
| --- | --- |
| Use the retained daily clean price per 100 par as the target | The experimental label is observable for retained rows. The dataset cannot establish a unique fair value or executable price for silent days. |
| Carry forward the same bond's last strictly earlier retained price | This establishes a simple comparator for later models. A first observation lacks an own-price prediction, and the gap counts calendar days between retained observations. |
| Keep the beginning of target day as the cutoff | Trade counts, YTM, spreads, quotes inferred from dealer-side summaries and other same-day aggregates can describe the sample retrospectively. They must stay out of the prediction. |
| Preserve pre-window context and reserve the final test period | Context prevents artificial first observations. Keeping test errors sealed protects the later comparison from development decisions. |
| Follow verified source fields and attribution | Coupon, callability, and other missing instrument terms constrain eligibility and defer the financial-engine branch. Publisher filtering and later corrections remain limitations of any replay. |

## Implementation and verification notes

The starting working tree included planning edits that predated implementation.
The current build request authorizes executing the phase. The initial plan's status
describes the state at handoff, before any results were available.

The public dictionary documents dollar-volume-weighted clean prices, `prfull = pr +
acclast`, and float32 storage for all three components. Reconciliation therefore
needs a tolerance justified by storage and computation, fixed before checking
observed discrepancies. Publisher filters exclude bond-days within one year of
maturity and observations without an underlying rating. Public rating values are
omitted. Per-date winsorization applies to YTM and credit spread. These are source
claims; identifying and profiling the pinned release remains a separate check.
[Stage 1 data dictionary](https://github.com/Alexander-M-Dickerson/trace-data-pipeline/blob/main/stage1/DATA_DICTIONARY.md)

The sandbox initially could not resolve PyPI or Hugging Face hosts. Approved
network access allowed the isolated installation of PyArrow 26.0.1 with no
transitive dependencies and verification of the `data-2026` release reference.
The pinned commit is `877076cbc2c0450eae8644bc8bea42bbd836039f`. The publisher's
SHA-256 agrees with the Hugging Face `X-Linked-ETag`. This checks the advertised
identity. The acquisition step still needs to hash the downloaded bytes.

The implementation plans one verified local download and projection of required
columns from Parquet row groups on subsequent runs. A stable identifier hash will
bound candidate selection without looking at benchmark errors. Historical context
for selected identifiers must survive any reporting-window cutoff.

## Real-data run and independent review

- I independently inspected the cached Parquet footer. It contains 31,344,732
  rows across 32 row groups, with 32 columns. The bond identifier is a string,
  the day is a nanosecond timestamp, and price and accrual use binary32 storage.
- The stable hash selects IDs modulo 64. The run accepted 495,351 rows for 1,079
  IDs without rejects, including 263,716 pre-window rows for historical context.
  The frozen periods contain 89,465 train, 34,961 validation, 36,275 calibration,
  and 70,934 final-test rows. The final-test count is a coverage diagnostic.
- The strict storage bound flagged 328,908 dirty price discrepancies. Every
  flagged residual was below 0.0001 price points, with an absolute maximum of
  0.00007879734. The publisher computes yield from the market clean price, then
  computes dirty price from that yield. It returns the original observed `pr`
  separately from both calculated prices. The source therefore introduces a
  numerical round trip beyond the three binary32 storage operations. This is a
  source-code explanation for small residuals, and the check remains unchanged
  in scope. Dirty price and accrual do not enter the baseline prediction.
  [Publisher calculation](https://github.com/Alexander-M-Dickerson/trace-data-pipeline/blob/main/stage1/helper_functions.py)
- Review caught two validation edge cases. `frexp(0)` returns exponent zero, so
  the initial half-ULP computation for zero was too large. The code now uses the
  binary32 subnormal bound for zero. Comparing row dictionaries directly also
  treated independently materialized NaNs as conflicting duplicate values.
  Validation now treats matching NaN diagnostics as equal for deduplication.
- I recomputed every published development residual and aggregate directly from
  the prediction artifact using Python's `math.fsum`. There were 160,701 labeled
  rows, 160,511 supported rows, and exact matches to the reported MAE 0.59847438,
  RMSE 1.20386413, and bias +0.00903532, all in price points per 100 par. Every
  supported gap exactly matched a strictly positive calendar date difference.
  The artifact contained only train, validation and calibration rows.
- Development MAE rose from 0.474 on one-day gaps (101,939 rows) to 1.639 on
  gaps of 8–30 days (5,037 rows) and 4.048 on gaps of 91 days or longer (253
  rows). Longer-gap results warrant separate, count-aware comparisons in the
  next phase. The aggregate is dominated by one-day gaps, and the measured
  association cannot establish that a bond went untraded between observations.
