"""Descriptor names the reference defines, and the backend that computes each."""

from __future__ import annotations

from iliad.descriptors.backends import erg, mordred, rdkit


class UnknownDescriptorError(ValueError):
    """A descriptor name that is not in the registry."""


BACKEND_BY_NAME: dict[str, str] = {
    **{name: "rdkit" for name in rdkit.FUNCTIONS},
    **{name: "mordred" for name in mordred.NAMES},
    **{name: "erg" for name in erg.COLUMNS},
}


def backend(name: str) -> str:
    """Backend of a registered name; raises UnknownDescriptorError otherwise."""
    try:
        return BACKEND_BY_NAME[name]
    except KeyError:
        raise UnknownDescriptorError(name) from None


def names() -> list[str]:
    """Every registered descriptor name, sorted."""
    return sorted(BACKEND_BY_NAME)
