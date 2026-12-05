"""Run the auditable offline Phase 1 experiment."""

import csv
import json
from pathlib import Path

from .data.acquire import acquire
from .data.audit import profile, read_panel
from .data.prepare import ID_MODULUS, PERIODS, link
from .data.schema import COLUMNS, validate
from .evaluation.baseline import predictions
from .evaluation.metrics import report


def write_json(path, value):
    path.write_text(json.dumps(value, default=str, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=[*COLUMNS, "reason"])
        writer.writeheader()
        writer.writerows(rows)


def run(panel: Path, output: Path, *, download=False):
    import pyarrow as pa
    import pyarrow.parquet as pq

    source = acquire(panel, download=download)
    rows, coverage = read_panel(panel)
    accepted, rejected, flagged = validate(rows)
    linked = list(link(accepted))
    audit = profile(accepted, rejected, flagged, linked)
    if len(rows) != audit["input_rows"]:
        raise ValueError("Panel validation did not account for every selected row")
    if set(audit["split_counts"]) != {name for name, _, _ in PERIODS}:
        raise ValueError("Empty chronological split")
    development = list(predictions(linked))
    metrics = report(development)
    output.mkdir(parents=True, exist_ok=True)
    write_json(output / "source_manifest.json", {**source, **coverage, "pyarrow": pa.__version__})
    write_json(output / "split_manifest.json", {
        "selection": f"big-endian first 8 bytes of SHA-256(UTF-8 ID) modulo {ID_MODULUS} == 0",
        "periods_start_inclusive_end_exclusive": PERIODS,
        "prior_context": "All earlier retained rows in source for selected IDs",
        "window_rationale": "Recent complete calendar years for development, with 2024 through the publisher's November 2025 cutoff reserved for final testing.",
    })
    write_json(output / "audit.json", audit)
    write_csv(output / "rejected_rows.csv", rejected)
    write_csv(output / "reconciliation_flags.csv", flagged)
    pq.write_table(pa.Table.from_pylist(development), output / "baseline_development_predictions.parquet")
    write_json(output / "baseline_development_metrics.json", metrics)
    return metrics["overall"]
