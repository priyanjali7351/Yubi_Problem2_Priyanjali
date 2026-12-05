"""Freeze the Phase 3 estimator and calibrate its served prices on 2023."""

from datetime import date
from importlib.metadata import version
import platform

from .data.acquire import acquire
from .data.audit import read_panel
from .data.prepare import ID_MODULUS, PERIODS
from .data.schema import DAY, ID
from .evaluation.intervals import METHODS, assess
from .phase1 import write_json
from .phase3 import peer_prediction
from .uncertainty.conformal import fit_radius, interval
from .valuation.peers import PEER_FEATURES, peer_rows
from .valuation.ridge import fit

CALIBRATION_START, CALIBRATION_END = next(
    (start, end) for name, start, end in PERIODS if name == "calibration"
)
MIDPOINT = date(2023, 7, 1)
PEER_ALPHA = 0.0001  # Selected on 2022 in Phase 3.


def score_row(row, model, *, explain=False):
    peer = peer_prediction(row, model)
    evidence = row.evidence
    scores = {
        ID: row.bond, DAY: row.day, "period": row.period, "target": row.target,
        "previous_day": row.previous_day, "second_previous_day": row.second_previous_day,
        "gap_days": row.gap_days, "stale": row.baseline, "peer_ridge": peer["ridge"],
        "peer_fallback_reason": peer["fallback_reason"],
        "point_unavailable_reason": peer["unavailable_reason"],
        "prior_industry": evidence.prior_industry, "peer_signal": evidence.signal,
        "peer_eligible_dates": evidence.eligible_dates, "peer_covered_dates": evidence.covered_dates,
        "peer_contributions": evidence.contributions, "peer_latest_day": evidence.latest_day,
        "peer_coverage": evidence.coverage,
    }
    for method in METHODS:
        center = scores[method]
        scores[f"{method}_abs_residual"] = None if center is None else abs(center - row.target)
    if explain:
        scores["peer_correction"] = peer["correction"]
        scores["peer_feature_contributions"] = peer["contributions"]
    return scores


def calibrate(rows):
    return {
        method: fit_radius(row[f"{method}_abs_residual"] for row in rows if row[method] is not None)
        for method in METHODS
    }


def freeze(panel):
    features = peer_rows(panel, end_before=CALIBRATION_END)
    training = [row for row in features if row.period == "train"]
    model = fit(training, PEER_ALPHA, features=PEER_FEATURES)
    rows = [score_row(row, model) for row in features if row.period == "calibration"]
    return model, rows, len(training)


def experiment(panel):
    model, rows, train_labels = freeze(panel)
    early = [row for row in rows if row[DAY] < MIDPOINT]
    late = [row for row in rows if row[DAY] >= MIDPOINT]
    calibrators = {"full_2023": calibrate(rows), "forward_h2": calibrate(early)}
    for row in rows:
        for window, fitted in calibrators.items():
            row[window] = None if window == "forward_h2" and row[DAY] < MIDPOINT else {
                method: interval(row[method], row["target"], fitted[method]) for method in METHODS
            }
    metrics = {
        "full_2023": {"interpretation": "Calibration-sample inclusion", **assess(rows, "full_2023")},
        "forward_h2": {"interpretation": "January–June fit, July–December diagnostic",
                       **assess(late, "forward_h2")},
    }
    manifest = {
        "id_hash_modulus": ID_MODULUS, "periods_start_inclusive_end_exclusive": PERIODS,
        "feature_order": list(PEER_FEATURES), "peer_alpha": PEER_ALPHA,
        "train_labels": train_labels, "fit_count": model["fit_count"],
        "calibration_start": CALIBRATION_START, "excluded_from": CALIBRATION_END,
        "diagnostic_cutoff": MIDPOINT, "calibration_labels": len(rows),
        "coverage_target": "Observed clean price conditional on a retained bond-day and an issued interval",
        "groups": {"gap": "Calendar days between retained own observations",
                   "long_gap": "8 or more calendar days",
                   "peer_evidence": "Peer log-return signal present or absent"},
    }
    return model, calibrators, rows, metrics, manifest


def run(panel, output, *, download=False):
    import pyarrow as pa
    import pyarrow.parquet as pq

    source = acquire(panel, download=download)
    panel_rows, _ = read_panel(panel, end_before=CALIBRATION_END)
    model, calibrators, rows, metrics, manifest = experiment(panel_rows)
    output.mkdir(parents=True, exist_ok=True)
    write_json(output / "run_manifest.json", {
        **manifest, "source": source, "python": platform.python_version(),
        "dependencies": {name: version(name) for name in ("numpy", "pyarrow", "scikit-learn")},
    })
    write_json(output / "model.json", model)
    write_json(output / "calibration.json", calibrators)
    pq.write_table(pa.Table.from_pylist(rows), output / "calibration_predictions.parquet")
    write_json(output / "interval_metrics.json", metrics)
    return {window: {key: item[key] for key in ("interpretation", "overall", "gap_8_plus")}
            for window, item in metrics.items()}
