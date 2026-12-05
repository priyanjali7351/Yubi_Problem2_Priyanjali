from datetime import date
from hashlib import sha256
from unittest import TestCase

from yubi_challenge.data.prepare import link, period_for, selected_id
from yubi_challenge.evaluation.baseline import predictions


def row(bond, day, price, year=2020):
    return {"cusip_id": bond, "trd_exctn_dt": date(year, 1, day), "pr": price}


class TemporalBaselineTests(TestCase):
    def test_only_earlier_own_bond_prices_survive_reordering_and_future_additions(self):
        panel = [row("A", 10, 99), row("B", 3, 901), row("A", 2, 100), row("A", 5, 102)]
        expected = list(predictions(link(panel)))
        a = [result for result in expected if result["cusip_id"] == "A"]
        self.assertEqual([(result["prediction"], result["gap_days"]) for result in a],
                         [(None, None), (100, 3), (102, 5)])
        self.assertEqual([result["error"] for result in a], [None, -2, 3])
        self.assertEqual(expected, list(predictions(link(reversed(panel)))))
        self.assertEqual(expected, list(predictions(link([*panel, row("A", 1, 999, 2024)]))))
        with self.assertRaisesRegex(ValueError, "Non-unique date"):
            list(link([*panel, row("A", 2, 777)]))

    def test_pre_window_context_and_split_boundaries(self):
        rows = list(predictions(link([row("A", 1, 99, 2019), row("A", 1, 105, 2018)])))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["prediction"], 105)
        self.assertEqual([period_for(date(year, 1, 1)) for year in (2018, 2019, 2022, 2023, 2024, 2026)],
                         [None, "train", "validation", "calibration", "final_test", None])
        keys = [f"{index:09}" for index in range(200)]
        expected = [key for key in keys if int(sha256(key.encode()).hexdigest()[:16], 16) % 64 == 0]
        self.assertTrue(expected)
        self.assertEqual([key for key in keys if selected_id(key)], expected)
