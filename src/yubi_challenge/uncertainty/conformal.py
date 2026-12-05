"""Nominal 90% split-conformal intervals in clean-price points."""

from math import isfinite


def fit_radius(errors):
    scores = list(errors)
    if any(not isfinite(value) or value < 0 for value in scores):
        raise ValueError("Calibration errors must be finite and nonnegative")
    n = len(scores)
    rank = (9 * (n + 1) + 9) // 10
    radius = sorted(scores)[rank - 1] if rank <= n else None
    return {
        "n": n, "rank": rank, "radius": radius, "nominal_coverage": 0.9,
        "alpha": 0.1, "unavailable_reason": (
            "insufficient_calibration_scores" if radius is None else None
        ),
    }


def interval(center, target, calibrator):
    radius = calibrator["radius"]
    if center is None or radius is None:
        return {
            "lower": None, "upper": None, "width": None, "covered": None,
            "unavailable_reason": (
                "no_point_prediction" if center is None else calibrator["unavailable_reason"]
            ),
        }
    lower, upper = center - radius, center + radius
    width = upper - lower
    if not all(map(isfinite, (lower, upper, width))):
        raise ValueError("Prediction interval bounds and width must be finite")
    return {
        "lower": lower, "upper": upper, "width": width,
        "covered": lower <= target <= upper, "unavailable_reason": None,
    }
