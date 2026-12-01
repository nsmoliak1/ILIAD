"""Extended reduced graph (ErG) pharmacophore-pair counts, banded by separation, plus F/Hal halogen pairs.

One key counts the atom pairs carrying two pharmacophore properties, summed over the separations in its
band. Six RDKit property classes (D, Ac, +, -, Hf, Ar) come from `GetErGFingerprint`, one 315-vector per
molecule laid out as `pair_index * max_path + (separation - 1)`. Pairs involving F or Hal are counted on
the same extended reduced graph and appended as columns 315-539. Every asymmetric pair also resolves in
reversed order, so 108 distinct keys have 192 names.
"""

from __future__ import annotations

from itertools import combinations_with_replacement

import numpy as np
from rdkit import Chem
from rdkit.Chem import rdmolops, rdReducedGraphs

ATOM_TYPES = 0
FUZZ_INCREMENT = 0.0
MIN_PATH = 1
MAX_PATH = 15
FINGERPRINT_DIMS = 315
HALOGEN_DIMS = 225
TOTAL_DIMS = FINGERPRINT_DIMS + HALOGEN_DIMS

PROPERTIES: tuple[str, ...] = ("D", "Ac", "+", "-", "Hf", "Ar")
HALOGEN_PROPERTIES: tuple[str, ...] = ("F", "Hal")
_CODE_BY_PROPERTY: dict[str, str] = {
    "D": "D", "Ac": "Ac", "+": "pos", "-": "neg", "Hf": "Hf", "Ar": "Ar", "F": "F", "Hal": "Hal",
}
BANDS: dict[str, tuple[int, int]] = {"near": (1, 4), "mid": (5, 7), "far": (8, 15)}

_PAIRS = list(combinations_with_replacement(PROPERTIES, 2))
_HALOGEN_PAIRS = [
    pair for pair in combinations_with_replacement(PROPERTIES + HALOGEN_PROPERTIES, 2)
    if pair[0] in HALOGEN_PROPERTIES or pair[1] in HALOGEN_PROPERTIES
]
_HALOGEN_PAIR_INDEX: dict[tuple[str, str], int] = {
    ordered: i for i, (a, b) in enumerate(_HALOGEN_PAIRS) for ordered in ((a, b), (b, a))
}
_HALOGEN_BY_ATOMIC_NUM: dict[int, str] = {9: "F", 17: "Hal", 35: "Hal", 53: "Hal"}
_SOURCE_PROP = "erg_src_idx"


def _build_columns() -> dict[str, tuple[int, ...]]:
    """Every resolvable key name -> its column indices into the TOTAL_DIMS vector."""
    columns: dict[str, tuple[int, ...]] = {}
    for offset, pairs in ((0, _PAIRS), (FINGERPRINT_DIMS, _HALOGEN_PAIRS)):
        for i, (prop_a, prop_b) in enumerate(pairs):
            code_a, code_b = _CODE_BY_PROPERTY[prop_a], _CODE_BY_PROPERTY[prop_b]
            for band, (lo, hi) in BANDS.items():
                cols = tuple(offset + i * MAX_PATH + (sep - 1) for sep in range(lo, hi + 1))
                columns[f"ErG_{code_a}_{code_b}_{band}"] = cols
                if code_a != code_b:
                    columns[f"ErG_{code_b}_{code_a}_{band}"] = cols
    return columns


COLUMNS: dict[str, tuple[int, ...]] = _build_columns()


def needs_halogen_block(names: list[str]) -> bool:
    """True when any requested key reads the appended halogen columns."""
    return any(max(COLUMNS[name]) >= FINGERPRINT_DIMS for name in names)


def vector(mol: Chem.Mol, with_halogens: bool) -> np.ndarray:
    """TOTAL_DIMS pair counts for one molecule; the halogen block stays zero unless requested."""
    out = np.zeros(TOTAL_DIMS, dtype=np.float64)
    # Cached properties left by other descriptors shift or crash GetErGFingerprint; ring info is kept.
    erg_mol = Chem.Mol(mol)
    erg_mol.ClearComputedProps(includeRings=False)
    out[:FINGERPRINT_DIMS] = np.asarray(rdReducedGraphs.GetErGFingerprint(
        erg_mol, atomTypes=ATOM_TYPES, fuzzIncrement=FUZZ_INCREMENT, minPath=MIN_PATH, maxPath=MAX_PATH,
    ), dtype=np.float64)
    if with_halogens:
        out[FINGERPRINT_DIMS:] = _halogen_pair_vector(erg_mol)
    return out


def _halogen_pair_vector(mol: Chem.Mol) -> np.ndarray:
    """F/Hal pair counts by separation; one site per halogenated atom."""
    vec = np.zeros(HALOGEN_DIMS, dtype=np.float64)
    tagged = Chem.Mol(mol)
    for atom in tagged.GetAtoms():
        atom.SetIntProp(_SOURCE_PROP, atom.GetIdx())
    reduced = rdReducedGraphs.GenerateMolExtendedReducedGraph(tagged)
    # force=True: the reduced graph inherits the source molecule's cached distance matrix otherwise.
    dist = rdmolops.GetDistanceMatrix(reduced, force=True)

    sites: dict[tuple[str, int], int] = {}
    typed: list[tuple[int, list[str]]] = []
    for node in reduced.GetAtoms():
        halogen = _HALOGEN_BY_ATOMIC_NUM.get(node.GetAtomicNum()) if node.HasProp(_SOURCE_PROP) else None
        if halogen is not None:
            source = tagged.GetAtomWithIdx(node.GetIntProp(_SOURCE_PROP))
            neighbours = source.GetNeighbors()
            attach = neighbours[0].GetIdx() if len(neighbours) == 1 else -1 - source.GetIdx()
            sites.setdefault((halogen, attach), node.GetIdx())
            continue
        types = node.GetPropsAsDict(includePrivate=True, includeComputed=True).get("_ErGAtomTypes", [])
        if len(types):
            typed.append((node.GetIdx(), [PROPERTIES[t] for t in types]))

    site_items = list(sites.items())
    for (halogen, _), i in site_items:
        for j, props in typed:
            sep = int(dist[i, j])
            if MIN_PATH <= sep <= MAX_PATH:
                for prop in props:
                    vec[_HALOGEN_PAIR_INDEX[(prop, halogen)] * MAX_PATH + sep - 1] += 1.0
    for a in range(len(site_items)):
        (halogen_a, attach_a), i = site_items[a]
        for b in range(a + 1, len(site_items)):
            (halogen_b, attach_b), j = site_items[b]
            if attach_a == attach_b:
                continue
            sep = int(dist[i, j])
            if MIN_PATH <= sep <= MAX_PATH:
                vec[_HALOGEN_PAIR_INDEX[(halogen_a, halogen_b)] * MAX_PATH + sep - 1] += 1.0
    return vec
