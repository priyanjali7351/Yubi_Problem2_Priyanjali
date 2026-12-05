from datetime import date
from math import log1p
from unittest import TestCase

from yubi_challenge.valuation.features import feature_rows


def observation(bond, day, price):
    return {"cusip_id": bond, "trd_exctn_dt": date.fromisoformat(day), "pr": price}


class FeatureTests(TestCase):
    def test_history_is_strict_and_holds_out_future_periods(self):
        panel = [
            observation("A", "2022-01-10", 99),
            observation("A", "2022-01-05", 102),
            observation("B", "2022-01-09", 999),
            observation("A", "2018-01-02", 100),
        ]
        first, query, no_history = feature_rows(panel)
        self.assertEqual(first.features[2:], (0, 1))
        self.assertEqual(query.features, (102, log1p(5), 2, 0))
        self.assertEqual(query.previous_day, date(2022, 1, 5))
        self.assertEqual(query.second_previous_day, date(2018, 1, 2))
        self.assertIsNone(no_history.features)
        updated = [dict(panel[0], pr=291, ytm=123), *panel[1:],
                   observation("A", "2023-01-01", 500),
                   observation("A", "2024-01-01", 600)]
        self.assertEqual(feature_rows(updated)[1].features, query.features)
        self.assertEqual(feature_rows(updated)[1].target, 291)
        self.assertEqual(feature_rows(updated[1:] + panel[:1]), [first, query, no_history])

    def test_same_day_duplicates_cannot_enter_history(self):
        row = observation("A", "2022-01-10", 99)
        self.assertEqual(feature_rows([row, row]), feature_rows([row]))
        with self.assertRaisesRegex(ValueError, "conflicting_duplicate"):
            feature_rows([row, dict(row, pr=101)])
