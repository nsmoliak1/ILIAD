"""Local benchmark-data checks (no network)."""

import pytest

from iliad import data
from iliad.endpoints import ENDPOINTS


def test_missing_lists_every_dataset_for_an_empty_folder(tmp_path):
    assert data.missing(tmp_path) == list(ENDPOINTS)


def test_missing_is_empty_once_both_splits_exist(tmp_path):
    for name in ENDPOINTS:
        folder = tmp_path / data.GROUP_DIR / name
        folder.mkdir(parents=True)
        (folder / "train_val.csv").write_text("x\n")
        (folder / "test.csv").write_text("x\n")
    assert data.missing(tmp_path) == []


def test_load_group_points_to_setup_when_data_is_absent(tmp_path):
    with pytest.raises(FileNotFoundError, match="setup_data.py"):
        data.load_group(tmp_path)
