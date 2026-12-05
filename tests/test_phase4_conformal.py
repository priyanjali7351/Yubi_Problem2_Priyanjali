from unittest import TestCase

from yubi_challenge.uncertainty.conformal import fit_radius, interval


class ConformalTests(TestCase):
    def test_exact_order_statistic_and_inclusive_bounds(self):
        errors = [*range(19, 0, -2), *range(2, 19, 2)]
        peer = fit_radius(errors)
        stale = fit_radius([2 * error for error in errors])
        self.assertEqual((peer["n"], peer["rank"], peer["radius"]), (19, 18, 18))
        self.assertEqual((stale["rank"], stale["radius"]), (18, 36))
        self.assertEqual(fit_radius(reversed(errors)), peer)
        self.assertEqual(interval(100, 82, peer), {
            "lower": 82, "upper": 118, "width": 36, "covered": True, "unavailable_reason": None,
        })
        self.assertTrue(interval(100, 118, peer)["covered"])
        self.assertFalse(interval(100, 119, peer)["covered"])
        self.assertEqual(interval(100, 100, stale)["width"], 72)

    def test_minimum_support_ties_and_invalid_scores(self):
        nine = fit_radius([2] * 7 + [9, 9])
        self.assertEqual((nine["rank"], nine["radius"]), (9, 9))
        eight = fit_radius([1] * 8)
        self.assertEqual((eight["n"], eight["rank"], eight["radius"]), (8, 9, None))
        self.assertEqual(interval(100, 100, eight)["unavailable_reason"], "insufficient_calibration_scores")
        self.assertEqual(fit_radius([])["rank"], 1)
        self.assertEqual(interval(None, 100, eight)["unavailable_reason"], "no_point_prediction")
        zero = interval(100, 100, fit_radius([0] * 9))
        self.assertEqual((zero["lower"], zero["upper"], zero["width"], zero["covered"]), (100, 100, 0, True))
        self.assertEqual(interval(1, 1, nine)["lower"], -8)
        for invalid in (-1, float("nan"), float("inf")):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                fit_radius([0, invalid])

    def test_paired_support_and_coverage_denominators(self):
        from yubi_challenge.evaluation.intervals import assess, summary

        def row(index, center, target, evidence=None):
            record = {"cusip_id": str(index), "trd_exctn_dt": index, "gap_days": 8 if center else None,
                      "peer_signal": evidence, "peer_fallback_reason": None, "stale": center, "peer_ridge": center}
            record["full_2023"] = {
                method: interval(center, target, fit_radius([1] * 9)) for method in ("stale", "peer_ridge")
            }
            return record

        rows = [row(1, 100, 99, 0.0), row(2, 100, 101), row(3, 100, 102), row(4, None, 100)]
        result = assess(rows, "full_2023")
        self.assertEqual(result["overall"]["paired_point_supported"], 3)
        self.assertEqual(result["overall"]["paired_interval_issued"], 3)
        self.assertEqual(result["overall"]["peer_ridge"], {
            "labeled": 4, "point_supported": 3, "interval_issued": 3, "covered": 2,
            "coverage": 2 / 3, "mean_width": 2, "interval_support": 3 / 4,
        })
        self.assertEqual(result["by_peer_evidence"]["available"]["labeled"], 1)
        self.assertIsNone(result["by_gap"]["unavailable"]["stale"]["coverage"])
        self.assertIsNone(summary([], "full_2023")["stale"]["interval_support"])
