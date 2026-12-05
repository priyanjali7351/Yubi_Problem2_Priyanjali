# Phase 2 validation results

**Carry forward the stale price.** Ridge using the bond's own earlier observations
had higher 2022 MAE overall and on gaps of eight calendar days or more. Retain it as
an experimental comparator for the later peer feature ablation.

## Data and method

The experiment used the verified OSBAP release, ID sample, and calendar splits
specified in [Phase 1](phase-1-results.md). The outcome is a retained bond-day's
observed clean price per 100 par. Feature history stops before 2023. Earlier 2022
observations can inform later 2022 queries. The 2023 calibration period and
2024–November 2025 final test were excluded.

Of 89,465 training labels, 89,336 had an earlier retained price and entered the fit.
The scaler and ridge were fitted on those rows only. The output correction is the
intercept plus the standardized inputs times their coefficients. Inputs are the
last price, log-transformed calendar gap, last observed price change, and a
second-observation missing indicator. The last price plus the correction gives the
ridge candidate. An invalid candidate falls back to the last price. Case selection
used nine powers of ten from 0.0001 to 10,000 and served-price MAE. The selected
alpha was 10,000, the strongest regularization tested within the fixed grid.

The Treasury feature was deferred because cutoff-specific historical availability
and coverage were unverified. The Fed's research curve is revised and normally
published weekly. DGS10 has an archive of historical vintages. A date on a current
observation series alone does not establish when its value was available.
[Federal Reserve nominal yield curve](https://www.federalreserve.gov/data/nominal-yield-curve.htm)
[ALFRED vintage download](https://alfred.stlouisfed.org/series/downloaddata?seid=DGS10)

## Paired 2022 development scores

Both estimators supported 34,925 of 34,961 labels (99.90%). There were 36 first
observations without a prediction and zero invalid ridge fallbacks. All prices
and errors below are in price points per 100 par. Bias is prediction minus target.

| Cases | Count | Stale MAE | Ridge MAE | Ridge minus stale MAE |
| --- | ---: | ---: | ---: | ---: |
| All paired | 34,925 | 0.65704 | 0.67283 | +0.01579 |
| Gaps of 8+ days | 1,199 | 2.46321 | 2.48496 | +0.02175 |
| 2022 Q1 | 8,635 | 0.62652 | 0.64496 | +0.01844 |
| 2022 Q2 | 8,804 | 0.68786 | 0.71242 | +0.02456 |
| 2022 Q3 | 8,854 | 0.66132 | 0.67530 | +0.01398 |
| 2022 Q4 | 8,632 | 0.65176 | 0.65780 | +0.00604 |

Overall RMSE was 1.14237 for stale and 1.15041 for ridge. Signed bias was
+0.12787 and +0.22727, respectively. The 8+ day slice covered 170 bonds over
244 dates. The gap measures time since the last retained observation. Publisher
filters and retrospective corrections limit what can be inferred about trading
activity and historical availability. The observations also repeat across bonds
and dates. These are descriptive development scores used to select alpha.

## Verification

Run `python run.py --phase2` from the locked environment in the root README.
A repeat run from the local cache took 12.0 seconds on Windows with Python 3.13.5,
PyArrow 26.0.1 and scikit-learn 1.9.1. Fourteen tests passed. Independent checks
matched every baseline key, target, date, gap, and score to the Phase 1 validation
records. All 34,925 modeled corrections and served prices reconstructed within
1e-12 from exported preprocessing and coefficients. The run saves a versioned
manifest, model parameters, per-row explanations, and metrics by gap and quarter.
