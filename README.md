# Yubi Challenge — Problem 2

**Illiquid Asset Valuation & Uncertainty Calibration**

Estimate retained daily clean prices from strictly earlier bond and peer
observations. The model serves the last observed price when peer evidence is
unavailable. Compare its estimates and prediction intervals against the stale
price on the reserved final period. See the [final evaluation](docs/phase-5-results.md).

## Run the demo

Use Python **3.13.5** and install the locked data and model dependencies.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-phase2.lock
.venv\Scripts\python.exe run.py --demo
```

After setup, `python run.py --demo` runs offline with the bundled synthetic
observations. It trains, calibrates, scores, and prints a worked prediction
with its earlier observation dates, peer contribution, and price interval.
Add `--output artifacts/demo` for JSON and Parquet artifacts. Use
`python run.py` to run the full test suite.

## Reproduce market results

The market experiment uses the verified local OSBAP cache. Add `--download`
to the selected command for the first run if the cache is absent. The
initial download is 1.89 GB.

```powershell
.venv\Scripts\python.exe run.py --phase1
.venv\Scripts\python.exe run.py --phase2
.venv\Scripts\python.exe run.py --phase3
.venv\Scripts\python.exe run.py --phase4
.venv\Scripts\python.exe run.py --phase5
```

Phase 2 writes its model, explanations, and 2022 comparison to
`artifacts/phase2/`. Phase 3 writes the three-model comparison and peer
evidence to `artifacts/phase3/`. The experiments share the verified cache.

Phase 4 fits prediction intervals using the reserved 2023 observations and writes
the fitted radii, chronological diagnostics, and row results to `artifacts/phase4/`.
It rebuilds the Phase 3 point model from the verified panel and fixed training recipe.
Phase 5 writes final predictions, fitted parameters, metrics and a provenance
manifest to `artifacts/phase5/`.

```powershell
docker compose run --build --rm demo
```

The container runs the same bundled sample through the locked dependencies.
Initial image and dependency downloads can exceed three minutes. For a build
that already exists, use `docker compose run --rm demo`. The primary offline
demo remains `python run.py --demo` in the configured environment.

## Structure

```text
README.md                  Run commands, structure, execution flow
SUBMISSION.md              Required report template (maximum 800 words)
Dockerfile                 Container definition
pyproject.toml             Runtime and dependency declaration
run.py                     Source-checkout entry point
src/yubi_challenge/
  cli.py                   Checks and experiment runner
  data/                    Acquisition, validation and temporal linkage
  valuation/               Own-history and peer features, ridge models
  uncertainty/             Split-conformal radius and interval arithmetic
  evaluation/              Stale-price baseline and development metrics
tests/                     Automated checks
data/sample/               Bundled synthetic replay fixture
data/raw/                  Local source inputs (ignored)
artifacts/                 Generated results (ignored)
docs/                      Requirements, decisions, AI audit
```

## Execution flow

Phase 1: `verified cache -> schema audit -> strict previous price -> development metrics`.
Phase 2: `verified cache -> prior own history -> 2019–2021 fit -> 2022 paired comparison`.
Phase 3: `verified cache -> prior industry peer returns -> 2019–2021 fit -> 2022 three-model comparison`.
Phase 4: `fixed point model -> 2023 residuals -> prediction intervals and chronological diagnostic`.
Phase 5: `freeze on earlier rows -> replay final period -> point and interval metrics`.
The final period covers January 2024 through November 2025. Its earlier
observations can inform later test queries while model coefficients and
interval radii stay fixed.

## Submission readiness

See [the technical submission](SUBMISSION.md) for the method and limitations.
Fill in the institution, roll number, reviewer-accessible repository URL, and
the exact target SHA in the submission handoff.
