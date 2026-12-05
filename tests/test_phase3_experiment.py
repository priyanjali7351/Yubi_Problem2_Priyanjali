from importlib.util import find_spec
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch

from test_phase3_peers import peer_panel, priced


@skipUnless(find_spec("sklearn") and find_spec("pyarrow"), "Phase 3 dependencies not installed")
class Phase3ExperimentTests(TestCase):
    def test_cli_served_prices_paired_metrics_and_holdouts(self):
        import pyarrow.parquet as pq
        from yubi_challenge.cli import main
        from yubi_challenge.phase3 import experiment, score_rows
        from yubi_challenge.valuation.peers import peer_rows

        rows = [
            priced("A", "2018-12-30", 97), priced("A", "2019-01-01", 98),
            priced("A", "2019-01-02", 99), *peer_panel(),
        ]
        future = [priced("A", f"{year}-01-01", -100) for year in (2023, 2024)]
        models, predictions, metrics, manifest = experiment(rows)
        self.assertEqual(experiment(rows + future), (models, predictions, metrics, manifest))
        changed = [dict(row, pr=999) if row["trd_exctn_dt"].year == 2022 else row for row in rows]
        with patch("yubi_challenge.phase3.ALPHAS", (1.0,)):
            self.assertEqual(experiment(changed)[0], experiment(rows)[0])
        self.assertEqual(set(model["fit_count"] for model in models.values()), {2})
        self.assertEqual(models["own_ridge"]["alpha"], 10_000)
        self.assertEqual(len(models["peer_ridge"]["features"]), 5)
        unsupported = [row for row in predictions if row["baseline"] is None]
        self.assertTrue(unsupported)
        self.assertTrue(all(row["peer_ridge"] is None for row in unsupported))
        fallback = [row for row in predictions if row["peer_fallback_reason"] == "no_peer_evidence"]
        self.assertTrue(fallback)
        self.assertTrue(all(row["peer_ridge"] == row["baseline"] for row in fallback))
        self.assertTrue(all(row["peer_correction"] is None for row in fallback))
        self.assertEqual(metrics["paired"]["count"], len(predictions) - len(unsupported))
        self.assertEqual(metrics["paired"]["peer_fallback_count"], len(fallback))
        self.assertEqual(metrics["peer_supported"]["count"], metrics["paired"]["count"] - len(fallback))
        self.assertAlmostEqual(metrics["peer_supported"]["baseline"]["mae"], 51.5)
        self.assertEqual(metrics["peer_supported"]["count"], 2)
        query = next(row for row in peer_rows(rows) if row.bond == "A" and row.day.day == 6)
        invalid = {**models, "peer_ridge": {**models["peer_ridge"], "intercept": -1e6}}
        scored = score_rows([query], invalid)[0]
        self.assertEqual(scored["peer_ridge"], 100)
        self.assertEqual(scored["peer_fallback_reason"], "invalid_ridge_price")
        with TemporaryDirectory() as directory:
            with patch("yubi_challenge.phase3.acquire", return_value={}), patch(
                "yubi_challenge.phase3.read_panel", return_value=(rows + future, {})
            ), patch("builtins.print"):
                self.assertEqual(main(["--phase3", "--output", directory]), 0)
            output = Path(directory)
            table = pq.read_table(output / "validation_predictions.parquet")
            self.assertEqual(table.num_rows, len(predictions))
            self.assertEqual({day.year for day in table["trd_exctn_dt"].to_pylist()}, {2022})
            self.assertEqual(json.loads((output / "validation_metrics.json").read_text()), metrics)
