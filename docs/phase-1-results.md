# Phase 1 results

**Gate: proceed with a development experiment on retained daily clean prices.**
The stale baseline is reproducible and error rises across longer retained gaps.
This provides a comparator for the roadmap question of whether earlier market and
peer evidence improves predictions. Cash-flow pricing and coverage claims remain
outside this gate.

## Source and scope

OSBAP 2026 daily panel, pinned release commit
`877076cbc2c0450eae8644bc8bea42bbd836039f`. Verified 1,889,077,120 bytes against
publisher SHA-256 `1972c1be8c717b1234412175ea90cbfb5e7c1d01375e0956585e5cc4568beb29`.
The actual Parquet footer has 32 columns and 31,344,732 rows. The release declares
CC BY 4.0 and requests citation to Dickerson, Robotti and Rossetti (2026),
*The Corporate Bond Factor Replication Crisis*. Data and generated output stay local.
[Pinned dataset card](https://huggingface.co/datasets/OpenBondAssetPricing/CorporateBonds/blob/877076cbc2c0450eae8644bc8bea42bbd836039f/README.md)
[Pinned provenance](https://huggingface.co/datasets/OpenBondAssetPricing/CorporateBonds/blob/877076cbc2c0450eae8644bc8bea42bbd836039f/daily/daily_panel/PROVENANCE.json)

Selected approximately 1/64 of IDs by stable SHA-256 remainder, independent of
activity dates and prices. Kept all their history, including 263,716 context rows
before 2019. Chose recent complete calendar years for development and reserved
2024 through the publisher's November 2025 cutoff as final test. The selected
panel has 1,079 bonds and 495,351 accepted rows from 2002-07-01 to 2025-11-28.
No rows were quarantined and no projected diagnostic field was missing or
nonfinite in this subset. The split contains 89,465 train, 34,961 validation,
36,275 calibration, and 70,934 final-test labels. Final-test counts are coverage
metadata. The pipeline excludes all final-test rows from predictions and metrics.

## Baseline results

The 2019–2023 descriptive baseline had 160,701 labels, of which 160,511 (99.88%)
had an earlier observation of the same bond. The remaining 190 have no prediction.
MAE was **0.5985**, RMSE **1.2039**, and bias **+0.0090** price points per 100 par,
with signed error defined as prediction minus observed clean price. Later model
selection must use training and validation. The calibration block stays reserved
for later interval fitting.

| Retained gap in calendar days | Supported rows | MAE |
| --- | ---: | ---: |
| 1 | 101,939 | 0.4740 |
| 2–7 | 52,582 | 0.6922 |
| 8–30 | 5,037 | 1.6390 |
| 31–90 | 700 | 2.9526 |
| 91+ | 253 | 4.0483 |

## Validation and discrepancies

Ten automated tests passed, covering cache corruption and acquisition failure,
schema rejection, reconciliation and quarantine, strict temporal linkage,
pre-window history, final-test exclusion, and independent metric fixtures.
The parallel reviewer rebuilt all supported errors and aggregate metrics from the
emitted predictions. A separate raw-file scan verified the label and immediately
preceding same-bond record for four examples with gaps of 1, 30, and 90 days and
one first observation. A second full run reproduced the baseline totals in
15.9 seconds from the verified local cache on Windows, Python 3.13.5 and PyArrow
26.0.1, excluding setup and download time.

The predeclared binary32 rounding check flagged 328,908 dirty-price identities.
The maximum absolute residual was 0.00007880 price points. Publisher code
recomputes dirty price through a yield solver while retaining the original
observed clean price, which explains why separately stored values can differ
beyond the float-rounding bound. The check and flags remain visible. Phase 1 uses
only observed clean prices for prediction and scoring. This evidence does not
validate dirty prices for a financial engine.
[Publisher helper](https://github.com/Alexander-M-Dickerson/trace-data-pipeline/blob/main/stage1/helper_functions.py)

Retained gaps can reflect publisher filters or retrospective corrections.
Conditioning on a retained price means these are errors on observed bond-days,
not estimates of accuracy for every calendar day. Coupon, callability, and
licensed ratings are absent, so instrument eligibility cannot be guaranteed.
Long-gap slices are sparse and observations repeat across bonds and dates.
Future work should compare against the same eligible cases and assess interval
coverage and width on distinct periods.
