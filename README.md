# Yubi Challenge — Problem 2

**Illiquid Asset Valuation & Uncertainty Calibration**

The stale-price estimator is the current reference. An own-history ridge
correction had higher MAE overall and on longer gaps in the 2022 validation.
See the [data audit](docs/phase-1-results.md) and [paired comparison](docs/phase-2-results.md).

## Run now

Use Python **3.13.5** and install the locked data and model dependencies.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-phase2.lock
.venv\Scripts\python.exe run.py
```

The experiment reuses a verified local cache and writes results under
`artifacts/phase1/`. Add `--download` for the first run if the cache is absent.
The first download is 1.89 GB. A corrupt cache is rejected. Move it out of the
cache path before reacquiring.

```powershell
.venv\Scripts\python.exe run.py --phase1
.venv\Scripts\python.exe run.py --phase2
```

Phase 2 writes its model, explanations, and 2022 comparison to
`artifacts/phase2/`. Both commands share the verified cache. The scaffold
container runs the standard-library checks. Run the data experiments in the
locked environment above.

```powershell
docker build -t yubi-challenge .
docker run --rm yubi-challenge
```

The base image has an exact Python patch tag. Pin its verified image digest before
submission for immutable container reproduction; no digest is claimed yet.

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
  valuation/               Own-history features and ridge experiment
  uncertainty/             Uncertainty/calibration boundary
  evaluation/              Stale-price baseline and development metrics
tests/                     Automated checks
data/sample/               Future committed demo fixtures
data/raw/                  Local source inputs (ignored)
artifacts/                 Generated results (ignored)
docs/                      Requirements, decisions, AI audit
```

The current directory is the repository root; no extra nested yubi-challenge/
directory is necessary. Existing tmp/ assignment page renders are preserved.

## Execution flow

Phase 1: `verified cache -> schema audit -> strict previous price -> development metrics`.
Phase 2: `verified cache -> prior own history -> 2019–2021 fit -> 2022 paired comparison`.
The split reserves 2023 for calibration and 2024–November 2025 for final evaluation.

## Submission readiness

Before submission, provide an end-to-end sample valuation and evaluation run
under three minutes, add financial invariant and edge-case tests, and report measured
results. Pin added dependencies and document the final mathematical assumptions.

Complete the candidate metadata and all eight report sections in SUBMISSION.md.
Publish an accessible GitHub repository and provide the exact frozen commit SHA
through the submission channel.
