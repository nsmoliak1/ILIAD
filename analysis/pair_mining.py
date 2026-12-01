"""Standardise and mine matched pairs with mmpdb on Kramer et al. 2018's settings, except the rotatable-bond cap."""

from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem.MolStandardize import rdMolStandardize

RDLogger.DisableLog("rdApp.*")

#* the running interpreter's own mmpdb, so the pairs come from the same environment as the rest
MMPDB = [sys.executable, "-m", "mmpdblib"]

#! 30 is not Kramer's value: 3-cut enumeration did not finish on 44 surfactant and polymer structures of up to 68
#! rotatable bonds. Capped structures stay in the data but cannot pair.
MAX_ROTATABLE_BONDS = 30
FRAGMENT_ARGS = ["--num-cuts", "3", "--cut-smarts", "cut_AlkylChains", "--max-heavies", "none",
                 "--max-rotatable-bonds", str(MAX_ROTATABLE_BONDS), "--salt-remover", "<none>"]
INDEX_ARGS = ["--max-variable-heavies", "16", "--max-variable-ratio", "0.45", "--max-frac-trans", "0.45",
              "--min-radius", "0", "--max-radius", "0", "--out", "csv"]

_CHOOSER = rdMolStandardize.LargestFragmentChooser()
_UNCHARGER = rdMolStandardize.Uncharger()
_TAUTOMERS = rdMolStandardize.TautomerEnumerator()


def standardise(smiles: object) -> str | None:
    """Return the canonical SMILES of the largest, neutralised, canonical-tautomer fragment, or None on failure."""
    #! a blank cell reaches here as NaN, which rdkit rejects with a TypeError instead of returning None
    if not isinstance(smiles, str) or not smiles.strip():
        return None
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    try:
        return Chem.MolToSmiles(_TAUTOMERS.Canonicalize(_UNCHARGER.uncharge(_CHOOSER.choose(mol))))
    except Exception:
        return None


def aggregate(values: list[float], qualifiers: list[str], binary: bool) -> tuple[float, str]:
    """Return one (value, qualifier) for a structure's repeat measurements; 'mixed' or 'conflict' means discard."""
    plain = [v for v, q in zip(values, qualifiers, strict=True) if not q]
    if binary:
        return (float(plain[0]), "") if plain and len(set(plain)) == 1 else (np.nan, "conflict")
    if plain:
        return float(np.median(plain)), ""
    found = set(qualifiers)
    if found == {"<"}:
        return float(np.min(values)), "<"
    if found == {">"}:
        return float(np.max(values)), ">"
    return np.nan, "mixed"


#note The paper mines pairs on Polishchuk et al.'s 7,205 measured oral-toxicity molecules, of which this project's own
#note toxicity data holds 98.8%, so mining on TDC's LD50_Zhu alone does not reproduce exactly the paper's 41,898 pairs.
def read_input(path: Path, args: argparse.Namespace) -> pd.DataFrame:
    """Return the input CSV as columns smiles, y, split and qualifier."""
    raw = pd.read_csv(path)
    for column in (args.smiles_column, args.value_column):
        if column not in raw.columns:
            raise SystemExit(f"column '{column}' not found in {path}; columns are {list(raw.columns)}")
    frame = pd.DataFrame({
        "smiles": raw[args.smiles_column],
        "y": pd.to_numeric(raw[args.value_column], errors="coerce"),
        "split": raw[args.split_column].astype(str) if args.split_column in raw.columns else "train_val",
        "qualifier": raw[args.qualifier_column].fillna("").astype(str) if args.qualifier_column in raw.columns else "",
    })
    return frame


def standardise_table(frame: pd.DataFrame, binary: bool) -> tuple[pd.DataFrame, dict[str, int]]:
    """Return one row per kept structure (id, std, split, in_both, n_records, v, qual) and the row counts.

    Each input row has exactly one outcome, so the counts sum to `records`.
    """
    counts = {"records": len(frame)}
    frame = frame.assign(std=[standardise(s) for s in frame["smiles"]])
    counts["unparseable_structure"] = int(frame["std"].isna().sum())
    frame = frame.dropna(subset=["std"])
    counts["unparseable_value"] = int(frame["y"].isna().sum())
    frame = frame.dropna(subset=["y"])
    rows = []
    for smiles, group in frame.groupby("std", sort=True):
        splits = set(group["split"])
        split = "train_val" if "train_val" in splits else sorted(splits)[0]
        fitted = group[group["split"] == split]  #* the value comes from the fitted copy when both splits hold it
        value, qualifier = aggregate(list(fitted["y"]), list(fitted["qualifier"]), binary)
        rows.append({"std": smiles, "split": split, "in_both": len(splits) > 1, "n_records": len(group),
                     "v": value, "qual": qualifier})
    table = pd.DataFrame(rows, columns=["std", "split", "in_both", "n_records", "v", "qual"])
    dropped = table["v"].isna() & table["qual"].isin(["mixed", "conflict"])
    counts["discarded_by_qualifier"] = int(table.loc[dropped, "n_records"].sum())
    table = table[~dropped].reset_index(drop=True)
    table.insert(0, "id", [f"m{i:05d}" for i in range(len(table))])
    counts["structures"] = len(table)
    counts["merged_repeats"] = int(table["n_records"].sum()) - len(table)
    return table, counts


def run_mmpdb(smi: Path, fragdb: Path, pairs: Path, log: Path, jobs: int) -> None:
    """Run mmpdb fragment then index on a .smi file, writing the fragment database and the pair table."""
    steps = [
        ["fragment", str(smi), "-o", str(fragdb), *FRAGMENT_ARGS, "-j", str(jobs)],
        ["index", str(fragdb), "-o", str(pairs), *INDEX_ARGS],
    ]
    with log.open("w", encoding="utf-8") as err:
        for step in steps:
            try:
                subprocess.run([*MMPDB, *step], check=True, stdout=subprocess.DEVNULL, stderr=err)
            except subprocess.CalledProcessError as exc:
                raise SystemExit(f"mmpdb {step[0]} failed with exit code {exc.returncode}; see {log}") from exc


def main(argv: list[str] | None = None) -> None:
    """Standardise the input CSV, mine matched pairs and write the tables to the output directory."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="CSV of structures and measured values")
    parser.add_argument("--out-dir", required=True, type=Path, help="directory for the three outputs")
    parser.add_argument("--jobs", type=int, default=4, help="mmpdb fragment worker processes (default 4)")
    parser.add_argument("--smiles-column", default="SMILES")
    parser.add_argument("--value-column", default="Y")
    parser.add_argument("--split-column", default="split", help="'train_val' or 'test'; absent means all train_val")
    parser.add_argument("--qualifier-column", default="qualifier", help="optional '<' or '>' per record")
    parser.add_argument("--binary", action="store_true", help="values are class labels, not measurements")
    args = parser.parse_args(argv)
    if importlib.util.find_spec("mmpdblib") is None:
        raise SystemExit('mmpdb is not installed; install the optional extra with: pip install -e ".[analysis]"')

    table, counts = standardise_table(read_input(args.input, args), args.binary)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    std_csv, smi = args.out_dir / "standardised.csv", args.out_dir / "standardised.smi"
    fragdb, pairs = args.out_dir / "mmpdb.fragdb", args.out_dir / "pairs.tsv"
    table.to_csv(std_csv, index=False)
    table[["std", "id"]].to_csv(smi, sep=" ", header=False, index=False)

    run_mmpdb(smi, fragdb, pairs, args.out_dir / "mmpdb.stderr.log", args.jobs)
    with pairs.open(encoding="utf-8") as fh:
        n_pairs = sum(1 for _ in fh)
    print(f"input rows {counts['records']} = unparseable structure {counts['unparseable_structure']}"
          f" + unparseable value {counts['unparseable_value']}"
          f" + merged as a repeat of another structure {counts['merged_repeats']}"
          f" + discarded by the qualifier rule {counts['discarded_by_qualifier']}"
          f" + structures kept {counts['structures']}")
    print(f"structures {counts['structures']} -> pairs {n_pairs}")


if __name__ == "__main__":
    main()
