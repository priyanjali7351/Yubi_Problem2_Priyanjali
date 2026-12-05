from importlib.util import find_spec
from unittest import TestCase, skipUnless

from test_phase2_features import observation
from yubi_challenge.valuation.features import feature_rows


@skipUnless(find_spec("sklearn"), "Phase 2 dependencies not installed")
class RidgeTests(TestCase):
    def test_train_only_fit_explanation_and_constant_feature(self):
        from yubi_challenge.valuation.ridge import fit, predict

        rows = feature_rows([
            observation("A", "2018-01-01", 100),
            observation("A", "2018-01-02", 102),
            observation("A", "2019-01-01", 103),
            observation("A", "2019-01-02", 104),
            observation("A", "2022-01-01", 1e9),
            observation("B", "2022-01-01", 90),
        ])
        model = fit(rows[:2], 1)
        self.assertEqual(model["intercept"], 1)
        self.assertEqual(model["means"][0], 102.5)
        self.assertEqual(model["scales"][-1], 1)
        self.assertEqual(predict(rows[2], model)["ridge"], 105)
        self.assertIsNone(predict(rows[3], model)["ridge"])
        with self.assertRaisesRegex(ValueError, "training"):
            fit(rows, 1)
        fallback = predict(rows[2], {**model, "intercept": -1e6})
        self.assertEqual(fallback["ridge"], 104)
        self.assertEqual(fallback["fallback_reason"], "invalid_ridge_price")
