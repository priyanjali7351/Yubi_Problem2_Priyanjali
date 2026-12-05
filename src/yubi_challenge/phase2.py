"""Choose a ridge correction on 2022 validation and export its evidence."""

from importlib.metadata import version
from math import fsum
import platform

from .data.acquire import acquire
from .data.audit import read_panel
from .data.prepare import ID_MODULUS, PERIODS
from .data.schema import DAY, ID
from .evaluation.compare import comparison
from .phase1 import write_json
from .valuation.features import FEATURES, feature_rows
from .valuation.ridge import ALPHAS, fit, predict


def score_rows(rows, model):
    output = []
    for row in rows:
        predicted = predict(row, model)
        output.append({
            ID: row.bond, DAY: row.day, "period": row.period, "target": row.target,
            "previous_day": row.previous_day, "second_previous_day": row.second_previous_day,
            "gap_days": row.gap_days, "previous_price": row.baseline, "baseline": row.baseline,
            "features": dict(zip(FEATURES, row.features, strict=True)) if row.features is not None else None,
            **predicted,
            "baseline_error": row.baseline - row.target if row.baseline is not None else None,
            "ridge_error": predicted["ridge"] - row.target if predicted["ridge"] is not None else None,
        })
    return output


def experiment(panel):
    features = feature_rows(panel)
    training = [row for row in features if row.period == "train"]
    validation = [row for row in features if row.period == "validation"]
    supported = [row for row in validation if row.baseline is not None]
    if not supported:
        raise ValueError("No supported validation rows")
    search = []
    for alpha in ALPHAS:
        model = fit(training, alpha)
        mae = fsum(abs(predict(row, model)["ridge"] - row.target) for row in supported) / len(supported)
        search.append({"alpha": alpha, "mae": mae})
    chosen = min(search, key=lambda trial: (trial["mae"], -trial["alpha"]))
    model = fit(training, chosen["alpha"], verify=validation)
    predictions = score_rows(validation, model)
    metrics = comparison(predictions)
    manifest = {
        "periods_start_inclusive_end_exclusive": PERIODS,
        "id_hash_modulus": ID_MODULUS, "features": list(FEATURES),
        "alpha_search": search, "selected_alpha": model["alpha"],
        "train_labels": len(training), "fit_count": model["fit_count"],
        "validation_labels": len(validation), "validated_explanations": len(supported),
        "benchmark": {"status": "deferred", "reason": "Historical cutoff availability and coverage unverified"},
    }
    return model, predictions, metrics, manifest


def run(panel, output, *, download=False):
    import pyarrow as pa
    import pyarrow.parquet as pq

    source = acquire(panel, download=download)
    rows, _ = read_panel(panel)
    model, predictions, metrics, manifest = experiment(rows)
    output.mkdir(parents=True, exist_ok=True)
    write_json(output / "run_manifest.json", {
        **manifest, "source": source, "python": platform.python_version(),
        "dependencies": {package: version(package) for package in
                         ("pyarrow", "numpy", "scipy", "scikit-learn", "joblib",
                          "cloudpickle", "narwhals", "threadpoolctl")},
    })
    write_json(output / "model.json", model)
    pq.write_table(pa.Table.from_pylist(predictions), output / "validation_predictions.parquet")
    write_json(output / "validation_metrics.json", metrics)
    return {key: metrics[key] for key in ("paired", "gap_8_plus")}
