"""Evaluation of parsed expressions over a frame of base descriptor values."""

from __future__ import annotations

import operator
from collections.abc import Iterable, Mapping

import numpy as np
import pandas as pd

from iliad.descriptors.parser import Node

AUX_BY_TRANSFORM: dict[str, str] = {
    "mass_weighted": "MolWt",
    "per_heavy_atom": "HeavyAtomCount",
    "per_ring": "RingCount",
    "per_volume": "VMcGowan",
}


def _safe_div(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    return numerator / denominator.replace(0, np.nan)


_BINARY = {"*": operator.mul, "/": _safe_div, "+": operator.add, "-": operator.sub}
_COMPARE = {">": operator.gt, "<": operator.lt, ">=": operator.ge, "<=": operator.le, "==": operator.eq,
            "!=": operator.ne}


def base_names(nodes: Iterable[Node]) -> list[str]:
    """Registered names the expressions read, in first-use order, followed by any transform auxiliaries."""
    required: dict[str, None] = {}
    aux: dict[str, None] = {}

    def walk(node: Node | None) -> None:
        if node is None:
            return
        if node.backend is not None:
            required.setdefault(node.name, None)
            return
        if node.transform in AUX_BY_TRANSFORM:
            aux.setdefault(AUX_BY_TRANSFORM[node.transform], None)
        walk(node.left)
        walk(node.right)
        for arg in node.args or ():
            walk(arg)

    for node in nodes:
        walk(node)
    for name in aux:
        required.setdefault(name, None)
    return list(required)


def evaluate(base: pd.DataFrame, nodes: list[Node]) -> pd.DataFrame:
    """One column per node, named by Node.column, computed from the base descriptor frame."""
    memo: dict[str, pd.Series] = {}
    aux: Mapping[str, pd.Series] = {name: base[name] for name in AUX_BY_TRANSFORM.values() if name in base.columns}

    def value(node: Node) -> pd.Series:
        if node.name in memo:
            return memo[node.name]
        if node.backend is not None:
            result = base[node.name]
        elif node.value is not None:
            result = pd.Series(node.value, index=base.index, dtype=float)
        elif node.function is not None:
            result = _function(node.function, [value(a) for a in node.args])
        elif node.comparison is not None:
            result = _comparison(node.comparison, value(node.left), value(node.right))
        elif node.transform is not None:
            result = _transform(node.transform, value(node.left), aux)
        elif node.op is not None:
            result = _BINARY[node.op](value(node.left), value(node.right))
        else:
            raise ValueError(f"Unsupported expression node: {node}")
        memo[node.name] = result
        return result

    return pd.DataFrame({node.column: value(node) for node in nodes})


def _transform(name: str, values: pd.Series, aux: Mapping[str, pd.Series]) -> pd.Series:
    if name == "ln1p":
        return np.log1p(values.where(values >= 0))
    if name == "abs":
        return values.abs()
    if name == "indicator":
        flags = values.where(values.isna(), (values != 0).astype(float))
        return flags.astype(float) if flags.dtype == object else flags
    if name in AUX_BY_TRANSFORM:
        return _safe_div(values, aux[AUX_BY_TRANSFORM[name]])
    if name == "tanh":
        return pd.Series(np.tanh(values.to_numpy(dtype=float)), index=values.index, dtype=float)
    if name == "sqrt":
        masked = values.where(values >= 0)
        return pd.Series(np.sqrt(masked.to_numpy(dtype=float)), index=values.index, dtype=float)
    raise ValueError(f"Unsupported transform: {name}")


def _function(name: str, args: list[pd.Series]) -> pd.Series:
    if name in ("max", "min"):
        a, b = args
        combine = np.maximum if name == "max" else np.minimum
        return pd.Series(combine(a.to_numpy(dtype=float), b.to_numpy(dtype=float)), index=a.index, dtype=float)
    cond, a, b = args
    missing = cond.isna()
    chosen = np.where(cond.fillna(False).astype(bool).to_numpy(), a.to_numpy(dtype=float), b.to_numpy(dtype=float))
    return pd.Series(chosen, index=a.index, dtype=float).where(~missing)


def _comparison(op: str, left: pd.Series, right: pd.Series) -> pd.Series:
    """Comparison with NaN wherever either side is NaN (pandas would say False)."""
    result = _COMPARE[op](left, right).astype(object)
    result[left.isna() | right.isna()] = float("nan")
    return result
