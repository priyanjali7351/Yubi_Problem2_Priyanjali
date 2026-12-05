"""Strictly lagged industry returns on the selected panel's date calendar."""

from bisect import bisect_left, bisect_right
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from math import fsum, log
from statistics import median

from ..data.schema import DAY, ID, PRICE
from .features import DEVELOPMENT_END, FEATURES, FeatureRow, development_panel, own_feature_rows

PEER_FEATURES = (*FEATURES, "peer_log_return_sum")


@dataclass(frozen=True, slots=True)
class PeerEvidence:
    prior_industry: int | None = None
    signal: float | None = None
    eligible_dates: int = 0
    covered_dates: int = 0
    contributions: int = 0
    latest_day: date | None = None

    @property
    def coverage(self):
        return self.covered_dates / self.eligible_dates if self.eligible_dates else None


@dataclass(frozen=True, slots=True)
class PeerRow(FeatureRow):
    evidence: PeerEvidence


def valid_industry(row):
    value = row.get("ff12num")
    return value if type(value) is int and 1 <= value <= 12 else None


class PeerIndex:
    def __init__(self, accepted):
        by_day = defaultdict(list)
        self.industries = {}
        for row in accepted:
            day, bond = row[DAY], row[ID]
            by_day[day].append(row)
            self.industries[bond, day] = valid_industry(row)
        self.days = sorted(by_day)
        self.returns = {}
        previous = {}
        for day in self.days:
            today = {}
            groups = defaultdict(dict)
            for row in by_day[day]:
                bond = row[ID]
                today[bond] = log(row[PRICE])
                industry = self.industries[bond, day]
                if industry is not None and bond in previous:
                    groups[industry][bond] = today[bond] - previous[bond]
            for industry, returns in groups.items():
                self.returns[industry, day] = (returns, median(returns.values()))
            previous = today

    def evidence(self, row):
        if row.previous_day is None:
            return PeerEvidence()
        industry = self.industries[row.bond, row.previous_day]
        first = bisect_right(self.days, row.previous_day)
        last = bisect_left(self.days, row.day)
        daily_medians = []
        contributions = 0
        latest_day = None
        if industry is not None:
            for day in self.days[first:last]:
                entry = self.returns.get((industry, day))
                if entry is None:
                    continue
                returns, daily_median = entry
                count = len(returns)
                if row.bond in returns:
                    # Keep the exact target identifier out of every daily median.
                    count -= 1
                    if not count:
                        continue
                    daily_median = median(value for bond, value in returns.items() if bond != row.bond)
                daily_medians.append(daily_median)
                contributions += count
                latest_day = day
        return PeerEvidence(
            prior_industry=industry, signal=fsum(daily_medians) if daily_medians else None,
            eligible_dates=last - first, covered_dates=len(daily_medians),
            contributions=contributions, latest_day=latest_day,
        )


def peer_rows(panel, *, end_before=DEVELOPMENT_END):
    accepted = development_panel(panel, end_before=end_before)
    index = PeerIndex(accepted)
    output = []
    for row in own_feature_rows(accepted):
        evidence = index.evidence(row)
        features = None if row.features is None else (
            *row.features, evidence.signal if evidence.signal is not None else 0.0,
        )
        output.append(PeerRow(
            row.bond, row.day, row.period, row.target, row.previous_day,
            row.second_previous_day, row.baseline, row.gap_days, features, evidence,
        ))
    return output
