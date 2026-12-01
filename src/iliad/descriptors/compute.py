"""Descriptor matrix for a card's expressions over a set of molecules."""

from __future__ import annotations

import logging
import time
from collections.abc import Sequence

import numpy as np
import pandas as pd
from rdkit import Chem, RDLogger

from iliad.descriptors import evaluate, registry
from iliad.descriptors.backends import erg, mordred, rdkit
from iliad.descriptors.backends.formal_charge import LARGEST_FRAGMENT_KEYS, parent_fragment
from iliad.descriptors.cache import DescriptorCache
from iliad.descriptors.parser import Node

logger = logging.getLogger(__name__)
RDLogger.DisableLog("rdApp.*")


def compute(
    smiles: Sequence[str],
    drug_ids: Sequence[str],
    nodes: list[Node],
    cache: DescriptorCache | None = None,
) -> pd.DataFrame:
    """Float frame with one column per distinct expression (Node.column), rows in input order."""
    first_seen: dict[str, Node] = {}
    for node in nodes:
        first_seen.setdefault(node.column, node)
    nodes = list(first_seen.values())
    columns = list(first_seen)
    smiles = [str(s) for s in smiles]
    drug_ids = [str(d) for d in drug_ids]

    if cache is not None:
        keys = [cache.key(d, s) for d, s in zip(drug_ids, smiles, strict=True)]
        frame, complete = cache.lookup(keys, columns)
        cache.rows_requested += len(keys)
        cache.rows_from_cache += sum(complete)
    else:
        keys = []
        frame = pd.DataFrame(np.nan, index=range(len(smiles)), columns=columns, dtype=float)
        complete = [False] * len(smiles)

    missing = [i for i, done in enumerate(complete) if not done]
    if missing:
        started = time.perf_counter()
        mols = [Chem.MolFromSmiles(smiles[i]) for i in missing]
        n_invalid = sum(mol is None for mol in mols)
        if n_invalid:
            logger.warning("RDKit could not read %d of %d SMILES; their descriptors are left as NaN (ErG counts "
                           "as 0)", n_invalid, len(mols))
        values = evaluate.evaluate(_base_frame(mols, evaluate.base_names(nodes)), nodes)
        dead = [column for column in columns if values[column].isna().all()]
        if dead:
            logger.warning("None of the %d molecules got a value for %s; worth checking the RDKit and Mordred "
                           "versions", len(mols), ", ".join(dead))
        for local, row in enumerate(missing):
            for column in columns:
                value = values[column].iat[local]
                if pd.notna(value):
                    frame.iat[row, frame.columns.get_loc(column)] = float(value)
            if cache is not None:
                cache.store(keys[row], drug_ids[row], smiles[row], frame.iloc[row].to_dict())
        if cache is not None:
            cache.flush()
            cache.rows_computed += len(missing)
            cache.compute_seconds += time.perf_counter() - started
    return frame


def _base_frame(mols: list[Chem.Mol | None], names: list[str]) -> pd.DataFrame:
    """Base descriptor values, one column per registered name.

    ErG runs first on copies, then Mordred, then RDKit on the parsed molecules: RDKit descriptors can
    leave computed properties on a molecule, and this order is the one the published runs used.
    """
    by_backend: dict[str, list[str]] = {"rdkit": [], "mordred": [], "erg": []}
    for name in names:
        by_backend[registry.backend(name)].append(name)
    index = range(len(mols))

    erg_frame = pd.DataFrame(index=index)
    if by_backend["erg"]:
        with_halogens = erg.needs_halogen_block(by_backend["erg"])
        matrix = np.zeros((len(mols), erg.TOTAL_DIMS), dtype=np.float64)
        for i, mol in enumerate(mols):
            if mol is not None:
                matrix[i] = erg.vector(mol, with_halogens)
        erg_frame = pd.DataFrame(
            {name: matrix[:, list(erg.COLUMNS[name])].sum(axis=1) for name in by_backend["erg"]}, index=index,
        )

    mordred_frame = mordred.compute(mols, by_backend["mordred"]) if by_backend["mordred"] else pd.DataFrame(index=index)

    rdkit_names = by_backend["rdkit"]
    on_fragment = {name for name in rdkit_names if name in LARGEST_FRAGMENT_KEYS}
    rows: list[dict[str, float]] = []
    for mol in mols:
        parent = parent_fragment(mol) if on_fragment else mol
        rows.append({name: _rdkit_value(parent if name in on_fragment else mol, name) for name in rdkit_names})
    rdkit_frame = pd.DataFrame(rows, index=index, columns=rdkit_names)

    return pd.concat([mordred_frame, rdkit_frame, erg_frame], axis=1)


def _rdkit_value(mol: Chem.Mol | None, name: str) -> float:
    """One RDKit-backend value; NaN when the molecule is missing or the calculation fails."""
    if mol is None:
        return np.nan
    try:
        value = rdkit.FUNCTIONS[name](mol)
    except Exception as exc:
        logger.debug("%s failed: %s: %s", name, type(exc).__name__, exc)
        return np.nan
    if isinstance(value, (list, tuple, np.ndarray)):
        return np.nan
    return float(value)
