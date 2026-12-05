"""Score stale, own-history and peer models on shared validation cases."""

from collections import defaultdict
from math import fsum

from ..data.schema import DAY, ID
from .metrics import gap_bucket, summarize

MODELS = ("baseline", "own_ridge", "peer_ridge")


def paired(rows):
    supported = [row for row in rows if all(row[f"{model}_error"] is not None for model in MODELS)]
    model_metrics = {
        model: summarize([{"error": row[f"{model}_error"]} for row in supported])
        for model in MODELS
    }
    mae_differences = {}
    for candidate, comparator in (("own_ridge", "baseline"), ("peer_ridge", "baseline"),
                                  ("peer_ridge", "own_ridge")):
        mae_differences[f"{candidate}_minus_{comparator}"] = (
            fsum(abs(row[f"{candidate}_error"]) - abs(row[f"{comparator}_error"])
                 for row in supported) / len(supported) if supported else None
        )
    support = {model: sum(row[f"{model}_error"] is not None for row in rows) for model in MODELS}
    peer_evidence = sum(row["peer_signal"] is not None for row in rows)
    return {
        "labeled": len(rows), "count": len(supported), **model_metrics,
        "served_support": support,
        "served_support_fraction": {model: count / len(rows) if rows else None
                                    for model, count in support.items()},
        "distinct_bonds": len({row[ID] for row in supported}),
        "distinct_dates": len({row[DAY] for row in supported}),
        "paired_mae_differences": mae_differences,
        "peer_evidence_count": peer_evidence,
        "peer_evidence_fraction": peer_evidence / len(supported) if supported else None,
        "own_fallback_count": sum(row["own_fallback_reason"] is not None for row in rows),
        "peer_fallback_count": sum(row["peer_fallback_reason"] is not None for row in rows),
        "peer_missing_evidence_count": sum(row["peer_fallback_reason"] == "no_peer_evidence" for row in rows),
        "peer_invalid_price_count": sum(row["peer_fallback_reason"] == "invalid_ridge_price" for row in rows),
    }


def comparison(rows):
    if len({(row[ID], row[DAY]) for row in rows}) != len(rows):
        raise ValueError("Duplicate validation bond-day")
    gaps = defaultdict(list)
    quarters = defaultdict(list)
    for row in rows:
        gaps[gap_bucket(row["gap_days"])].append(row)
        day = row[DAY]
        quarters[f"{day.year}Q{(day.month - 1) // 3 + 1}"].append(row)
    return {
        "paired": paired(rows),
        "gap_8_plus": paired([row for row in rows if row["gap_days"] is not None and row["gap_days"] >= 8]),
        "by_gap": {key: paired(group) for key, group in sorted(gaps.items())},
        "by_quarter": {key: paired(group) for key, group in sorted(quarters.items())},
        "peer_supported": paired([row for row in rows if row["peer_signal"] is not None]),
    }


def passes_mae_gate(metrics):
    return all(group["count"] > 0
               and group["peer_ridge"]["mae"] < min(group["baseline"]["mae"], group["own_ridge"]["mae"])
               for group in (metrics["paired"], metrics["gap_8_plus"]))
