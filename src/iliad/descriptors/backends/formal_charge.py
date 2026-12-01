"""Formal-charge aggregates as written, and the census of groups ionised at pH 7.4."""

from __future__ import annotations

import logging

from rdkit import Chem
from rdkit.Chem import Descriptors

logger = logging.getLogger(__name__)


def _smarts(pattern: str) -> Chem.Mol:
    """Compiled SMARTS; raises at import on a bad pattern rather than NaN-ing every molecule later."""
    mol = Chem.MolFromSmarts(pattern)
    if mol is None:
        raise ValueError(f"invalid SMARTS: {pattern}")
    return mol


_ANION, _ANION_PARTIAL, _CATION, _CATION_PARTIAL = 0, 1, 2, 3

_NITRO = "$([N+](=O)[O-]),$(N(=O)=O)"
_AMINE_SMARTS = "[NX3+0;!$(N~[!#6]);!$(N-[#6;!X4])]"

# (band, pattern, claim whole ring) in precedence order; each pattern's first atom is the group centre.
_GROUPS: tuple[tuple[int, Chem.Mol, bool], ...] = (
    (_ANION, _smarts("[#7;$([#7;H1](-[#6]=O)-[SX4](=O)=O),$([#7-](-[#6]=O)-[SX4](=O)=O)]"), False),
    (_ANION, _smarts("[#7;H1;$([#7]-[SX4](=O)(=O)C(F)(F)F)]"), False),
    (_ANION, _smarts("[CX3;$([CX3](=O)[OX2H1]),$([CX3](=O)[OX1-])]"), False),
    (_ANION, _smarts("[SX4;$([SX4](=O)(=O)[OX2H1]),$([SX4](=O)(=O)[OX1-])]"), False),
    (_ANION, _smarts("[PX4;$([PX4](=O)[OX2H1]),$([PX4](=O)[OX1-])]"), False),
    (_ANION, _smarts(
        "[#6;$([#6]1:[#7]:[#7]:[#7]:[#7;H1,-1]:1),$([#6]1:[#7]:[#7]:[#7;H1,-1]:[#7]:1),"
        "$([#6]1:[#7]:[#7;H1,-1]:[#7]:[#7]:1),$([#6]1:[#7;H1,-1]:[#7]:[#7]:[#7]:1)]"), True),
    (_ANION_PARTIAL, _smarts("[#7;H1;$([#7](-[SX4](=O)=O)-c:[n,o,s])]"), False),
    (_ANION_PARTIAL, _smarts(
        "[OX2H1;$(O-c1ccc(-[" + _NITRO + ",$(C#N)])cc1),$(O-c1c(-[" + _NITRO + ",$(C#N)])cccc1)]"), False),
    (_ANION_PARTIAL, _smarts("[#7;H1;$([#7]1-C(=O)-[#6]-[#7]-C1=O)]"), True),
    (_ANION_PARTIAL, _smarts("[#7;H1;$([#7]1-C(=O)-[#7]-C(=O)-[#6]-C1=O)]"), True),
    (_CATION, _smarts(
        "[CX3;$(C(=[#7])-[#7]);!$(C~[#7]-[SX4](=O)=O);!$(C~[#7]-C#N);!$(C~[#7]-[OX2]);!$(C~[#7]-[CX3]=O)]"), False),
    (_CATION_PARTIAL, _smarts(
        "[CX3;$(C(=[#7])-[#7]);!$(C~[#7]-[SX4](=O)=O);!$(C~[#7]-C#N);!$(C~[#7]-[OX2]);$(C~[#7]-[CX3]=O)]"), False),
    (_CATION, _smarts("[nX2;$(n1ccc(-[NX3;!$(N-C=O);!$(N-S(=O)=O)])cc1)]"), False),
    (_CATION_PARTIAL, _smarts("[nX2;$(n1c(-[NX3;!$(N-C=O);!$(N-S(=O)=O)])cccc1)]"), False),
    (_CATION_PARTIAL, _smarts(
        "[nX2;$([nX2]1:c:[nX3]:[c;R1]:[c;R1]:1);!$([nX2]1:c(-[" + _NITRO + "]):[nX3]:c:c:1);"
        "!$([nX2]1:c:[nX3]:c(-[" + _NITRO + "]):c:1);!$([nX2]1:c:[nX3]:c:c(-[" + _NITRO + "]):1)]"), False),
)

_AMINE = _smarts(_AMINE_SMARTS)
_AMINE_NEUTRALISED = _smarts("[NX3]-[CX4]-[$(C#N),$(C(F)(F)F)]")
_AMINE_ALPHA_ACYL = _smarts(
    "[NX3]-[CX4]-[$([CX3]=O),$([SX4](=O)=O);!$([CX3](=O)[OX2H1]);!$([CX3](=O)[OX1-])]")
# Counted per path, not per atom: morpholine's one ring O gives two paths, and the inductive effect adds per path.
_AMINE_BETA_PATH = _smarts("[NX3]-[CX4]-[#6]-[$([OX2]),$(F),$([#7;!$(" + _AMINE_SMARTS + ")])]")
_DIAMINE = _smarts("[NX3]-[CX4]-[CX4]-[NX3]")
_CATION_EXPLICIT = _smarts("[+,+2;!$(*~[-,-2])]")
_ANION_EXPLICIT = _smarts("[-,-2;!$(*~[+,+2])]")

# Descriptors read on the largest fragment: placeholder, ion-inflated or ion-dominated on a salt.
LARGEST_FRAGMENT_KEYS: frozenset[str] = frozenset({
    "Diameter", "Radius", "WPath", "ECIndex", "BalabanJ",
    "Kappa1", "Kappa2", "Kappa3", "Phi",
    "MaxPartialCharge", "MinPartialCharge", "MaxAbsPartialCharge", "MinAbsPartialCharge",
    "MaxEStateIndex", "MinEStateIndex", "MaxAbsEStateIndex", "MinAbsEStateIndex",
})


def _largest_fragment(mol: Chem.Mol) -> Chem.Mol:
    """Largest connected component: heavy atoms desc, MolWt desc, canonical SMILES asc."""
    fragments = Chem.GetMolFrags(mol, asMols=True)
    if len(fragments) == 1:
        return fragments[0]

    def sort_key(frag: Chem.Mol) -> tuple[int, float, str]:
        # MolWt's float sum depends on atom order (189.30699999999996 vs 189.307); rounding keeps ties stable.
        return (
            -frag.GetNumHeavyAtoms(),
            -round(float(Descriptors.MolWt(frag)), 4),
            Chem.MolToSmiles(frag, canonical=True),
        )

    return min(fragments, key=sort_key)


def parent_fragment(mol: Chem.Mol | None) -> Chem.Mol | None:
    """Largest fragment of mol; None and 0-atom mols unchanged; None when fragmenting fails."""
    if mol is None or mol.GetNumAtoms() == 0:
        return mol
    try:
        return _largest_fragment(mol)
    except Exception as exc:
        logger.warning("Largest fragment failed (%s: %s); fragment descriptors become NaN", type(exc).__name__, exc)
        return None


def _rooted_counts(mol: Chem.Mol, pattern: Chem.Mol) -> dict[int, int]:
    """Match count per first-atom index."""
    counts: dict[int, int] = {}
    for match in mol.GetSubstructMatches(pattern):
        counts[match[0]] = counts.get(match[0], 0) + 1
    return counts


def _claim(mol: Chem.Mol, centre: int, whole_ring: bool) -> set[int]:
    if whole_ring:
        rings = [set(r) for r in mol.GetRingInfo().AtomRings() if centre in r]
        return min(rings, key=len)
    return {centre} | {nb.GetIdx() for nb in mol.GetAtomWithIdx(centre).GetNeighbors()}


def _census(mol: Chem.Mol) -> tuple[int, int, int, int]:
    """Ionisable groups on the largest fragment: (anion, partial anion, cation, partial cation)."""
    frag = _largest_fragment(mol)
    counts = [0, 0, 0, 0]
    claimed: set[int] = set()
    for band, pattern, whole_ring in _GROUPS:
        for match in frag.GetSubstructMatches(pattern):
            if match[0] in claimed:
                continue
            counts[band] += 1
            claimed |= _claim(frag, match[0], whole_ring)

    neutralised = _rooted_counts(frag, _AMINE_NEUTRALISED)
    alpha_acyl = _rooted_counts(frag, _AMINE_ALPHA_ACYL)
    beta_paths = _rooted_counts(frag, _AMINE_BETA_PATH)
    strong: list[int] = []
    for (n,) in frag.GetSubstructMatches(_AMINE):
        if n in claimed or n in neutralised:
            continue
        if n in alpha_acyl or beta_paths.get(n, 0) >= 2:
            counts[_CATION_PARTIAL] += 1
        else:
            strong.append(n)

    # 1,2-diamines: N-C-C-N paths to an already-protonated N -> 0 full, 1 partial (ethylenediamine), >=2 none.
    diamine_paths: dict[frozenset[int], int] = {}
    for match in frag.GetSubstructMatches(_DIAMINE):
        key = frozenset((match[0], match[3]))
        diamine_paths[key] = diamine_paths.get(key, 0) + 1
    partners = {n: sum(1 for a in strong if a != n and frozenset((n, a)) in diamine_paths) for n in strong}
    rank = list(Chem.CanonicalRankAtoms(frag, breakTies=True))
    # Terminal amines protonate first; the canonical-rank tiebreak makes the result independent of SMILES atom order.
    accepted: list[int] = []
    for n in sorted(strong, key=lambda i: (partners[i], rank[i])):
        paths = sum(diamine_paths.get(frozenset((n, a)), 0) for a in accepted)
        if paths == 0:
            accepted.append(n)
            counts[_CATION] += 1
        elif paths == 1:
            counts[_CATION_PARTIAL] += 1

    for band, pattern in ((_CATION, _CATION_EXPLICIT), (_ANION, _ANION_EXPLICIT)):
        for (atom,) in frag.GetSubstructMatches(pattern):
            if atom not in claimed:
                counts[band] += 1
                claimed.add(atom)
    return counts[0], counts[1], counts[2], counts[3]


def FormalChargeTotal(mol: Chem.Mol) -> float:
    """Signed sum of per-atom formal charges over the whole molecule."""
    return float(sum(atom.GetFormalCharge() for atom in mol.GetAtoms()))


def FormalChargeAbs(mol: Chem.Mol) -> float:
    """Magnitude of the net formal charge."""
    return float(abs(sum(atom.GetFormalCharge() for atom in mol.GetAtoms())))


def IsMultiComponent(mol: Chem.Mol) -> float:
    """1.0 when the molecule has more than one disconnected fragment (salts, hydrates, mixtures)."""
    return 1.0 if len(Chem.GetMolFrags(mol)) > 1 else 0.0


def LargestFragmentCharge(mol: Chem.Mol) -> float:
    """Signed formal-charge total of the largest fragment."""
    return float(sum(atom.GetFormalCharge() for atom in _largest_fragment(mol).GetAtoms()))


def nAnion74(mol: Chem.Mol) -> float:
    """Acidic groups ionised at pH 7.4 (pKa <= 6.4), largest fragment."""
    return float(_census(mol)[_ANION])


def nAnionPartial74(mol: Chem.Mol) -> float:
    """Acidic groups 10-90% ionised at pH 7.4, largest fragment."""
    return float(_census(mol)[_ANION_PARTIAL])


def nCation74(mol: Chem.Mol) -> float:
    """Basic groups protonated at pH 7.4 (pKa >= 8.4), largest fragment."""
    return float(_census(mol)[_CATION])


def nCationPartial74(mol: Chem.Mol) -> float:
    """Basic groups 10-90% protonated at pH 7.4, largest fragment."""
    return float(_census(mol)[_CATION_PARTIAL])


FUNCTIONS = {
    "FormalChargeTotal": FormalChargeTotal,
    "FormalChargeAbs": FormalChargeAbs,
    "LargestFragmentCharge": LargestFragmentCharge,
    "IsMultiComponent": IsMultiComponent,
    "nAnion74": nAnion74,
    "nAnionPartial74": nAnionPartial74,
    "nCation74": nCation74,
    "nCationPartial74": nCationPartial74,
}
