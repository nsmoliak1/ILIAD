"""Download and check the TDC ADMET benchmark data into DATA_DIR (config.py); run once before main.py.

Run with:
    python setup_data.py
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import config  # noqa: E402
from iliad import data  # noqa: E402


def main() -> int:
    """Fetch the data if it is missing; returns the exit code."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    try:
        data.download(Path(config.DATA_DIR))
    except Exception as exc:
        logging.error("Setup failed: %s", exc)
        return 1
    logging.info("Setup complete. Run with: python main.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
