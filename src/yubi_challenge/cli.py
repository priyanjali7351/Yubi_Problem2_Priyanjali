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
        "stage": "bootstrap",
        "valuation_implemented": False,
        "sample_evaluation_implemented": False,
        "next_step": "Confirm technical approach, input data, and evaluation target.",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Yubi submission bootstrap checks")
    parser.add_argument("--status-only", action="store_true", help="Print bootstrap status without running tests")
    args = parser.parse_args(argv)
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
