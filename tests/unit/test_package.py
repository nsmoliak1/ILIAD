"""Import check for the package skeleton."""

import importlib


def test_package_imports() -> None:
    """The top-level package imports."""
    assert importlib.import_module("iliad") is not None
