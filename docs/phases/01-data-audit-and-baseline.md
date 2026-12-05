# Phase 1: verified data and an honest stale-price baseline

Status: executed. See [results and gate decision](../phase-1-results.md)
and the [engineering log](../phase-1-engineering-log.md). The instructions below
preserve the original experiment design.

## Objective

Determine whether real data support a clearly defined stale-price experiment.
Establish baseline error before fitting any model. No ridge, peer optimization,
interval calibration, embeddings, UI, live ingestion or financial engine in this phase.

## Frozen target contract

- Unit: bond ID and target day with a retained observed clean price.
- Cutoff: beginning of target day; previous observations must have date < target day.
- Target: daily `pr`, clean price per 100 par, conditional on a retained row existing.
- Baseline: last earlier retained clean price of the same bond.
- First observation: baseline unavailable; never replace it with zero/par/target price.
- Gap: calendar days since previous retained observation, not proven days without trades.
- Same-day price summaries, YTM, spread, duration, trade counts/volumes and dealer-side
  aggregates must not be predictive inputs for this target.
- Retrospective corrections and filters in the source remain limitations; our joins
  cannot make the source point-in-time. Missing rows can reflect source selection.

## Proposed implementation files

These are future files, not implemented capabilities.

| File | Responsibility |
| --- | --- |
| `src/yubi_challenge/data/acquire.py` | Pinned revision, retrieval/cache, source manifest |
| `src/yubi_challenge/data/schema.py` | Columns, types, units, uniqueness, finite values |
| `src/yubi_challenge/data/prepare.py` | Deterministic subset and previous-observation linkage |
| `src/yubi_challenge/data/audit.py` | Missingness, counts, retained gaps, eligibility limits |
| `src/yubi_challenge/evaluation/baseline.py` | Last-observation predictions and row errors |
| `src/yubi_challenge/evaluation/metrics.py` | MAE, RMSE, bias, counts and supported fraction |
| `tests/test_data_contract.py` | Input and schema fixtures |
| `tests/test_temporal_baseline.py` | Hand-checked joins and no-future tests |
| `tests/test_metrics.py` | Independent arithmetic fixtures |
| `docs/phase-1-results.md` | Actual results, discrepancies and go/no-go after execution |

Use small functions taking tables/paths. Preserve the scaffold and existing edits.
Do not introduce service layers or frameworks for this offline task.

## Step 1: source identification and acquisition

### 1. Identify reference/test data

Publisher: https://openbondassetpricing.com/data/
Host repository: `OpenBondAssetPricing/CorporateBonds` on Hugging Face.
Observed configuration: `daily_panel`.
Observed file: `daily/daily_panel/stage1_daily_panel_2026.parquet`.
Related metadata: `daily/daily_panel/README.md` and `PROVENANCE.json`.

Reference dictionary:
https://github.com/Alexander-M-Dickerson/trace-data-pipeline/blob/main/stage1/DATA_DICTIONARY.md

Dataset card:
https://huggingface.co/datasets/OpenBondAssetPricing/CorporateBonds/blob/main/README.md

Public file listing and row preview succeeded during research. A first-rows preview
is not an experimental sample. The moving main branch is not an immutable revision.

### 2. Define test cases before implementation

| Case | Expected result |
| --- | --- |
| Request fails or source absent | Useful error, not empty success |
| Pinned revision fetched twice | Same content fingerprint |
| Unexpected schema | Stop and document mismatch |
| Corrupt/incomplete cached object | Reject and reacquire or fail |
| Metadata says licensed column omitted | Do not invent/reconstruct a rating |

### 3. Implement

1. Create/use an isolated project environment. Verify compatible pandas/pyarrow and
   acquisition dependencies, then pin actual versions and resolved lock. Do not guess
   versions or rely on globally installed packages.
2. Inspect dataset card, release provenance and terms. Resolve a verified release
   revision to an exact commit ID. Record URL, revision, retrieval timestamp,
   declared license, attribution, schema and content fingerprints.
3. Prefer selective Parquet reads when supported; otherwise download once to ignored
   `data/raw/`. Cache verified bytes and use bounded timeouts. Do not repeatedly fetch
   the full roughly gigabyte-scale source for a small demo.
4. Read minimal baseline/audit columns: `cusip_id`, `trd_exctn_dt`, `pr`, `prfull`,
   `acclast`, `bond_maturity`, `bond_age`, `bond_amt_outstanding`, `trade_count`,
   `qvolume`, `dvolume`, industry labels and `db_type`.
5. Distinguish what the publisher states from what was independently verified.

### 4. Test and validate

Read real rows, compare actual schema with reference metadata, exercise request/cache
failure cases, verify revision and fingerprint, and preserve provenance locally.

### 5. Completion gate

Readable, traceable real data with acceptable use conditions. If access fails, stop
data-dependent work and document it; do not substitute synthetic market-performance claims.

## Step 2: validate units, schema and eligibility

### 1. Identify reference/test data

Hand-authored valid/invalid rows and a small real extract. Numerical fixture values
are deliberate arithmetic examples, not estimated market parameters.

### 2. Define test cases

| Case | Expected result |
| --- | --- |
| Unique bond/day and positive finite clean price | Accept |
| Leading-zero bond identifier | Preserve as string |
| Invalid date, missing ID, NaN/infinite/nonpositive price | Quarantine/reject with reason |
| Identical duplicate bond/day | Documented deduplication |
| Conflicting duplicate bond/day | Fail/quarantine, not arbitrary selection |
| Dirty minus clean inconsistent with accrued interest | Flag and investigate |
| Optional industry missing | Report, do not automatically discard valid baseline label |
| Missing callability/coupon/status | Cannot assert unverified eligibility |

### 3. Implement

Normalize keys/dates, assert units, retain source IDs and emit rejection reasons.
Set reconciliation tolerance before results using stored float precision/rounding
and reference arithmetic. Do not choose a tolerance to make failing rows pass.
No invented coupon schedules, default/rating guesses, arbitrary price ceilings or
additional winsorization. Source-filter effects belong in the report.

### 4. Test and validate

Run every fixture. Reconcile accepted, rejected and duplicate counts to input count.
Inspect real anomalies and resolve/disclose them rather than dropping them silently.

### 5. Completion gate

All contract cases pass; unresolved anomalies are explicit; supported instrument
claims do not exceed fields actually available.

## Step 3: curate a tractable historical subset and splits

### 1. Identify reference/test data

A miniature multi-bond/date panel, including pre-window context and missing dates.

### 2. Define test cases

- Window boundaries follow their documented inclusion rule.
- No future survival or favorable error determines which bonds are selected.
- Retain complete selected histories inside the window, not random individual rows.
- Earlier context can seed the first in-window prediction when actually available.
- Missing days remain missing; no synthetic forward-filled evaluation labels.
- Training/validation/calibration/test periods are ordered, disjoint and nonempty.

### 3. Implement

Inspect raw coverage, then choose a continuous period and record its rationale before
model-performance inspection. If restricting bond count, use an outcome-independent
deterministic ID rule, and preserve each selected history plus prior context. Do not
use only the first source rows, which may represent one issuer or era.

Create a manifest with explicit train < validation < calibration < final test dates.
Keep each date in one block. Exact dates are design settings chosen from coverage,
not optimized on final-test error. Phase 1 routine reports use development periods;
reserve final-test performance for frozen final evaluation.

### 4. Test and validate

Recreate subset from manifest, assert no split overlap or lost context, and report
counts, coverage and exclusions. Confirm selection does not condition on future activity.

### 5. Completion gate

Reproducible subset with enough interpretable observations for the stated experiment.
If the intended eligibility or later split adequacy is unsupported, narrow scope or
obtain better data before proceeding.

## Step 4: previous-observation linkage and gap audit

### 1. Identify reference/test data

Toy bond A: Jan 2 price 100; Jan 5 price 102; Jan 10 price 99. Include shuffled
rows, a second bond, and a later extreme-price row. Dates are synthetic examples.

### 2. Define exact test cases

| Query | Expected previous price/date | Gap |
| --- | --- | --- |
| A, Jan 2 | Unavailable | Unavailable |
| A, Jan 5 | 100 / Jan 2 | 3 calendar days |
| A, Jan 10 | 102 / Jan 5 | 5 calendar days |

- Bond B never supplies A's own-price history.
- Adding any later record does not change earlier predictions.
- Same-day conflicting duplicates are resolved by contract before linkage.
- A source's first observation differs from an apparent first row caused by our cutoff.

### 3. Implement

Sort by bond/day, shift within each bond, and assert previous day < target day.
Preserve previous price/date, gap and unavailable reason. Audit date range, distinct
bonds, missingness, retained gaps, activity counts and industry representation.
Use exact gap tables or disclosed descriptive quantiles; do not invent a universal
illiquidity threshold. Same-day activity is retrospective diagnostic information only.

### 4. Test and validate

Run toy expectations and future-row invariance. Manually verify selected real rows.
Check no cross-bond/same-date leakage, no subset-boundary error and no change to labels.

### 5. Completion gate

Linkage and audit are reproducible. Report explicitly that retained gaps are not
proof of no trading and source corrections may use later information.

## Step 5: baseline and metric validation

### 1. Identify reference/test data

Toy A yields targets [102, 99] and predictions [100, 102]. Independently prepare
a small reference CSV with manually calculated errors, not generated by baseline code.

### 2. Define exact test cases

Define signed error as prediction minus target.

- Errors [-2, 3]; MAE 2.5; bias 0.5; RMSE sqrt(6.5).
- Perfect predictions yield zero errors.
- First-observation predictions remain unavailable, never zero/par.
- Empty slice -> count zero, metrics explicitly unavailable.
- Row reordering cannot change matched results.
- Aggregated metrics reconcile to independently calculated CSV.

### 3. Implement

Baseline equals last earlier retained clean price. Emit ID/day, target, previous
day/price, gap, prediction, signed/absolute/squared errors, period and unavailable reason.
Compute development MAE/RMSE/bias, labeled count, supported count and supported fraction.
Report gap/date/industry slices with sample counts; choose descriptive grouping without
searching for flattering results. A large baseline error is a finding, not a reason
to alter its definition.

### 4. Test and validate

Run exact fixtures; reconstruct aggregates from row errors; manually reconcile real
examples with original prices and units. Do not inspect final-test error to tune choices.

### 5. Completion gate

Predictions use only earlier retained information; arithmetic and supported fraction
are independently checked. No model-improvement or uncertainty claim is made yet.

## Step 6: evidence report and phase completion

Suggested generated local artifacts:

- `artifacts/phase1/source_manifest.json`
- `artifacts/phase1/audit.json`
- `artifacts/phase1/rejected_rows.csv`
- `artifacts/phase1/baseline_development_predictions.parquet`
- `artifacts/phase1/baseline_development_metrics.json`
- `artifacts/phase1/test_results.txt`

After execution write `docs/phase-1-results.md`: actual counts/metrics; source
provenance; failed cases and resolutions; data/eligibility/timing limitations; final
test protection; explicit go/no-go. Do not populate this file with assumed results now.

Completion checklist:

- [ ] Pinned source, provenance, license and actual schema inspected.
- [ ] Eligibility and retrospective-cleaning limitations explicit.
- [ ] Input/reconciliation fixtures pass; rejections reconciled.
- [ ] Deterministic subset and split manifest fixed.
- [ ] Temporal fixtures and future-row invariance pass.
- [ ] Baseline/metrics independently checked; unavailable queries counted.
- [ ] Current-day price-derived features not used; final test not used for development.
- [ ] Actual findings support a go/no-go decision.

There is no invented universal minimum sample count or arbitrary success MAE.
Later interval precision, group sizes and dependence determine supportable claims.
Passing Phase 1 establishes a defensible experiment, not a profitable or accurate model.

Keep raw data/generated results/debugging local by default. Retain minimal durable
tests, reproducible configuration and implementation. Commit a small real demo
extract only after verifying applicable source terms and preserving attribution.
