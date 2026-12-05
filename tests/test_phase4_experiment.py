from datetime import date, datetime, time
from importlib.util import find_spec
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch

from test_phase3_peers import priced


@skipUnless(find_spec("sklearn") and find_spec("pyarrow"), "Phase 4 dependencies not installed")
class Phase4ExperimentTests(TestCase):
    def setUp(self):
        self.panel = [
            priced("A", "2018-12-30", 97), priced("A", "2019-01-01", 98),
            priced("A", "2019-01-02", 99), priced("A", "2022-12-31", 100),
            *[priced("A", f"2023-01-{day:02}", 100 + day) for day in range(1, 10)],
            priced("A", "2023-07-01", 115), priced("A", "2023-07-02", 114),
            priced("B", "2023-07-02", 105), priced("NEVER", "2023-07-02", 101),
            priced("B", "2023-07-03", 105), priced("A", "2023-07-04", 113),
        ]
        self.holdout = [priced("A", "2024-01-01", -1), priced("B", "2025-11-28", -1)]

    def test_fixed_model_and_strict_chronology(self):
        from yubi_challenge.phase4 import experiment

        model, calibrators, rows, metrics, manifest = experiment(self.panel)
        self.assertEqual(experiment(self.panel + self.holdout), (model, calibrators, rows, metrics, manifest))
        self.assertEqual((model["alpha"], model["fit_count"]), (0.0001, 2))
        self.assertEqual({row["trd_exctn_dt"].year for row in rows}, {2023})
        self.assertEqual(len(rows), 15)
        july_1 = date(2023, 7, 1)
        changed_panel = [dict(row, pr=999) if row["trd_exctn_dt"] == july_1 else row for row in self.panel]
        other_model, other_calibrators, other_rows, _, _ = experiment(changed_panel)
        self.assertEqual(other_model, model)
        self.assertEqual(other_calibrators["forward_h2"], calibrators["forward_h2"])
        self.assertNotEqual(other_calibrators["full_2023"], calibrators["full_2023"])
        july_1_row = next(row for row in rows if row["trd_exctn_dt"] == july_1)
        july_1_changed = next(row for row in other_rows if row["trd_exctn_dt"] == july_1)
        self.assertEqual(july_1_row["peer_ridge"], july_1_changed["peer_ridge"])
        self.assertEqual(july_1_row["peer_fallback_reason"], "no_peer_evidence")
        self.assertEqual(july_1_row["peer_ridge_abs_residual"], 6)
        self.assertFalse(july_1_row["forward_h2"]["peer_ridge"]["covered"])
        july_4 = next(row for row in rows if row["trd_exctn_dt"] == date(2023, 7, 4))
        self.assertEqual(july_4["peer_latest_day"], date(2023, 7, 3))
        self.assertEqual(july_4["peer_signal"], 0)
        self.assertIsNone(july_4["peer_fallback_reason"])
        self.assertEqual(calibrators["forward_h2"]["stale"]["radius"], 1)
        self.assertEqual(calibrators["forward_h2"]["peer_ridge"]["n"], 9)
        self.assertEqual(metrics["full_2023"]["overall"]["paired_point_supported"], 13)
        self.assertEqual(metrics["forward_h2"]["overall"]["paired_interval_issued"], 4)
        first = next(row for row in rows if row["cusip_id"] == "NEVER")
        self.assertIsNone(first["peer_ridge_abs_residual"])
        self.assertEqual(first["full_2023"]["stale"]["unavailable_reason"], "no_point_prediction")
        self.assertTrue(all(row["forward_h2"] is None for row in rows if row["trd_exctn_dt"] < july_1))

    def test_cli_calibration_artifact_and_reader_cutoff(self):
        import pyarrow as pa
        import pyarrow.parquet as pq
        from yubi_challenge.cli import main
        from yubi_challenge.data.audit import read_panel
        from yubi_challenge.data.schema import COLUMNS
        from yubi_challenge.phase4 import CALIBRATION_END, experiment

        model, calibrators, rows, metrics, _ = experiment(self.panel)
        with TemporaryDirectory() as directory:
            with patch("yubi_challenge.phase4.acquire", return_value={}), patch(
                "yubi_challenge.phase4.read_panel", return_value=(self.panel + self.holdout, {})
            ) as read, patch("builtins.print"):
                self.assertEqual(main(["--phase4", "--output", directory]), 0)
            self.assertEqual(read.call_args.kwargs, {"end_before": CALIBRATION_END})
            output = Path(directory)
            self.assertEqual(json.loads((output / "model.json").read_text()), model)
            self.assertEqual(json.loads((output / "calibration.json").read_text()), calibrators)
            self.assertEqual(json.loads((output / "interval_metrics.json").read_text()), metrics)
            self.assertEqual(pq.read_table(output / "calibration_predictions.parquet").to_pylist(), rows)

        dates = [date(2023, 12, 31), date(2024, 1, 1), None]
        integer = {"trade_count", "bond_amt_outstanding", "db_type", "ff12num", "ff17num", "ff30num"}
        columns = {name: pa.array([1] * 3, type=pa.int32() if name in integer else pa.float32())
                   for name in COLUMNS if name not in ("cusip_id", "trd_exctn_dt")}
        timestamps = [datetime.combine(day, time.min) if day is not None else None for day in dates]
        columns.update(cusip_id=pa.array(["A"] * 3), trd_exctn_dt=pa.array(timestamps, type=pa.timestamp("ns")))
        batch = pa.record_batch(columns)
        with patch("pyarrow.parquet.ParquetFile") as file, patch(
            "yubi_challenge.data.audit.PUBLISHED_COLUMNS", batch.schema.names
        ), patch("yubi_challenge.data.audit.selected_id", return_value=True):
            file.return_value.schema_arrow = batch.schema
            file.return_value.metadata.num_rows = 31_344_732
            file.return_value.iter_batches.return_value = [batch]
            loaded, _ = read_panel(Path("toy.parquet"), end_before=CALIBRATION_END)
        self.assertEqual([row["trd_exctn_dt"] for row in loaded], [dates[0], None])
