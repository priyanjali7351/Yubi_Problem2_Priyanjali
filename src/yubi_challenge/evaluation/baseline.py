"""Carry forward the last earlier retained price and expose row errors."""

from ..data.schema import DAY, ID, PRICE, INDUSTRIES


def predictions(linked):
    for row in linked:
        if row["period"] == "final_test":
            continue
        pred = row["previous_price"]
        error = pred - row[PRICE] if pred is not None else None
        yield {
            ID: row[ID], DAY: row[DAY], "target": row[PRICE],
            "previous_day": row["previous_day"], "previous_price": pred,
            "gap_days": row["gap_days"], "period": row["period"],
            INDUSTRIES[0]: row.get(INDUSTRIES[0]),
            "prediction": pred, "error": error,
            "absolute_error": abs(error) if error is not None else None,
            "squared_error": error ** 2 if error is not None else None,
            "unavailable_reason": "no_earlier_retained_observation" if pred is None else None,
        }
