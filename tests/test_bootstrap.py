"""Bootstrap smoke checks; financial correctness tests arrive with the engine."""

import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BootstrapTests(unittest.TestCase):
    def test_entry_point_works_outside_repository(self):
        result = subprocess.run(
            [sys.executable, "-m", "yubi_challenge", "--status-only"],
            cwd=ROOT.parent, capture_output=True, text=True, check=True,
        )
        status = json.loads(result.stdout)
        self.assertEqual(status["problem_number"], 2)
        self.assertTrue(status["valuation_implemented"])
        self.assertTrue(status["sample_evaluation_implemented"])

    def test_unknown_option_fails_clearly(self):
        result = subprocess.run(
            [sys.executable, "-m", "yubi_challenge", "--unknown"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("unrecognized arguments", result.stderr)
