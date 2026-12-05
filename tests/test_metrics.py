import csv
from datetime import date
from math import sqrt
from pathlib import Path
from unittest import TestCase

from yubi_challenge.data.prepare import link
from yubi_challenge.evaluation.baseline import predictions
from yubi_challenge.evaluation.metrics import summarize


class MetricsTests(TestCase):
    def test_reference_fixture(self):
        with (Path(__file__).parent / "fixtures" / "baseline_reference.csv").open(newline="") as file:
            reference = list(csv.DictReader(file))
        source = [{"cusip_id": row["bond"], "trd_exctn_dt": date.fromisoformat(row["target_day"]),
                   "pr": float(row["target"])} for row in reference]
        output = list(predictions(link(source)))
        for row, expected in zip(output, reference, strict=True):
            self.assertEqual(row["error"], float(expected["error"]) if expected["error"] else None)
            self.assertEqual(row["prediction"], float(expected["previous_price"]) if expected["previous_price"] else None)
        self.assertEqual(summarize(output), {"labeled": 3, "supported": 2,
                         "supported_fraction": 2 / 3, "mae": 2.5, "rmse": sqrt(6.5), "bias": 0.5})

    def test_empty_unsupported_and_perfect(self):
        self.assertEqual(summarize([]), dict(labeled=0, supported=0,
                         supported_fraction=None, mae=None, rmse=None, bias=None))
        self.assertIsNone(summarize([{"error": None}])["mae"])
        self.assertEqual(summarize([{"error": 0}])["rmse"], 0)
