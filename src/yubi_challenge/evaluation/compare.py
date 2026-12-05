"""Paired scoring on identical development bond-days."""

from collections import defaultdict
from math import fsum

from ..data.schema import DAY, ID
from .metrics import gap_bucket, summarize


def paired(rows):
    supported = [row for row in rows if row["baseline_error"] is not None and row["ridge_error"] is not None]
    base = summarize([{"error": row["baseline_error"]} for row in supported])
    ridge = summarize([{"error": row["ridge_error"]} for row in supported])
    baseline_count = sum(row["baseline_error"] is not None for row in rows)
    ridge_count = sum(row["ridge_error"] is not None for row in rows)
    return {
        "labeled": len(rows), "count": len(supported),
        "baseline_supported": baseline_count,
        "ridge_supported": ridge_count,
        "baseline_support_fraction": baseline_count / len(rows) if rows else None,
        "ridge_support_fraction": ridge_count / len(rows) if rows else None,
        "fallback_count": sum(row["fallback_reason"] is not None for row in rows),
        "distinct_bonds": len({row[ID] for row in supported}),
        "distinct_dates": len({row[DAY] for row in supported}),
        "baseline": base, "ridge": ridge,
        "paired_mae_difference": fsum(
            abs(row["ridge_error"]) - abs(row["baseline_error"]) for row in supported
        ) / len(supported) if supported else None,
    }


def comparison(rows):
    keys = {(row[ID], row[DAY]) for row in rows}
    if len(keys) != len(rows):
        raise ValueError("Duplicate validation bond-day")
    gaps = defaultdict(list)
    quarters = defaultdict(list)
    stale = []
    for row in rows:
        gaps[gap_bucket(row["gap_days"])].append(row)
        quarter = (row[DAY].month - 1) // 3 + 1
        quarters[f"{row[DAY].year}Q{quarter}"].append(row)
        if row["gap_days"] is not None and row["gap_days"] >= 8:
            stale.append(row)
    return {
        "paired": paired(rows), "gap_8_plus": paired(stale),
        "by_gap": {key: paired(group) for key, group in sorted(gaps.items())},
        "by_quarter": {key: paired(group) for key, group in sorted(quarters.items())},
    }
