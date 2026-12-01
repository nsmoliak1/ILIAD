"""TDC ADMET benchmark data: download, check, load; the loop reads train_val only, `test_set` is for submission.py."""

from __future__ import annotations

import hashlib
import logging
import zipfile
from pathlib import Path

import pandas as pd
import requests
from tdc.benchmark_group import admet_group

from iliad.endpoints import ENDPOINTS, Endpoint

logger = logging.getLogger(__name__)

GROUP_DIR = "admet_group"
ARCHIVE_URL = "https://dataverse.harvard.edu/api/access/datafile/4426004"  # TDC's own source for admet_group.zip
ARCHIVE_SHA256 = "bd0005246cb6f1672333c28ad202112a8bf071ab65d847848715030308faf1f1"
USER_AGENT = "ILIAD/1.1"  #! Dataverse answers 403 to the default python-requests agent, which breaks TDC's download


def missing(data_dir: Path) -> list[str]:
    """Datasets whose train_val.csv or test.csv is absent from `data_dir`."""
    root = Path(data_dir) / GROUP_DIR
    return [name for name in ENDPOINTS
            if not ((root / name / "train_val.csv").is_file() and (root / name / "test.csv").is_file())]


def download(data_dir: Path) -> None:
    """Download TDC's admet_group.zip into `data_dir`, check its sha256 and unzip it; skipped if already present."""
    data_dir = Path(data_dir)
    if not missing(data_dir):
        logger.info("ADMET benchmark data already in %s", data_dir / GROUP_DIR)
        return
    data_dir.mkdir(parents=True, exist_ok=True)
    archive = data_dir / f"{GROUP_DIR}.zip"
    logger.info("Downloading the TDC ADMET benchmark group from %s", ARCHIVE_URL)
    response = requests.get(ARCHIVE_URL, headers={"User-Agent": USER_AGENT}, timeout=120)
    response.raise_for_status()
    digest = hashlib.sha256(response.content).hexdigest()
    if digest != ARCHIVE_SHA256:
        raise RuntimeError(
            f"The downloaded file does not match the ADMET benchmark ILIAD was checked against "
            f"(sha256 {digest}, expected {ARCHIVE_SHA256}). Nothing was unpacked."
        )
    archive.write_bytes(response.content)
    with zipfile.ZipFile(archive) as bundle:
        bundle.extractall(data_dir)
    archive.unlink()
    absent = missing(data_dir)
    if absent:
        raise RuntimeError(f"The archive unpacked, but these datasets are still missing: {', '.join(absent)}")
    logger.info("ADMET benchmark data ready in %s (%d datasets)", data_dir / GROUP_DIR, len(ENDPOINTS))


def load_group(data_dir: Path) -> admet_group:
    """TDC ADMET benchmark group from the local copy in `data_dir`; raises if setup_data.py has not been run."""
    absent = missing(data_dir)
    if absent:
        raise FileNotFoundError(
            f"The ADMET benchmark data is not in {Path(data_dir) / GROUP_DIR} ({len(absent)} of {len(ENDPOINTS)} "
            "datasets missing). Run python setup_data.py first."
        )
    return admet_group(path=str(data_dir))


def train_val(group: admet_group, endpoint: Endpoint) -> pd.DataFrame:
    """The endpoint's train_val set (columns Drug_ID, Drug, Y), index reset."""
    return group.get(endpoint.name)["train_val"].reset_index(drop=True)


def test_set(group: admet_group, endpoint: Endpoint) -> pd.DataFrame:
    """The endpoint's fixed TDC test set, in TDC order."""
    return group.get(endpoint.name)["test"].reset_index(drop=True)
