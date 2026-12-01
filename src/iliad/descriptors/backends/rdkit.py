"""RDKit descriptors: physicochemical, surface-area, topological, fragment counts, plus the local extensions."""

from __future__ import annotations

from collections.abc import Callable

from rdkit import Chem
from rdkit.Chem import Descriptors, Lipinski

from iliad.descriptors.backends import formal_charge, fragment_extras, locus

_DESCRIPTORS_NAMES: tuple[str, ...] = (
    "AvgIpc", "FpDensityMorgan1", "FpDensityMorgan2", "FpDensityMorgan3", "HallKierAlpha", "HeavyAtomMolWt",
    "Kappa1", "Kappa2", "Kappa3", "LabuteASA", "MaxAbsEStateIndex", "MaxAbsPartialCharge", "MaxEStateIndex",
    "MaxPartialCharge", "MinAbsEStateIndex", "MinAbsPartialCharge", "MinEStateIndex", "MinPartialCharge",
    "MolLogP", "MolMR", "MolWt", "NumAmideBonds", "NumAtomStereoCenters", "NumBridgeheadAtoms",
    "NumHeterocycles", "NumRadicalElectrons", "NumSpiroAtoms", "NumUnspecifiedAtomStereoCenters",
    "NumValenceElectrons", "Phi", "SPS", "TPSA",
    *(f"EState_VSA{i}" for i in range(1, 12)),
    *(f"PEOE_VSA{i}" for i in range(1, 15)),
    *(f"SMR_VSA{i}" for i in range(1, 11)),
    *(f"SlogP_VSA{i}" for i in range(1, 13)),
    *(f"VSA_EState{i}" for i in range(1, 11)),
)

_LIPINSKI_NAMES: tuple[str, ...] = (
    "FractionCSP3", "HeavyAtomCount", "NHOHCount", "NOCount", "NumAliphaticCarbocycles",
    "NumAliphaticHeterocycles", "NumAliphaticRings", "NumAromaticCarbocycles", "NumAromaticHeterocycles",
    "NumAromaticRings", "NumHAcceptors", "NumHDonors", "NumHeteroatoms", "NumRotatableBonds",
    "NumSaturatedCarbocycles", "NumSaturatedHeterocycles", "NumSaturatedRings", "RingCount",
)

# RDKit fr_* detectors under readable names. Three are left out: fr_prisulfonamd never matches,
# fr_Ar_NH duplicates fr_Nhpyrrole, and fr_COO detects an acid despite its ester-like name.
FRAGMENT_DISPLAY_NAMES: dict[str, str] = {
    "fr_Al_COO": "Aliphatic_carboxylic_acid",
    "fr_Al_COO2": "Aliphatic_carboxylate_ester",
    "fr_Al_OH": "Aliphatic_alcohol",
    "fr_Al_OH_noTert": "Primary_or_secondary_aliphatic_alcohol",
    "fr_ArN": "Aromatic_amine",
    "fr_Ar_COO": "Aromatic_carboxylic_acid",
    "fr_Ar_N": "Nitrogen_on_aromatic_ring",
    "fr_Ar_OH": "Aromatic_hydroxyl_(phenol)",
    "fr_COO2": "Carboxylic_acid",
    "fr_C_O": "Carbonyl_group",
    "fr_C_O_noCOO": "Carbonyl_excluding_carboxyl",
    "fr_C_S": "Thioketone_or_thioester",
    "fr_HOCCN": "Beta-amino_alcohol",
    "fr_Imine": "Imine",
    "fr_NH0": "Tertiary_amine",
    "fr_NH1": "Secondary_amine",
    "fr_NH2": "Primary_amine",
    "fr_N_O": "Hydroxamic_acid_or_N-oxide",
    "fr_Ndealkylation1": "N-dealkylation_substrate_(type_1)",
    "fr_Ndealkylation2": "N-dealkylation_substrate_(type_2)",
    "fr_Nhpyrrole": "Pyrrole-type_NH",
    "fr_SH": "Thiol",
    "fr_aldehyde": "Aldehyde",
    "fr_alkyl_carbamate": "Alkyl_carbamate",
    "fr_alkyl_halide": "Alkyl_halide",
    "fr_allylic_oxid": "Allylic_oxidation_site",
    "fr_amide": "Amide",
    "fr_amidine": "Amidine",
    "fr_aniline": "Aniline",
    "fr_aryl_methyl": "Aryl_methyl_group",
    "fr_azide": "Azide",
    "fr_azo": "Azo_group",
    "fr_barbitur": "Barbiturate_scaffold",
    "fr_benzene": "Benzene_ring",
    "fr_benzodiazepine": "Benzodiazepine_scaffold",
    "fr_bicyclic": "Bicyclic_ring_system",
    "fr_diazo": "Diazo_group",
    "fr_dihydropyridine": "Dihydropyridine",
    "fr_epoxide": "Epoxide",
    "fr_ester": "Ester",
    "fr_ether": "Ether",
    "fr_furan": "Furan_ring",
    "fr_guanido": "Guanidine",
    "fr_halogen": "Halogen_(any)",
    "fr_hdrzine": "Hydrazine",
    "fr_hdrzone": "Hydrazone",
    "fr_imidazole": "Imidazole_ring",
    "fr_imide": "Imide",
    "fr_isocyan": "Isocyanate",
    "fr_isothiocyan": "Isothiocyanate",
    "fr_ketone": "Ketone",
    "fr_ketone_Topliss": "Ketone_(Topliss_definition)",
    "fr_lactam": "Lactam",
    "fr_lactone": "Lactone",
    "fr_methoxy": "Methoxy_group",
    "fr_morpholine": "Morpholine_ring",
    "fr_nitrile": "Nitrile",
    "fr_nitro": "Nitro_group",
    "fr_nitro_arom": "Aromatic_nitro_group",
    "fr_nitro_arom_nonortho": "Aromatic_nitro_(non-ortho)",
    "fr_nitroso": "Nitroso_group",
    "fr_oxazole": "Oxazole_ring",
    "fr_oxime": "Oxime",
    "fr_para_hydroxylation": "Para-hydroxyphenyl",
    "fr_phenol": "Phenol",
    "fr_phenol_noOrthoHbond": "Phenol_(no_ortho_H-bond_donor)",
    "fr_phos_acid": "Phosphoric_acid",
    "fr_phos_ester": "Phosphate_ester",
    "fr_piperdine": "Piperidine_ring",
    "fr_piperzine": "Piperazine_ring",
    "fr_priamide": "Primary_amide",
    "fr_pyridine": "Pyridine_ring",
    "fr_quatN": "Quaternary_nitrogen",
    "fr_sulfide": "Sulfide",
    "fr_sulfonamd": "Sulfonamide",
    "fr_sulfone": "Sulfone",
    "fr_term_acetylene": "Terminal_alkyne",
    "fr_tetrazole": "Tetrazole_ring",
    "fr_thiazole": "Thiazole_ring",
    "fr_thiocyan": "Thiocyanate",
    "fr_thiophene": "Thiophene_ring",
    "fr_unbrch_alkane": "Unbranched_alkane",
    "fr_urea": "Urea",
}


def _fragment_key(display_name: str) -> str:
    """Registry name of a fragment: the display name without parentheses, which the parser reads as grouping."""
    return display_name.replace("(", "").replace(")", "")


def _build_functions() -> dict[str, Callable[[Chem.Mol], object]]:
    functions: dict[str, Callable[[Chem.Mol], object]] = {}
    functions.update({name: getattr(Descriptors, name) for name in _DESCRIPTORS_NAMES})
    functions.update({name: getattr(Lipinski, name) for name in _LIPINSKI_NAMES})
    functions.update({
        _fragment_key(display): getattr(Descriptors, fr_key)
        for fr_key, display in FRAGMENT_DISPLAY_NAMES.items()
        if hasattr(Descriptors, fr_key)
    })
    functions.update(formal_charge.FUNCTIONS)
    functions.update(locus.FUNCTIONS)
    functions.update(fragment_extras.FUNCTIONS)
    return functions


FUNCTIONS: dict[str, Callable[[Chem.Mol], object]] = _build_functions()

FRAGMENT_NAMES: list[str] = sorted(
    _fragment_key(display) for fr_key, display in FRAGMENT_DISPLAY_NAMES.items() if hasattr(Descriptors, fr_key)
)
