"""Beginning-of-day own-history features for the development experiment."""

from dataclasses import dataclass
from datetime import date
from math import log1p

from ..data.prepare import PERIODS, link
from ..data.schema import DAY, ID, PRICE, validate

FEATURES = ("last_clean_price", "log1p_gap_days", "last_price_change", "missing_second_prior")
DEVELOPMENT_END = next(start for name, start, _ in PERIODS if name == "calibration")


@dataclass(frozen=True, slots=True)
class FeatureRow:
    bond: str
    day: date
    period: str
    target: float
    previous_day: date | None
    second_previous_day: date | None
    baseline: float | None
    gap_days: int | None
    features: tuple[float, ...] | None


def development_panel(panel, *, end_before=DEVELOPMENT_END):
    eligible = (row for row in panel
                if type(row.get(DAY)) is not date or row[DAY] < end_before)
    accepted, rejected, _ = validate(eligible)
    unexpected = {row["reason"] for row in rejected} - {"identical_duplicate"}
    if unexpected:
        raise ValueError(f"Invalid development panel rows: {sorted(unexpected)}")
    return accepted


def feature_rows(panel):
    return own_feature_rows(development_panel(panel))


def own_feature_rows(accepted):
    output = []
    for row in link(accepted, include_second_prior=True):
        prior = row["previous_price"]
        second = row["second_previous_price"]
        gap = row["gap_days"]
        values = None if prior is None else (
            prior, log1p(gap), 0.0 if second is None else prior - second, int(second is None),
        )
        output.append(FeatureRow(
            row[ID], row[DAY], row["period"], row[PRICE], row["previous_day"],
            row["second_previous_day"], prior, gap, values,
        ))
    return output
