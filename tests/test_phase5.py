from datetime import date
from importlib.util import find_spec
import json
from pathlib import Path
import subprocess
import sys
from unittest import TestCase, skipUnless


@skipUnless(find_spec("sklearn") and find_spec("pyarrow"), "Experiment dependencies not installed")
class Phase5Tests(TestCase):
    def test_demo_is_offline_and_explains_a_prior_only_prediction(self):
        root = Path(__file__).resolve().parents[1]
        completed = subprocess.run([sys.executable, "-m", "yubi_challenge", "--demo", "--json"],
                                   cwd=root.parent, capture_output=True, text=True, check=True)
        report = json.loads(completed.stdout)
        self.assertEqual(report["source"], "synthetic_demo")
        example = report["example"]
        self.assertLess(example["peer_latest_day"], example["trd_exctn_dt"])
        self.assertAlmostEqual(example["peer_ridge"], example["stale"] + example["peer_correction"])
        self.assertIsNotNone(example["final_test"]["peer_ridge"]["lower"])
        self.assertEqual(report["intervals"]["overall"]["paired_interval_issued"], 5)

    def test_holdout_mutation_preserves_model_radii_and_same_day_prediction(self):
        from yubi_challenge.phase5 import experiment, read_demo

        data = read_demo()
        model, fitted, rows, _, _ = experiment(data)
        query_day = date(2024, 1, 10)
        changed = [dict(row, pr=150) if row["trd_exctn_dt"] == query_day else row for row in data]
        other_model, other_fitted, other_rows, _, _ = experiment(changed)
        self.assertEqual((other_model, other_fitted), (model, fitted))
        for original, mutated in zip(rows, other_rows, strict=True):
            if original["trd_exctn_dt"] <= query_day:
                self.assertEqual(original["peer_ridge"], mutated["peer_ridge"])
        first = next(row for row in rows if row["cusip_id"] == "DEMO-C")
        self.assertIsNone(first["peer_ridge"])
        self.assertEqual(first["final_test"]["peer_ridge"]["unavailable_reason"], "no_point_prediction")
