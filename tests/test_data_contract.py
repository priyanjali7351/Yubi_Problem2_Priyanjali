from datetime import date
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from io import BytesIO
from importlib.util import find_spec
from unittest import skipUnless

from yubi_challenge.data.acquire import acquire
from yubi_challenge.data.schema import validate, reconciles


class DataContractTests(TestCase):
    @skipUnless(find_spec("pyarrow"), "Phase 1 Parquet dependency not installed")
    def test_rejects_wrong_parquet_schema(self):
        import pyarrow as pa
        import pyarrow.parquet as pq
        from yubi_challenge.data.audit import read_panel

        with TemporaryDirectory() as root:
            path = Path(root) / "wrong.parquet"
            pq.write_table(pa.table({"pr": [100.0]}), path)
            with self.assertRaisesRegex(ValueError, "disagree with pinned provenance"):
                read_panel(path)

    def test_quarantine_and_flag_reconcile_to_inputs(self):
        good = {"cusip_id": "00001", "trd_exctn_dt": date(2020, 1, 3),
                "pr": 100.0, "prfull": 101.0, "acclast": 1.0, "ff12num": None}
        invalid = [{**good, "cusip_id": f"B{index}", "pr": price}
                   for index, price in enumerate([float("nan"), float("inf"), 0, -1])]
        conflict = {**good, "cusip_id": "X"}
        flagged = {**good, "cusip_id": "Y", "prfull": 101.1}
        rows = [good, dict(good), *invalid, {**good, "cusip_id": ""},
                {**good, "trd_exctn_dt": "not-a-date"},
                conflict, {**conflict, "pr": 99}, flagged]
        accepted, rejected, flags = validate(rows)
        self.assertEqual([row["cusip_id"] for row in accepted], ["00001", "Y"])
        self.assertEqual(len(accepted) + len(rejected), len(rows))
        self.assertCountEqual([row["reason"] for row in rejected],
                              ["identical_duplicate", "invalid_clean_price"] +
                              ["invalid_clean_price"] * 3 + ["invalid_bond_id", "invalid_target_day"] +
                              ["conflicting_duplicate"] * 2)
        self.assertEqual(flags[0]["reason"], "dirty_price_mismatch")

    def test_binary32_rounding(self):
        self.assertTrue(reconciles(100.0, 100.0999984741211, 0.10000000149011612))
        self.assertFalse(reconciles(100.0, 100.0001, 0.0))

    def test_acquisition_verifies_cache_and_cleans_failed_download(self):
        data = b"example"
        options = {"size": len(data), "sha256": sha256(data).hexdigest()}
        with TemporaryDirectory() as root:
            cache = Path(root) / "source.parquet"
            with self.assertRaisesRegex(ValueError, "No cached panel"):
                acquire(cache, **options)
            with patch("yubi_challenge.data.acquire.urlopen", side_effect=OSError("offline")):
                with self.assertRaisesRegex(OSError, "offline"):
                    acquire(cache, download=True, **options)
            self.assertEqual(list(cache.parent.iterdir()), [])
            with patch("yubi_challenge.data.acquire.urlopen", return_value=BytesIO(data)):
                first = acquire(cache, download=True, **options)
            second = acquire(cache, **options)
            self.assertEqual(first["sha256"], second["sha256"])
            cache.write_bytes(b"bad")
            with self.assertRaisesRegex(ValueError, "Size mismatch"):
                acquire(cache, **options)
            cache.write_bytes(b"EXAMPLE")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                acquire(cache, **options)
