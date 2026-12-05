"""Source-checkout entry point; no installation or external dependencies needed."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from yubi_challenge.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
