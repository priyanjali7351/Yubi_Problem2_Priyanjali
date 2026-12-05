"""Schema, units and row-level validation for the baseline."""

from collections import defaultdict
from datetime import date
from math import frexp, isfinite, ldexp

ID, DAY, PRICE = "cusip_id", "trd_exctn_dt", "pr"
PRICE_FIELDS = (PRICE, "prfull", "acclast")
INDUSTRIES = ("ff12num", "ff17num", "ff30num")
COLUMNS = (ID, DAY, *PRICE_FIELDS, "bond_maturity", "bond_age",
           "bond_amt_outstanding", "trade_count", "qvolume", "dvolume",
           *INDUSTRIES, "db_type")


def finite(value):
    return type(value) in (int, float) and isfinite(value)


def float32_half_ulp(value):
    if value == 0:
        return ldexp(1.0, -150)
    return ldexp(1.0, max(-150, frexp(value)[1] - 25))


def reconciles(clean, dirty, accrued):
    # Allow one rounding of each separately stored binary32 operand.
    tolerance = sum(float32_half_ulp(value) for value in (clean, dirty, accrued))
    return abs(dirty - clean - accrued) <= tolerance


def validate(rows):
    """Return unique good labels, quarantined rows, and reconciliation flags."""
    grouped = defaultdict(list)
    rejected, accepted, flagged = [], [], []
    for row in rows:
        bond, day = (row.get(field) for field in (ID, DAY))
        if not isinstance(bond, str) or not bond.strip() or bond != bond.strip():
            reason = "invalid_bond_id"
        elif type(day) is not date:
            reason = "invalid_target_day"
        else:
            grouped[bond, day].append(row)
            continue
        rejected.append({**row, "reason": reason})

    for copies in grouped.values():
        row = copies[0]
        # Independently decoded NaNs in the same field denote the same missing value.
        def comparable(record):
            return {key: None if type(value) is float and value != value else value
                    for key, value in record.items()}

        if len(copies) > 1 and any(comparable(copy) != comparable(row) for copy in copies[1:]):
            rejected.extend({**copy, "reason": "conflicting_duplicate"} for copy in copies)
            continue
        if not finite(row.get(PRICE)) or row[PRICE] <= 0:
            rejected.extend({**copy, "reason": "invalid_clean_price"} for copy in copies)
            continue
        rejected.extend({**copy, "reason": "identical_duplicate"} for copy in copies[1:])
        accepted.append(row)
        dirty, accrued = row.get("prfull"), row.get("acclast")
        if not finite(dirty) or not finite(accrued):
            flagged.append({**row, "reason": "missing_or_nonfinite_dirty_or_accrued"})
        elif not reconciles(row[PRICE], dirty, accrued):
            flagged.append({**row, "reason": "dirty_price_mismatch"})
    return accepted, rejected, flagged
