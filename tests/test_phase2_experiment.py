from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from importlib.util import find_spec
from unittest.mock import patch

from test_phase2_features import observation


@skipUnless(find_spec("sklearn") and find_spec("pyarrow"), "Phase 2 dependencies not installed")
class Phase2ExperimentTests(TestCase):
    def test_cli_excludes_holdouts_and_reports_same_case_metrics(self):
        import pyarrow.parquet as pq
        from yubi_challenge.cli import main
        from yubi_challenge.evaluation.compare import comparison
        from yubi_challenge.phase2 import experiment

        rows = [observation("A", day, price) for day, price in [
            ("2018-01-01", 99), ("2019-01-01", 100), ("2019-01-03", 101),
            ("2022-01-02", 105), ("2022-01-03", 106),
        ]]
        rows.append(observation("B", "2022-01-03", 90))
        future = [observation("A", f"{year}-01-01", -100) for year in (2023, 2024)]
        expected = experiment(rows)
        self.assertEqual(experiment(rows + future), expected)
        with patch("yubi_challenge.phase2.ALPHAS", (1.0,)):
            original_model = experiment(rows)[0]
            changed_model = experiment([*rows[:3], dict(rows[3], pr=1e9), *rows[4:]])[0]
        self.assertEqual(original_model, changed_model)
        self.assertEqual(expected[2]["paired"]["count"], 2)
        self.assertEqual(expected[2]["paired"]["baseline"]["mae"], 2.5)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            comparison(expected[1] + expected[1])
        with TemporaryDirectory() as directory:
            with patch("yubi_challenge.phase2.acquire", return_value={}), patch(
                "yubi_challenge.phase2.read_panel", return_value=(rows + future, {})
            ):
                with patch("builtins.print"):
                    self.assertEqual(main(["--phase2", "--output", directory]), 0)
            output = pq.read_table(Path(directory) / "validation_predictions.parquet")
            self.assertEqual(output.num_rows, 3)
            self.assertEqual({value.year for value in output["trd_exctn_dt"].to_pylist()}, {2022})
