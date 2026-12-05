# Yubi Challenge — Problem 2

**Illiquid Asset Valuation & Uncertainty Calibration**

Phase 1 is complete. The pinned OSBAP daily panel supports a reproducible
stale-price baseline. See [measured results](docs/phase-1-results.md).

## Project continuity and implementation plan

Read [project memory](docs/project-memory.md) and
[technical decisions](docs/technical-decisions.md) for current research and scope.
The [roadmap](docs/implementation-roadmap.md) and
[Phase 1 instructions](docs/phases/01-data-audit-and-baseline.md) define the
experiment and the later model and uncertainty work.

## Run now

Use Python **3.13.5**. For the full Phase 1 suite and data experiment, install the
pinned Parquet reader in a project virtual environment.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-phase1.lock
.venv\Scripts\python.exe run.py
```

The experiment reuses a verified local cache and writes results under
`artifacts/phase1/`. Add `--download` for the first run if the cache is absent.
The first download is 1.89 GB. A corrupt cache is rejected. Move it out of the
cache path before reacquiring.

```powershell
.venv\Scripts\python.exe run.py --phase1
```

The scaffold container runs the default checks with the standard library. Run the
Phase 1 data experiment with the local environment above.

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
  valuation/               Point-estimation boundary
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
The output contains source and split manifests, audit counts, reconciliation flags,
and development-only predictions. The split reserves 2024–2025 for final evaluation.

## Submission readiness

Follow [the checklist](docs/submission-checklist.md). Before submission, replace
the bootstrap routine with a real end-to-end sample valuation and evaluation run
under three minutes, add financial invariant and edge-case tests, and report measured
results. Pin added dependencies and document the final mathematical assumptions.

Complete the candidate metadata and all eight report sections in SUBMISSION.md.
Publish an accessible GitHub repository and provide the exact frozen commit SHA
through the submission channel.
