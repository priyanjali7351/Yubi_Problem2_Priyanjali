"""Read projected Parquet batches and profile retained observations."""

from collections import Counter
from datetime import datetime, time
import hashlib

from .prepare import selected_id
from .schema import COLUMNS, DAY, ID, INDUSTRIES, finite

PUBLISHED_COLUMNS = (
    "cusip_id permno trd_exctn_dt pr prfull acclast accpmt accall ytm mod_dur "
    "mac_dur convexity bond_maturity credit_spread prc_ew prc_vw_par prc_first "
    "prc_last prc_hi prc_lo trade_count qvolume dvolume prc_bid bid_last prc_ask "
    "db_type ff12num ff17num ff30num bond_age bond_amt_outstanding"
).split()


def read_panel(path, *, end_before=None):
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq

    panel = pq.ParquetFile(path)
    schema = panel.schema_arrow
    if schema.names != PUBLISHED_COLUMNS or panel.metadata.num_rows != 31_344_732:
        raise ValueError("Parquet columns or row count disagree with pinned provenance")
    for field in COLUMNS:
        kind = schema.field(field).type
        if field == ID:
            valid = pa.types.is_string(kind) or pa.types.is_large_string(kind)
        elif field == DAY:
            valid = pa.types.is_date(kind) or (pa.types.is_timestamp(kind) and kind.tz is None)
        elif field in ("trade_count", "bond_amt_outstanding", "db_type", *INDUSTRIES):
            valid = pa.types.is_integer(kind)
        else:
            valid = pa.types.is_float32(kind)
        if not valid:
            raise ValueError(f"Unexpected {field} type: {kind}")

    rows = []
    coverage = Counter()
    for batch in panel.iter_batches(columns=list(COLUMNS)):
        if end_before is not None:
            dates = batch.column(DAY)
            boundary = datetime.combine(end_before, time.min) if pa.types.is_timestamp(dates.type) else end_before
            cutoff = pa.scalar(boundary, type=dates.type)
            batch = batch.filter(pc.fill_null(pc.less(dates, cutoff), True))
        ids = batch.column(ID)
        dates = batch.column(DAY)
        years = pc.value_counts(pc.year(dates)).to_pylist()
        coverage.update({str(item["values"]): item["counts"] for item in years})
        keep = [bond for bond in pc.unique(ids).to_pylist() if selected_id(bond)]
        if not keep:
            continue
        for row in batch.filter(pc.is_in(ids, value_set=pa.array(keep, type=ids.type))).to_pylist():
            day = row[DAY]
            if isinstance(day, datetime):
                row[DAY] = day.date() if day.time() == time.min else None
            rows.append(row)
    return rows, {
        "source_rows": panel.metadata.num_rows,
        "source_count_by_year": dict(sorted(coverage.items())),
        "source_schema": str(schema.remove_metadata()),
        "source_schema_sha256": hashlib.sha256(schema.serialize().to_pybytes()).hexdigest(),
    }


def profile(accepted, rejected, flagged, linked):
    split_counts = Counter(row["period"] for row in linked)
    gaps = Counter(str(row["gap_days"]) for row in linked if row["gap_days"] is not None)
    return {
        "input_rows": len(accepted) + len(rejected),
        "accepted": len(accepted),
        "rejected_by_reason": dict(Counter(row["reason"] for row in rejected)),
        "flagged_by_reason": dict(Counter(row["reason"] for row in flagged)),
        "distinct_bonds": len({row[ID] for row in accepted}),
        "date_min": min(row[DAY] for row in accepted),
        "date_max": max(row[DAY] for row in accepted),
        "missing_or_nonfinite": {
            field: sum(not finite(row.get(field)) for row in accepted)
            for field in COLUMNS if field not in (ID, DAY)
        },
        "ff12_counts": dict(Counter(str(row["ff12num"]) for row in accepted)),
        "source_db_counts": dict(Counter(str(row["db_type"]) for row in accepted)),
        "same_day_trade_count_distribution": dict(Counter(str(row["trade_count"]) for row in accepted)),
        "retained_gap_days": gaps,
        "split_counts": dict(split_counts),
        "context_rows": len(accepted) - len(linked),
    }
