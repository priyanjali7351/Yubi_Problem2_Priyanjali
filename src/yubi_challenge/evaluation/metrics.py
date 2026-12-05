"""Development metrics with explicit support denominators."""

from collections import defaultdict
from math import fsum, sqrt


def summarize(rows):
    errors = [row["error"] for row in rows if row["error"] is not None]
    n = len(errors)
    return {
        "labeled": len(rows), "supported": n,
        "supported_fraction": n / len(rows) if rows else None,
        "mae": fsum(map(abs, errors)) / n if n else None,
        "rmse": sqrt(fsum(error ** 2 for error in errors) / n) if n else None,
        "bias": fsum(errors) / n if n else None,
    }


def gap_bucket(days):
    if days is None:
        return "unavailable"
    for low, high in ((1, 1), (2, 7), (8, 30), (31, 90)):
        if low <= days <= high:
            return f"{low}-{high}"
    return "91+"


def report(rows):
    from ..data.schema import DAY

    dimensions = {
        "period": lambda row: row["period"],
        "year": lambda row: str(row[DAY].year),
        "gap": lambda row: gap_bucket(row["gap_days"]),
        "ff12_industry": lambda row: str(row["ff12num"]) if row["ff12num"] is not None else "missing",
    }
    result = {"overall": summarize(rows)}
    for name, classify in dimensions.items():
        groups = defaultdict(list)
        for row in rows:
            groups[classify(row)].append(row)
        result[name] = {key: summarize(group) for key, group in sorted(groups.items())}
    return result
