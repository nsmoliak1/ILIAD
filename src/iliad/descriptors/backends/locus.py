"""Locus and sign splits of atom-additive descriptors.

Locus split: Murcko framework (ring systems, linkers and exocyclic double-bond partners) against
substituents. Sign split: Crippen logP contributions that raise logP against those that lower it.
Computed over every fragment, so `TPSA_ring + TPSA_chain == TPSA` holds for salts too.
"""

from __future__ import annotations

import math

from rdkit import Chem
from rdkit.Chem import EState, rdMolDescriptors, rdPartialCharges

_RING, _CHAIN = 0, 1


def _framework_atoms(mol: Chem.Mol) -> frozenset[int]:
    """Bemis-Murcko framework atom indices: rings, linkers and exocyclic double-bond partners."""
    ring_info = mol.GetRingInfo()
    keep = set(range(mol.GetNumAtoms()))
    while True:
        peel = {
            i for i in keep
            if not ring_info.NumAtomRings(i)
            and sum(1 for nb in mol.GetAtomWithIdx(i).GetNeighbors() if nb.GetIdx() in keep) <= 1
        }
        if not peel:
            break
        keep -= peel
    # Test against the pre-pass snapshot: a mutating set lets cumulated X=Y=Z take a second hop that
    # depends on bond iteration order.
    frontier = frozenset(keep)
    for bond in mol.GetBonds():
        if bond.GetBondTypeAsDouble() != 2.0:
            continue
        begin, end = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        if begin in frontier and end not in frontier:
            keep.add(end)
        elif end in frontier and begin not in frontier:
            keep.add(begin)
    return frozenset(keep)


def _crippen_logp(mol: Chem.Mol) -> list[float]:
    """Per-heavy-atom Crippen logP with each hydrogen folded into its parent, so the sum equals MolLogP."""
    with_h = Chem.AddHs(mol)
    contribs = [c[0] for c in rdMolDescriptors._CalcCrippenContribs(with_h)]
    folded = [0.0] * mol.GetNumAtoms()
    for atom in with_h.GetAtoms():
        idx = atom.GetIdx()
        neighbours = atom.GetNeighbors()
        target = neighbours[0].GetIdx() if atom.GetAtomicNum() == 1 and neighbours else idx
        folded[target] += contribs[idx]
    return folded


def _gasteiger_abs(mol: Chem.Mol) -> list[float] | None:
    """Per-atom |Gasteiger charge|, or None when RDKit leaves an atom unparameterised."""
    copy = Chem.Mol(mol)
    rdPartialCharges.ComputeGasteigerCharges(copy)
    charges = [abs(a.GetDoubleProp("_GasteigerCharge")) for a in copy.GetAtoms()]
    return None if any(not math.isfinite(q) for q in charges) else charges


def _split(values: list[float], framework: frozenset[int]) -> tuple[float, float]:
    """(framework sum, substituent sum), summed in ascending atom index for a stable order."""
    ring = math.fsum(values[i] for i in sorted(framework))
    chain = math.fsum(values[i] for i in range(len(values)) if i not in framework)
    return ring, chain


def TPSA_ring(mol: Chem.Mol) -> float:
    """Polar surface area on the Murcko framework."""
    return _split(list(rdMolDescriptors._CalcTPSAContribs(mol)), _framework_atoms(mol))[_RING]


def TPSA_chain(mol: Chem.Mol) -> float:
    """Polar surface area on the substituents."""
    return _split(list(rdMolDescriptors._CalcTPSAContribs(mol)), _framework_atoms(mol))[_CHAIN]


def EState_ring(mol: Chem.Mol) -> float:
    """Summed E-state magnitude on the Murcko framework."""
    return _split([abs(v) for v in EState.EStateIndices(mol)], _framework_atoms(mol))[_RING]


def EState_chain(mol: Chem.Mol) -> float:
    """Summed E-state magnitude on the substituents."""
    return _split([abs(v) for v in EState.EStateIndices(mol)], _framework_atoms(mol))[_CHAIN]


def AbsCharge_ring(mol: Chem.Mol) -> float:
    """Summed Gasteiger charge magnitude on the Murcko framework; NaN where unparameterised."""
    charges = _gasteiger_abs(mol)
    return float("nan") if charges is None else _split(charges, _framework_atoms(mol))[_RING]


def AbsCharge_chain(mol: Chem.Mol) -> float:
    """Summed Gasteiger charge magnitude on the substituents; NaN where unparameterised."""
    charges = _gasteiger_abs(mol)
    return float("nan") if charges is None else _split(charges, _framework_atoms(mol))[_CHAIN]


def MolLogP_lipo(mol: Chem.Mol) -> float:
    """Sum of the Crippen atom contributions that raise logP."""
    return math.fsum(c for c in _crippen_logp(mol) if c > 0)


def MolLogP_polar(mol: Chem.Mol) -> float:
    """Sum of the Crippen atom contributions that lower logP; negative."""
    return math.fsum(c for c in _crippen_logp(mol) if c < 0)


FUNCTIONS = {
    "TPSA_ring": TPSA_ring,
    "TPSA_chain": TPSA_chain,
    "EState_ring": EState_ring,
    "EState_chain": EState_chain,
    "AbsCharge_ring": AbsCharge_ring,
    "AbsCharge_chain": AbsCharge_chain,
    "MolLogP_lipo": MolLogP_lipo,
    "MolLogP_polar": MolLogP_polar,
}
