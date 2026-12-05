# Yubi Challenge — Problem 2

**Illiquid Asset Valuation & Uncertainty Calibration**

Status: repository bootstrap. The valuation engine, confidence metrics, sample
evaluation, and benchmarks are not implemented. Technical approach is under discussion.

## Run now

Use Python **3.13.5**. There are no third-party dependencies at this stage.

```powershell
python run.py
```

This prints the honest implementation status and runs bootstrap smoke tests.
It does not price bonds. It works without package installation or network access.

```powershell
python run.py --status-only
python -m unittest discover -s tests -v
```

Container equivalent (Docker Engine must be running):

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
  cli.py                   Bootstrap runner
  data/                    Input/provenance boundary
  valuation/               Point-estimation boundary
  uncertainty/             Uncertainty/calibration boundary
  evaluation/              Benchmark/evaluation boundary
tests/                     Automated checks
data/sample/               Future committed demo fixtures
data/raw/                  Local source inputs (ignored)
artifacts/                 Generated results (ignored)
docs/                      Requirements, decisions, AI audit
```

The current directory is the repository root; no extra nested yubi-challenge/
directory is necessary. Existing tmp/ assignment page renders are preserved.

## Execution flow

Current: `run.py -> CLI status -> unittest discovery -> success/failure exit code`.

Proposed integration boundaries, subject to approach selection:
`validated as-of inputs -> valuation -> uncertainty -> evaluation -> artifacts`.
These boundaries reserve locations; they do not prescribe algorithms or frameworks.

## Submission readiness

Follow [the checklist](docs/submission-checklist.md). Before submission, replace
the bootstrap routine with a real end-to-end sample valuation and evaluation run
under three minutes, add financial invariant and edge-case tests, and report measured
results. Pin added dependencies and document the final mathematical assumptions.

Complete the candidate metadata and all eight report sections in SUBMISSION.md.
Publish an accessible GitHub repository and provide the exact frozen commit SHA
through the submission channel. No remote, commit, or publication has been created.
