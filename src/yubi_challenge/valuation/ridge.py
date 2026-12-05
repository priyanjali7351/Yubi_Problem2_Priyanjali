"""Fit standardized residuals and serve additive explanations."""

from math import isclose, isfinite

import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .features import FEATURES

ALPHAS = tuple(10.0 ** power for power in range(-4, 5))


def fit(rows, alpha, *, features=FEATURES, verify=()):
    if any(row.period != "train" for row in rows):
        raise ValueError("Ridge fit accepts training rows only")
    supported = [row for row in rows if row.features is not None]
    if not supported:
        raise ValueError("No supported training rows")
    matrix = np.asarray([row.features for row in supported], dtype=np.float64)
    residuals = np.asarray([row.target - row.baseline for row in supported], dtype=np.float64)
    pipeline = make_pipeline(StandardScaler(), Ridge(alpha=alpha, solver="cholesky"))
    pipeline.fit(matrix, residuals)
    scaler, ridge = pipeline.steps[0][1], pipeline.steps[1][1]
    model = {
        "alpha": alpha, "features": list(features), "fit_count": len(supported),
        "solver": "cholesky", "intercept": float(ridge.intercept_),
        "means": scaler.mean_.tolist(), "scales": scaler.scale_.tolist(),
        "coefficients": ridge.coef_.tolist(),
    }
    validation = [row for row in verify if row.features is not None]
    if validation:
        expected = pipeline.predict(np.asarray([row.features for row in validation], dtype=np.float64))
        if any(not isclose(predict(row, model)["correction"], value, rel_tol=1e-12, abs_tol=1e-12)
               for row, value in zip(validation, expected, strict=True)):
            raise ValueError("Exported coefficients failed correction reconstruction")
    return model


def predict(row, model):
    if row.features is None:
        return {
            "correction": None, "contributions": None, "ridge": None,
            "fallback_reason": None, "unavailable_reason": "no_earlier_retained_observation",
        }
    contributions = {
        name: ((value - mean) / scale) * coefficient
        for name, value, mean, scale, coefficient in zip(
            model["features"], row.features, model["means"], model["scales"], model["coefficients"], strict=True
        )
    }
    correction = model["intercept"] + sum(contributions.values())
    candidate = row.baseline + correction
    valid = isfinite(candidate) and candidate > 0
    return {
        "correction": correction if isfinite(correction) else None,
        "contributions": contributions if all(map(isfinite, contributions.values())) else None,
        "ridge": candidate if valid else row.baseline,
        "fallback_reason": None if valid else "invalid_ridge_price",
        "unavailable_reason": None,
    }
