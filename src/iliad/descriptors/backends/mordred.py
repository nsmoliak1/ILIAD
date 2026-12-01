"""Mordred 2D descriptors: the subset the descriptor reference defines."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from rdkit import Chem

from iliad.descriptors.backends.formal_charge import LARGEST_FRAGMENT_KEYS, parent_fragment

# mordred 1.2.0 still uses NumPy aliases removed in NumPy 1.24; without them those descriptors error to NaN.
for _alias, _builtin in (("float", float), ("int", int), ("bool", bool)):
    if not hasattr(np, _alias):
        setattr(np, _alias, _builtin)

import networkx as nx  # noqa: E402

# networkx >= 2.4 removed biconnected_component_subgraphs, which every DetourMatrix descriptor calls.
if not hasattr(nx, "biconnected_component_subgraphs"):
    def _biconnected_component_subgraphs(graph: Any, copy: bool = True) -> Any:
        for component in nx.biconnected_components(graph):
            yield graph.subgraph(component).copy() if copy else graph.subgraph(component)

    nx.biconnected_component_subgraphs = _biconnected_component_subgraphs

from mordred import Calculator  # noqa: E402
from mordred import descriptors as _catalogue  # noqa: E402

_RING_COUNTS: tuple[str, ...] = tuple(
    f"n{size}{kind}Ring"
    for size in ("", *range(3, 13))
    for kind in ("", "a", "A", "H", "aH", "AH", "F", "Fa", "FA", "FH", "FaH", "FAH")
    if not (size in (3,) and kind.startswith("F"))
) + ("nG12FRing",)

NAMES: tuple[str, ...] = (
    "ABC", "ABCGG", "AMW", "BalabanJ", "BertzCT", "C1SP1", "C1SP2", "C1SP3", "C2SP1", "C2SP2", "C2SP3",
    "C3SP2", "C3SP3", "C4SP3", "DetourIndex", "Diameter", "ECIndex", "Lipinski", "MW", "Radius", "TopoPSA",
    "VMcGowan", "WPath", "WPol", "Zagreb1", "Zagreb2", "fragCpx", "nAcid", "nAromAtom", "nAromBond", "nAtom",
    "nBase", "nBr", "nC", "nCl", "nF", "nH", "nI", "nN", "nO", "nP", "nS", "nX",
    *_RING_COUNTS,
)

_BY_NAME: dict[str, Any] = {
    str(d): d for d in Calculator(_catalogue, ignore_3D=True).descriptors if str(d) in set(NAMES)
}


def _reads_fragment(descriptor: Any) -> bool:
    """True for descriptors computed on the largest fragment: graph-connected ones, and the listed keys."""
    return bool(getattr(descriptor, "require_connected", False)) or str(descriptor) in LARGEST_FRAGMENT_KEYS


def compute(mols: list[Chem.Mol | None], names: list[str]) -> pd.DataFrame:
    """Mordred values for `names`, one row per molecule; errors and unparseable molecules become NaN.

    Serial by design: mordred writes per-molecule state onto shared descriptor instances, so threads
    would leak values between molecules.
    """
    names = list(dict.fromkeys(names))
    selected = [_BY_NAME[name] for name in names]
    on_fragment = [d for d in selected if _reads_fragment(d)]
    whole = [d for d in selected if not _reads_fragment(d)]
    whole_calc = Calculator(whole, ignore_3D=True) if whole else None
    fragment_calc = Calculator(on_fragment, ignore_3D=True) if on_fragment else None

    rows: list[dict[str, Any]] = []
    for mol in mols:
        row: dict[str, Any] = {}
        if whole_calc is not None:
            row.update(_row(whole_calc, mol))
        if fragment_calc is not None:
            row.update(_row(fragment_calc, parent_fragment(mol)))
        rows.append(row)
    frame = pd.DataFrame(rows, columns=names, index=range(len(mols)))
    return frame.apply(pd.to_numeric, errors="coerce")


def _row(calc: Any, mol: Chem.Mol | None) -> dict[str, Any]:
    names = [str(d) for d in calc.descriptors]
    if mol is None:
        return dict.fromkeys(names, np.nan)
    values = calc.pandas([mol], nproc=1, quiet=True)
    values.columns = [str(c) for c in values.columns]
    return {name: values.iloc[0].get(name, np.nan) for name in names}
