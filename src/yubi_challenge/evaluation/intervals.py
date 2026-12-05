"""Score interval availability and conditional inclusion on aligned bond-days."""

from math import fsum

from ..data.schema import DAY, ID
from .metrics import gap_bucket

METHODS = ("stale", "peer_ridge")


def summary(rows, window):
    labeled = len(rows)
    points = [row for row in rows if all(row[method] is not None for method in METHODS)]
    paired = [row for row in points if all(row[window][method]["width"] is not None for method in METHODS)]
    result = {
        "labeled": labeled, "paired_point_supported": len(points),
        "paired_interval_issued": len(paired),
        "peer_fallback_count": sum(row["peer_fallback_reason"] is not None for row in rows),
        "distinct_bonds": len({row[ID] for row in paired}),
        "distinct_dates": len({row[DAY] for row in paired}),
    }
    for method in METHODS:
        issued = [row[window][method] for row in rows if row[window][method]["width"] is not None]
        covered = sum(record["covered"] for record in issued)
        result[method] = {
            "labeled": labeled, "point_supported": sum(row[method] is not None for row in rows),
            "interval_issued": len(issued), "covered": covered,
            "coverage": covered / len(issued) if issued else None,
            "mean_width": fsum(record["width"] for record in issued) / len(issued) if issued else None,
            "interval_support": len(issued) / labeled if labeled else None,
        }
    result["paired_coverage_difference"] = (
        sum(int(row[window]["peer_ridge"]["covered"]) - int(row[window]["stale"]["covered"])
            for row in paired) / len(paired) if paired else None
    )
    return result


def assess(rows, window):
    if len({(row[ID], row[DAY]) for row in rows}) != len(rows):
        raise ValueError("Duplicate interval evaluation bond-day")
    by_gap = {bucket: [] for bucket in ("1-1", "2-7", "8-30", "31-90", "91+", "unavailable")}
    by_evidence = {"available": [], "absent": []}
    long_gaps = []
    for row in rows:
        days = row["gap_days"]
        by_gap[gap_bucket(days)].append(row)
        by_evidence["available" if row["peer_signal"] is not None else "absent"].append(row)
        if days is not None and days >= 8:
            long_gaps.append(row)
    return {
        "overall": summary(rows, window),
        "gap_8_plus": summary(long_gaps, window),
        "by_gap": {bucket: summary(group, window) for bucket, group in by_gap.items()},
        "by_peer_evidence": {key: summary(group, window) for key, group in by_evidence.items()},
    }
