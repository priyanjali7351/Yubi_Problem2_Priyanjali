"""Evaluate two frozen serving rules on strictly chronological test queries."""

import csv
from datetime import date
from hashlib import file_digest
from importlib.metadata import version
from pathlib import Path
import platform

from .data.acquire import acquire
from .data.audit import read_panel
from .data.prepare import ID_MODULUS, PERIODS
from .data.schema import DAY, ID, PRICE
from .evaluation.intervals import METHODS, assess
from .evaluation.metrics import gap_bucket, summarize
from .phase1 import write_json
from .phase4 import calibrate, freeze, score_row
from .uncertainty.conformal import interval
from .valuation.peers import peer_rows

TEST_START, TEST_END = next((start, end) for name, start, end in PERIODS if name == "final_test")
DEMO = Path(__file__).resolve().parents[2] / "data" / "sample" / "observations.csv"


def read_demo():
    with DEMO.open(encoding="utf-8", newline="") as source:
        return [
            {ID: row["bond"], DAY: date.fromisoformat(row["day"]), PRICE: float(row["price"]),
             "prfull": float(row["price"]), "acclast": 0.0, "ff12num": int(row["industry"])}
            for row in csv.DictReader(source)
        ]


def point_metrics(rows):
    return {
        method: summarize([
            {"error": row[method] - row["target"] if row[method] is not None else None}
            for row in rows
        ])
        for method in METHODS
    }


def experiment(panel):
    model, calibration, train_labels = freeze(panel)
    fitted = calibrate(calibration)
    predictions = []
    for query in peer_rows(panel, end_before=TEST_END):
        if query.period != "final_test":
            continue
        row = score_row(query, model, explain=True)
        row["final_test"] = {
            method: interval(row[method], row["target"], fitted[method]) for method in METHODS
        }
        predictions.append(row)
    if not predictions:
        raise ValueError("No observations in the final evaluation period")

    intervals = assess(predictions, "final_test")
    buckets = intervals["by_gap"]
    groups = {
        "overall": predictions,
        "gap_8_plus": [r for r in predictions if (r["gap_days"] or 0) >= 8],
    }
    points = {name: point_metrics(rows) for name, rows in groups.items()}
    points["by_gap"] = {
        bucket: point_metrics([r for r in predictions if gap_bucket(r["gap_days"]) == bucket])
        for bucket in buckets
    }
    points["by_peer_evidence"] = {
        name: point_metrics([r for r in predictions if (r["peer_signal"] is not None) == present])
        for name, present in (("available", True), ("absent", False))
    }
    manifest = {
        "periods_start_inclusive_end_exclusive": PERIODS,
        "fit_labels": train_labels, "fit_count": model["fit_count"],
        "calibration_labels": len(calibration), "test_labels": len(predictions),
        "target": "Retained daily clean price in points per 100 par",
        "final_history_rule": "Earlier observations can enter the history of a later test day",
    }
    return model, fitted, predictions, {"point": points, "intervals": intervals}, manifest


def run(panel, output=None, *, download=False, demo=False):
    import pyarrow as pa
    import pyarrow.parquet as pq

    if demo:
        observations = read_demo()
        with DEMO.open("rb") as handle:
            source = {"kind": "synthetic_demo", "fixture_sha256": file_digest(handle, "sha256").hexdigest()}
    else:
        source = {"kind": "pinned_osbap", "id_hash_modulus": ID_MODULUS, **acquire(panel, download=download)}
        observations, _ = read_panel(panel, end_before=TEST_END)
    model, fitted, rows, metrics, manifest = experiment(observations)
    if output is not None:
        output.mkdir(parents=True, exist_ok=True)
        write_json(output / "run_manifest.json", {
            **manifest, "source": source, "python": platform.python_version(),
            "dependencies": {name: version(name) for name in ("numpy", "pyarrow", "scikit-learn")},
        })
        write_json(output / "model.json", model)
        write_json(output / "calibration.json", fitted)
        write_json(output / "final_metrics.json", metrics)
        pq.write_table(pa.Table.from_pylist(rows), output / "final_predictions.parquet")
    return {
        "source": source["kind"],
        "point": {name: metrics["point"][name] for name in ("overall", "gap_8_plus")},
        "intervals": {name: metrics["intervals"][name] for name in ("overall", "gap_8_plus")},
        **({"example": next((row for row in rows if row["peer_correction"] is not None), rows[0])} if demo else {}),
    }
