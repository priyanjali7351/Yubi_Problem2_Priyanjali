# Run commands

Python 3.13.5. Run from the repository root.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install ./src
.venv\Scripts\python.exe -m yubi_challenge --demo
```

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install ./src
.venv/bin/python -m yubi_challenge --demo
```

## Interactive CLI and exports

```powershell
.venv\Scripts\python.exe -m yubi_challenge --interactive
.venv\Scripts\python.exe -m yubi_challenge --demo --json
.venv\Scripts\python.exe -m yubi_challenge --demo --output artifacts/demo
.venv\Scripts\python.exe -m yubi_challenge --help
```

## Automated checks

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Frozen market evaluation

```powershell
.venv\Scripts\python.exe -m yubi_challenge --evaluate --download
.venv\Scripts\python.exe -m yubi_challenge --evaluate
```

## Reproduce development comparisons

```powershell
.venv\Scripts\python.exe -m yubi_challenge --phase1
.venv\Scripts\python.exe -m yubi_challenge --phase2
.venv\Scripts\python.exe -m yubi_challenge --phase3
.venv\Scripts\python.exe -m yubi_challenge --phase4
```

## Docker

```powershell
docker build -t yubi-challenge .
docker run --rm yubi-challenge
docker run --rm yubi-challenge python -m unittest discover -s tests -v
```

Execution flow: validated observations → strictly earlier history → peer correction or stale fallback → calibrated interval → evaluation/export.

[Technical explanation and results](SUBMISSION.md)
