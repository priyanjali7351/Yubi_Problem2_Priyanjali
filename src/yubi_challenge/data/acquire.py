"""Acquire and authenticate the publisher's immutable daily panel."""

from datetime import datetime, timezone
from hashlib import file_digest
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
import shutil

REVISION = "877076cbc2c0450eae8644bc8bea42bbd836039f"
ROOT = f"https://huggingface.co/datasets/OpenBondAssetPricing/CorporateBonds/resolve/{REVISION}"
DIRECTORY = f"{ROOT}/daily/daily_panel"
URL = f"{DIRECTORY}/stage1_daily_panel_2026.parquet"
SHA256 = "1972c1be8c717b1234412175ea90cbfb5e7c1d01375e0956585e5cc4568beb29"
SIZE = 1_889_077_120


def verify(path, size=SIZE, sha256=SHA256):
    if path.stat().st_size != size:
        raise ValueError(f"Size mismatch for {path}: expected {size} bytes")
    with path.open("rb") as source:
        if file_digest(source, "sha256").hexdigest() != sha256:
            raise ValueError(f"SHA-256 mismatch for {path}")


def acquire(path: Path, *, download=False, url=URL, size=SIZE, sha256=SHA256):
    if not path.exists():
        if not download:
            raise ValueError(f"No cached panel at {path}. Run with --download.")
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=path.parent, suffix=".part", delete=False) as file:
            temporary = Path(file.name)
        try:
            with urlopen(url, timeout=60) as source, temporary.open("wb") as target:
                shutil.copyfileobj(source, target, length=1024 * 1024)
            verify(temporary, size, sha256)
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    else:
        verify(path, size, sha256)
    return {
        "revision": REVISION, "url": url, "sha256": sha256, "bytes": size,
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "local_file_mtime_utc": datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(),
        "publisher_provenance": f"{DIRECTORY}/PROVENANCE.json",
        "publisher_license_declaration": "CC BY 4.0",
        "attribution": "Dickerson, Robotti and Rossetti (2026), The Corporate Bond Factor Replication Crisis",
    }
