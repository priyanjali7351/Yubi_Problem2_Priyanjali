"""Run reproducible experiments with terminal and machine-readable views."""

import argparse
import json
from pathlib import Path
import sys
import unittest


def bootstrap_status() -> dict:
    return {
        "problem_number": 2,
        "problem_title": "Illiquid Asset Valuation & Uncertainty Calibration",
        "stage": "phase5",
        "stale_price_baseline_implemented": True,
        "valuation_implemented": True,
        "sample_evaluation_implemented": True,
        "phase1_command": "python -m yubi_challenge --phase1",
        "phase2_command": "python -m yubi_challenge --phase2",
        "phase3_command": "python -m yubi_challenge --phase3",
        "phase4_command": "python -m yubi_challenge --phase4",
        "phase5_command": "python -m yubi_challenge --evaluate",
        "demo_command": "python -m yubi_challenge --demo",
        "ridge_experiment_implemented": True,
        "peer_experiment_implemented": True,
        "interval_experiment_implemented": True,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Yubi challenge checks and experiments")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--status-only", action="store_true", help="Print implementation status without running tests")
    mode.add_argument("--phase1", action="store_true", help="Run the real-data audit and stale-price baseline")
    mode.add_argument("--phase2", action="store_true", help="Run the explainable ridge experiment")
    mode.add_argument("--phase3", action="store_true", help="Run the industry peer evidence experiment")
    mode.add_argument("--phase4", action="store_true", help="Calibrate and check prediction intervals")
    mode.add_argument("--phase5", "--evaluate", action="store_true", help="Evaluate the frozen rules on the final OSBAP period")
    mode.add_argument("--demo", action="store_true", help="Run the full replay on bundled synthetic observations")
    mode.add_argument("--interactive", action="store_true", help="Choose an offline demo, status or tests from a menu")
    view = parser.add_mutually_exclusive_group()
    view.add_argument("--json", action="store_true", help="Print complete machine-readable JSON (automatic when redirected)")
    view.add_argument("--pretty", action="store_true", help="Print the designed terminal demo report, including when redirected")
    parser.add_argument("--download", action="store_true", help="Acquire the pinned panel if the local cache is absent")
    parser.add_argument("--panel", type=Path, default=Path("data/raw/osbap-2026.parquet"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    if args.interactive:
        if args.download or args.output is not None:
            parser.error("--interactive cannot be combined with --download or --output")
        from .presentation import choose_action
        action = choose_action()
        if action is None:
            return 0
        if action != "tests":
            setattr(args, action, True)
    phase = next((number for number in range(1, 6) if getattr(args, f"phase{number}")), None)
    if args.download and phase is None:
        parser.error("--download requires an OSBAP experiment")
    if args.output is not None and phase is None and not args.demo:
        parser.error("--output requires an experiment or --demo")
    if phase is not None or args.demo:
        try:
            if args.phase1:
                from .phase1 import run
            elif args.phase2:
                from .phase2 import run
            elif args.phase3:
                from .phase3 import run
            elif args.phase4:
                from .phase4 import run
            else:
                from .phase5 import run

            output = args.output
            if phase is not None and output is None:
                output = Path(f"artifacts/phase{phase}")
            options = {"demo": True} if args.demo else {}
            report = run(args.panel, output, download=args.download, **options)
            if not args.json and (args.pretty or sys.stdout.isatty() or args.interactive):
                from .presentation import render_report
                print(render_report(report, color=sys.stdout.isatty()))
            else:
                print(json.dumps(report, indent=2, default=str))
        except (ImportError, OSError, ValueError) as error:
            print(f"{'Demo' if args.demo else f'Phase {phase}'} failed: {error}", file=sys.stderr)
            return 1
        return 0
    print(json.dumps(bootstrap_status(), indent=2), flush=True)
    if args.status_only:
        return 0
    root = Path.cwd()
    if not (root / "tests").is_dir():
        root = Path(__file__).resolve().parents[2]
    if not (root / "tests").is_dir():
        print("Run tests from the repository root, where tests/ is available.", file=sys.stderr)
        return 1
    suite = unittest.defaultTestLoader.discover(str(root / "tests"))
    if suite.countTestCases() == 0:
        print("No tests discovered.", file=sys.stderr)
        return 1
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1
