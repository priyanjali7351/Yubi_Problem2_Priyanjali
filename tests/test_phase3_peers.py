from datetime import date
from math import log
from unittest import TestCase

from test_phase2_features import observation


def priced(bond, day, price, industry=1):
    return dict(observation(bond, day, price), ff12num=industry)


def peer_panel():
    series = {
        "A": (1, {3: 100, 6: 103}),
        "B": (1, {2: 100, 3: 110, 4: 121, 5: 121, 6: 999}),
        "C": (1, {2: 200, 3: 200, 4: 242}),
        "D": (2, {2: 50, 3: 70, 4: 90, 5: 110, 6: 130}),
        "E": (1, {3: 100, 5: 200}),
    }
    return [priced(bond, f"2022-01-{day:02}", price, industry)
            for bond, (industry, observations) in series.items()
            for day, price in observations.items()]


class PeerSignalTests(TestCase):
    def target(self, panel, day=6):
        from yubi_challenge.valuation.peers import peer_rows

        return next(row for row in peer_rows(panel) if row.bond == "A"
                    and row.day == date(2022, 1, day))

    def test_open_window_consecutive_peer_returns_and_coverage(self):
        panel = peer_panel()
        target = self.target(list(reversed(panel)))
        evidence = target.evidence
        self.assertAlmostEqual(evidence.signal, (log(1.1) + log(1.21)) / 2, delta=1e-12)
        self.assertEqual((evidence.eligible_dates, evidence.covered_dates, evidence.contributions), (2, 2, 3))
        self.assertEqual((evidence.latest_day, evidence.coverage), (date(2022, 1, 5), 1))
        self.assertEqual(target.previous_day, date(2022, 1, 3))
        self.assertEqual(target.features[-1], evidence.signal)
        self.assertEqual(self.target([*panel, panel[4]]), target)
        missing_day = self.target([row for row in panel if (row["cusip_id"], row["trd_exctn_dt"])
                                   != ("B", date(2022, 1, 5))]).evidence
        self.assertEqual((missing_day.eligible_dates, missing_day.covered_dates, missing_day.contributions),
                         (2, 1, 2))
        self.assertEqual((missing_day.latest_day, missing_day.coverage), (date(2022, 1, 4), 0.5))
        self.assertEqual(missing_day.signal, evidence.signal)

    def test_provenance_missing_industry_and_empty_window(self):
        panel = peer_panel()
        target = self.target(panel)
        changed = self.target([
            panel[0], dict(panel[1], pr=291, ff12num=2), *panel[2:],
            priced("B", "2022-01-07", 999), priced("B", "2023-01-01", -100),
            priced("C", "2024-01-01", -100),
        ])
        self.assertEqual(changed.features, target.features)
        self.assertEqual(changed.evidence, target.evidence)
        for industry in (None, 0, 13, True, 1.0, "1", 3):
            with self.subTest(industry=industry):
                unavailable = self.target([dict(panel[0], ff12num=industry), *panel[1:]])
                self.assertIsNone(unavailable.evidence.signal)
                self.assertEqual(unavailable.evidence.coverage, 0)
                self.assertEqual(unavailable.evidence.contributions, 0)
                self.assertEqual(unavailable.features[-1], 0)
        empty = self.target([panel[0], priced("A", "2022-01-04", 105), *panel[2:]], day=4)
        self.assertEqual(empty.evidence.eligible_dates, 0)
        self.assertIsNone(empty.evidence.coverage)
        self.assertIsNone(empty.evidence.signal)

    def test_endpoint_industry_and_observed_zero_return(self):
        panel = peer_panel()
        moved_prior = [dict(row, ff12num=2) if row["cusip_id"] == "B"
                       and row["trd_exctn_dt"] == date(2022, 1, 3) else row for row in panel]
        self.assertEqual(self.target(moved_prior).evidence, self.target(panel).evidence)
        zero = self.target([
            priced("A", "2022-01-02", 100), priced("A", "2022-01-04", 101),
            priced("B", "2022-01-02", 70), priced("B", "2022-01-03", 70),
        ], day=4).evidence
        self.assertEqual((zero.signal, zero.coverage, zero.contributions), (0, 1, 1))
