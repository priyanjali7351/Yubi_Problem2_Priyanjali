"""Deterministic ID selection, chronological partitions and strict own history."""

from datetime import date
from functools import lru_cache
from hashlib import sha256

from .schema import DAY, ID, PRICE

# Sample the same fraction of IDs independently of appearance dates and prices.
ID_MODULUS = 64
PERIODS = (
    ("train", date(2019, 1, 1), date(2022, 1, 1)),
    ("validation", date(2022, 1, 1), date(2023, 1, 1)),
    ("calibration", date(2023, 1, 1), date(2024, 1, 1)),
    ("final_test", date(2024, 1, 1), date(2025, 12, 1)),
)


@lru_cache(maxsize=100_000)
def selected_id(bond):
    # Keep invalid keys for quarantine rather than letting sampling hide them.
    if not isinstance(bond, str) or not bond.strip() or bond != bond.strip():
        return True
    return int.from_bytes(sha256(bond.encode()).digest()[:8], "big") % ID_MODULUS == 0


def period_for(day):
    return next((name for name, start, end in PERIODS if start <= day < end), None)


def link(rows, *, include_second_prior=False):
    previous = {}
    second_previous = {}
    for row in sorted(rows, key=lambda item: (item[ID], item[DAY])):
        bond, day = row[ID], row[DAY]
        prior_day, prior_price = previous.get(bond, (None, None))
        if prior_day is not None and prior_day >= day:
            raise ValueError(f"Non-unique date for {bond}: {day}")
        previous[bond] = (day, row[PRICE])
        if (period := period_for(day)) is not None:
            second = {}
            if include_second_prior:
                second_day, second_price = second_previous.get(bond, (None, None))
                second = {"second_previous_day": second_day, "second_previous_price": second_price}
            yield {
                **row, **second, "period": period, "previous_day": prior_day,
                "previous_price": prior_price,
                "gap_days": (day - prior_day).days if prior_day is not None else None,
            }
        if include_second_prior:
            second_previous[bond] = (prior_day, prior_price)
