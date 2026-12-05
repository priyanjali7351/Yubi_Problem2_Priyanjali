"""Run bootstrap checks without implying that a valuation engine exists yet."""

import argparse
import json
from pathlib import Path
import sys
import unittest


def bootstrap_status() -> dict:
    return {
        "problem_number": 2,
        "problem_title": "Illiquid Asset Valuation & Uncertainty Calibration",
        "stage": "phase2",
        "stale_price_baseline_implemented": True,
        "valuation_implemented": False,
        "sample_evaluation_implemented": False,
        "phase1_command": "python run.py --phase1",
        "phase2_command": "python run.py --phase2",
        "ridge_experiment_implemented": True,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Yubi challenge checks and experiments")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--status-only", action="store_true", help="Print implementation status without running tests")
    mode.add_argument("--phase1", action="store_true", help="Run the real-data audit and stale-price baseline")
    mode.add_argument("--phase2", action="store_true", help="Run the explainable ridge experiment")
    parser.add_argument("--download", action="store_true", help="Acquire the pinned panel if the local cache is absent")
    parser.add_argument("--panel", type=Path, default=Path("data/raw/osbap-2026.parquet"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    if (args.download or args.output is not None) and not (args.phase1 or args.phase2):
        parser.error("--download and --output require --phase1 or --phase2")
    if args.phase1 or args.phase2:
        phase = 1 if args.phase1 else 2
        try:
            if args.phase1:
                from .phase1 import run
            else:
                from .phase2 import run

            output = args.output if args.output is not None else Path(f"artifacts/phase{phase}")
            print(json.dumps(run(args.panel, output, download=args.download), indent=2))
        except (ImportError, OSError, ValueError) as error:
            print(f"Phase {phase} failed: {error}", file=sys.stderr)
            return 1
        return 0
    print(json.dumps(bootstrap_status(), indent=2), flush=True)
    if args.status_only:
        return 0
    root = Path(__file__).resolve().parents[2]
    suite = unittest.defaultTestLoader.discover(str(root / "tests"))
    if suite.countTestCases() == 0:
        print("No tests discovered.", file=sys.stderr)
        return 1
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1
