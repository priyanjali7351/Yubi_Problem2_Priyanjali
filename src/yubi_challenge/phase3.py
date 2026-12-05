"""Test whether lagged peer price movements improve the stale-price baseline."""

from dataclasses import replace
from importlib.metadata import version
from math import fsum
import platform

from .data.acquire import acquire
from .data.audit import read_panel
from .data.prepare import ID_MODULUS, PERIODS
from .data.schema import DAY, ID
from .evaluation.peer_compare import comparison, passes_mae_gate
from .phase1 import write_json
from .valuation.features import FEATURES
from .valuation.peers import PEER_FEATURES, peer_rows
from .valuation.ridge import ALPHAS, fit, predict

OWN_ALPHA = 10_000.0


def own_row(row):
    if row.features is None:
        return row
    return replace(row, features=row.features[:-1])


def peer_prediction(row, model):
    if row.baseline is not None and row.evidence.signal is None:
        return {
            "ridge": row.baseline, "correction": None, "contributions": None,
            "fallback_reason": "no_peer_evidence", "unavailable_reason": None,
        }
    return predict(row, model)


def score_rows(rows, models):
    output = []
    for row in rows:
        own = predict(own_row(row), models["own_ridge"])
        peer = peer_prediction(row, models["peer_ridge"])
        evidence = row.evidence
        output.append({
            ID: row.bond, DAY: row.day, "period": row.period, "target": row.target,
            "previous_day": row.previous_day, "second_previous_day": row.second_previous_day,
            "gap_days": row.gap_days, "previous_price": row.baseline, "baseline": row.baseline,
            "baseline_error": row.baseline - row.target if row.baseline is not None else None,
            "own_ridge": own["ridge"], "peer_ridge": peer["ridge"],
            "own_ridge_error": own["ridge"] - row.target if own["ridge"] is not None else None,
            "peer_ridge_error": peer["ridge"] - row.target if peer["ridge"] is not None else None,
            "features": dict(zip(PEER_FEATURES, row.features, strict=True)) if row.features is not None else None,
            "own_correction": own["correction"], "peer_correction": peer["correction"],
            "own_contributions": own["contributions"], "peer_feature_contributions": peer["contributions"],
            "own_fallback_reason": own["fallback_reason"], "peer_fallback_reason": peer["fallback_reason"],
            "unavailable_reason": own["unavailable_reason"],
            "prior_industry": evidence.prior_industry, "peer_signal": evidence.signal,
            "peer_eligible_dates": evidence.eligible_dates, "peer_covered_dates": evidence.covered_dates,
            "peer_contributions": evidence.contributions, "peer_latest_day": evidence.latest_day,
            "peer_coverage": evidence.coverage,
        })
    return output


def experiment(panel):
    rows = peer_rows(panel)
    training = [row for row in rows if row.period == "train"]
    validation = [row for row in rows if row.period == "validation"]
    supported = [row for row in validation if row.baseline is not None]
    if not supported:
        raise ValueError("No supported validation rows")
    own = fit([own_row(row) for row in training], OWN_ALPHA, verify=[own_row(row) for row in validation])
    search = []
    for alpha in ALPHAS:
        trial = fit(training, alpha, features=PEER_FEATURES)
        mae = fsum(abs(peer_prediction(row, trial)["ridge"] - row.target) for row in supported) / len(supported)
        search.append({"alpha": alpha, "mae": mae})
    chosen = min(search, key=lambda trial: (trial["mae"], -trial["alpha"]))
    peer_supported = [row for row in supported if row.evidence.signal is not None]
    peer = fit(training, chosen["alpha"], features=PEER_FEATURES, verify=peer_supported)
    models = {"own_ridge": own, "peer_ridge": peer}
    predictions = score_rows(validation, models)
    metrics = comparison(predictions)
    overall = metrics["paired"]
    manifest = {
        "periods_start_inclusive_end_exclusive": PERIODS,
        "id_hash_modulus": ID_MODULUS, "own_features": list(FEATURES), "peer_features": list(PEER_FEATURES),
        "feature_definitions": {
            "last_clean_price": "Last retained clean price of the target bond",
            "log1p_gap_days": "log1p of calendar days since that observation",
            "last_price_change": "Last retained price minus second-last retained price, zero when missing",
            "missing_second_prior": "Indicator for a missing second-last retained observation",
            "peer_log_return_sum": "Sum of daily medians of eligible peer log returns in the open own-price gap",
        },
        "peer_method": {
            "calendar": "Distinct dates in the validated selected panel before calibration",
            "endpoints": "Strictly after own prior day and strictly before target day",
            "return": "Natural logarithm of current over previous retained clean price on consecutive panel dates",
            "industry": "FF12 integer from 1 through 12, own prior observation and peer endpoint",
            "missing_training_signal": 0.0, "fallback": "stale price on missing evidence or invalid price",
        },
        "alpha_search": search, "own_alpha": own["alpha"], "selected_alpha": peer["alpha"],
        "train_labels": len(training), "fit_count": peer["fit_count"],
        "train_peer_evidence_count": sum(row.evidence.signal is not None for row in training),
        "validation_labels": len(validation), "validated_peer_explanations": len(peer_supported),
        **{key: overall[key] for key in ("distinct_bonds", "distinct_dates", "served_support",
                                         "peer_evidence_count", "own_fallback_count", "peer_fallback_count",
                                         "peer_missing_evidence_count", "peer_invalid_price_count")},
        "peer_mae_gate_passed": passes_mae_gate(metrics),
    }
    return models, predictions, metrics, manifest


def run(panel, output, *, download=False):
    import pyarrow as pa
    import pyarrow.parquet as pq

    source = acquire(panel, download=download)
    rows, _ = read_panel(panel)
    models, predictions, metrics, manifest = experiment(rows)
    output.mkdir(parents=True, exist_ok=True)
    write_json(output / "run_manifest.json", {
        **manifest, "source": source, "python": platform.python_version(),
        "dependencies": {package: version(package) for package in
                         ("pyarrow", "numpy", "scipy", "scikit-learn", "joblib",
                          "cloudpickle", "narwhals", "threadpoolctl")},
    })
    write_json(output / "model.json", models)
    pq.write_table(pa.Table.from_pylist(predictions), output / "validation_predictions.parquet")
    write_json(output / "validation_metrics.json", metrics)
    return {**{key: metrics[key] for key in ("paired", "gap_8_plus", "peer_supported")},
            "peer_mae_gate_passed": manifest["peer_mae_gate_passed"]}
