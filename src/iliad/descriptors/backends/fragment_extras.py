"""Fragment counts missing from RDKit's fragment set."""

from __future__ import annotations

from rdkit import Chem

# RDKit's carbonyl fragments match only an aliphatic sp2 carbon, so every ring carbonyl in an
# aromatic system (pyridone, quinolone, uracil, xanthine) scores 0 there.
_AROMATIC_CARBONYL = Chem.MolFromSmarts("[OX1]=[c]")


def Aromatic_carbonyl(mol: Chem.Mol) -> float:
    """Carbonyl oxygens double-bonded to an aromatic ring carbon."""
    return float(len(mol.GetSubstructMatches(_AROMATIC_CARBONYL)))


FUNCTIONS = {"Aromatic_carbonyl": Aromatic_carbonyl}
