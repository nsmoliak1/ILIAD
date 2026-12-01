# Descriptor Reference

Descriptor names accepted in the `"descriptors"`. A name that does not resolve is dropped, the rest of the hypothesis still trains, and it comes back in `model_card.unknown_descriptors` to read next iteration. Names are exact strings and the registry is case-sensitive. 

Graph-distance, shape and extreme-atom descriptors (`Diameter`, `Radius`, `WPath`, `DetourIndex`, `ECIndex`, `BalabanJ`, `Kappa1`-`Kappa3`, `Phi`, the partial-charge and E-state extremes) read the largest fragment of a multi-component SMILES; every other descriptor reads the whole SMILES.

---

## Composing

**Placeholders.** Throughout the forms below, `x` and `y` stand for any descriptor, `f` for any fragment, and `k`, `k1`, `k2` for a value you choose.

**NaN.** `x / 0` is `NaN` and `NaN` carries through every operator, `ifelse` included where its condition is `NaN`. A descriptor that is `NaN` for some molecules is still usable.


| Construct | Description |
|---|---|
| Arithmetic operators | `+ - * /` (with `* /` before `+ -`; use `()` to group) |
| Built-in functions | `abs(x)`, `indicator(x)`, `ln1p(x)`, `sqrt(x)` |
| Aggregates / bounds | `max(x, y)`, `min(x, y)` |
| Conditional | `ifelse(cond, x, y)` with `cond` a single comparison (`> < >= <= == !=`); may be nested to chain |
| indicator comparison | `indicator(x > k)` is equivalent to `ifelse(x > k, 1, 0)` |
| Literals | int / decimal / scientific |
| Spacing and naming | Use spaces around operators (`+ - * / > < >= <= == !=`), no spaces around commas or parentheses; a name that contains its own hyphen stays unspaced (e.g. `x-y` is one name, while `x - y` is subtraction) |

The grammar composes any descriptors to any depth - invent freely. 

### Relating two quantities

Where a descriptor's coefficient shrinks or flips sign beside another descriptor, or processes combine as a ratio, difference or product.

| Form | The column |
|---|---|
| `x / y` | ratio |
| `x / (1 + y)` | bounded ratio |
| `x / max(y, k)` | ratio with floor `k` on `y` |
| `x - y` | difference or range |
| `(x - y) / (x + y)` | normalised balance in [-1, 1] |
| `x * y` | coupled signal; `x * y * z` for three-way coupling |

### Reshaping a range

Where a descriptor's `mean_by_Y_bin` (or `Q1_by_Y_bin`/`Q3_by_Y_bin`, or a fragment's `count_by_Y_bin`) peaks or dips across Y-bins, or the descriptor has a long right tail.

Use transforms to compress right tails or change sensitivity across a range:

- `ln1p(x)`, `sqrt(x)`: compress long right tails so extreme values carry less weight.
- `sqrt(x * y)`: geometric mean of counts; zero if either is zero. Transforms produce NaN for negative input.
- `BertzCT`, `WPath` are strongly right-skewed. Many VSA bins are zero for most molecules and large for a few.
- Including `x * x` with `x` lets the fit create a turning point (combined coefficients locate slope change).

### Splitting a range at k

Where a descriptor's `mean_by_Y_bin` (or `Q1_by_Y_bin`/`Q3_by_Y_bin`, or a fragment's `count_by_Y_bin`) changes slope or steps between Y-bins, or a process has a threshold.

x alone gives one slope. These constructions add piecewise behavior:

| Form | Effect |
|---|---|
| `max(x - k, 0)` | zero below k, slope 1 above |
| `max(k - x, 0)` | mirror: zero above k, slope 1 below |
| `max(x - k1, 0)`, `max(k2 - x, 0)` as two descriptors | costs on both sides of window, separate coefficients |
| `x`, `max(x - k1, 0)`, `max(x - k2, 0)` as three descriptors | three segments: slopes below k1, between k1–k2, above k2 |
| `abs(x - k)` | V about k under one coefficient |
| `min(x, k)` | x below k, flat above |
| `min(max(x, k1), k2)` | clip x to [k1,k2]: flat outside, x's slope inside |
| `ifelse(x > k, 1, 0)` | side of k (no distance) |
| `ifelse(x == k, 1, 0)` | exact equality (selects nothing if values are continuous) |
| `ifelse(x > k1, 1, 0) + ifelse(y > k2, 1, 0) + …` | count how many thresholds passed |
| `ifelse(x > k1, 1, 0) * ifelse(y > k2, 1, 0)` | both thresholds passed |
| `ifelse(x > k1, ifelse(x < k2, y, 0), 0)` | y only inside band k1<x<k2 |
| `indicator(f) * max(x - k, 0)` | excess past k, only where fragment f present |
| `max(x - k1, 0) + max(y - k2, 0)` | sum of excesses, each in its units |

Including x with one of these gives separate slopes below and above the split. At k=0, `indicator(x > 0)` with x separates presence from amount.

### Presence

Where a fragment's presence, not its count, separates Y-bins, or an effect holds only where a fragment is present.

`indicator(x)` is a presence flag (for count keys: 1 when count ≠ 0). `indicator(A) * indicator(B)` = A AND B; `indicator(A) + indicator(B)` = how many are present; `indicator(A) * (1 - indicator(B))` = A without B. Sums over indicators count present features. `indicator(f) * x` reads `x` only where `f` is present. A raw descriptor is valid.

### Choosing k

Where `session_descriptors` is present, it carries the population around a candidate `k`.

**What `k` does not change**

- `x - k` only shifts the intercept; it does not create a new direction, so fitting both is redundant.
- `(x - k) * y = x*y - k*y`; if `y` is also included, all `k` span the same two columns, so the fit is unchanged.
- For a single variable `x`, `max(x - k, 0)`, `min(x, k)`, and `abs(x - k)` span the same 1D threshold family: `min(x, k) = x - max(x - k, 0)`, `abs(x - k) = 2·max(x - k, 0) - x + k`.
- `max(x - k, 0)` is just `x` when `k <= min(x)` and zero when `k >= max(x)`. For nonnegative counts, `max(x - 0, 0) = x`.
- For binary keys (`0/1`), `ifelse(x > 0, 1, 0) = x`.
- With few distinct values, any `k` between adjacent values gives the same split.
- `max(x - k, 0) / y` and `max((x / y) - k, 0)` are different features (split-then-divide vs split-ratio).
- In denominators, `max(y, k)` only floors `y` below `k`; it is not a range split and only changes values where `y < k`.

---

## Physicochemical

| Key | Interpretation |
|---|---|
| `AMW` | Average MW per atom (incl. H) |
| `VMcGowan` | McGowan characteristic volume |
| `MolLogP` | LogP (Wildman-Crippen) |
| `MolLogP_lipo` | Sum of the atom contributions raising logP - lipophilic bulk |
| `MolLogP_polar` | Sum of those lowering it - polar counterweight, negative |
| `MolMR` | Molar refractivity (Wildman-Crippen) |
| `TPSA` | Polar surface area (RDKit; N, O only) |
| `TPSA_ring` | That surface on the Murcko framework - ring systems plus the atoms linking them |
| `TPSA_chain` | That surface on the substituents - everything hanging off the framework |
| `TopoPSA` | Polar surface area (Mordred/Ertl; N, O, S, P) |
| `NumHAcceptors` | H-bond acceptors |
| `NumHDonors` | H-bond donors |
| `NHOHCount` | N-H + O-H hydrogen count (Lipinski donor count) |
| `NOCount` | N + O atom count (Lipinski acceptor count) |
| `EState_ring` | Summed E-state magnitude on the framework |
| `EState_chain` | Summed E-state magnitude on the substituents |
| `AbsCharge_ring` | Summed Gasteiger charge magnitude on the framework |
| `AbsCharge_chain` | Summed Gasteiger charge magnitude on the substituents |

A molecule with no ring puts everything in `_chain`.

`TPSA_ring + TPSA_chain = TPSA` and `MolLogP_lipo + MolLogP_polar = MolLogP`, so a card carrying a pair and its total repeats a column - take the pair or the total.

| Key | Rule |
|---|---|
| `MolWt` / `HeavyAtomMolWt` | Molecular weight with / without hydrogens |
| `FractionCSP3` | sp3 carbons / all carbons |
| `NumHeteroatoms` | Atoms other than C and H |
| `NumRotatableBonds` | Acyclic single bonds between two non-terminal heavy atoms. Amide and ester bonds, bonds next to triple bonds, and bonds to terminal groups (CH3, CF3, OH) do not count: butane 1, ethanol 0, N-methylacetamide 0, methyl acetate 0, biphenyl 1 |
| `nAcid` | Acidic groups by pattern: C/S/P acid OH, any anionic atom not paired with a cation, CF3-sulfonamide NH, tetrazole (counts 2). Phenols not counted |
| `nBase` | Amines with only sp3-carbon neighbours (primary to tertiary), cationic atoms not paired with an anion, and every N=C-N / N-C=N match (an amidine counts 2, a guanidine 3). Anilines and pyridines not counted |
| `NumRadicalElectrons` | Unpaired electrons (0 for ordinary molecules) |
| `NumValenceElectrons` | Valence electrons of every atom, hydrogens included, corrected for charge |
| `MaxPartialCharge` / `MinPartialCharge` | `max_atoms q_i` / `min_atoms q_i`, `q` = Gasteiger charge on heavy atoms |
| `MaxAbsPartialCharge` / `MinAbsPartialCharge` | `max(abs(MinPartialCharge), abs(MaxPartialCharge))` / `min(abs(MinPartialCharge), abs(MaxPartialCharge))` |
| `MaxEStateIndex` / `MinEStateIndex` | `max_atoms S_i` / `min_atoms S_i`, `S_i = I_i + sum_j (I_i - I_j) / (dist(i,j) + 1)^2`, `I_i = (4 * dv_i / N_i^2 + 1) / d_i` (`dv` = valence electrons - attached H, `N` = principal quantum number, `d` = heavy-atom degree, `dist` = shortest bond distance). C=O oxygen ~9.4, F ~10.3, OH oxygen ~7.6; carbons bonded to them -0.8 to 0.2 |
| `MaxAbsEStateIndex` / `MinAbsEStateIndex` | `max_atoms abs(S_i)` / `min_atoms abs(S_i)` |



---

## Charge and ionisation

Two readings of charge. The formal-charge keys read the charges written in the SMILES; the ionisation keys read the charge each ionisable group takes in water at pH 7.4. An amine drawn neutral has `FormalChargeTotal = 0` and `nCation74 = 1`.

### Formal charge

Aggregates of `atom.GetFormalCharge()` over the molecular graph.

| Key | Interpretation |
|---|---|
| `FormalChargeTotal` | Signed sum of per-atom formal charges over the molecule|
| `FormalChargeAbs` | `\|FormalChargeTotal\|`. |
| `LargestFragmentCharge` | Signed formal-charge total of the largest connected component. For `[Mol].[Na+]` returns the charge of Mol, discarding counter-ions. |
| `IsMultiComponent` | Binary: `1` when the Mol has >1 disconnected fragment (`.`-separated SMILES). Salt / co-crystal / hydrate / solvate flag. |

Composites over the four base descriptors. A nitroaromatic or true zwitterion (both `FormalChargeTotal = 0`) sets the net-neutral flag `ifelse(FormalChargeAbs < 1, 1, 0)` to `1` - net charge is the chemical truth.

| Expression | Interpretation |
|---|---|
| `ifelse(FormalChargeTotal < 0, 1, 0)` | Net-anion flag |
| `ifelse(FormalChargeTotal > 0, 1, 0)` | Net-cation flag |
| `ifelse(FormalChargeAbs < 1, 1, 0)` | Net-neutral flag - integer-safe |
| `FormalChargeAbs / HeavyAtomCount` | Net-charge density per heavy atom |

### Ionisation at pH 7.4

Ionisable groups by the charge they carry in water at pH 7.4, counted once per group on the largest fragment.

| Key | Groups |
|---|---|
| `nAnion74` | Acids ionised at pH 7.4: carboxylic, sulfonic, phosphoric and phosphonic acids, tetrazole, acyl sulfonamide |
| `nAnionPartial74` | Acids 10-90% ionised at pH 7.4: N-heteroaryl sulfonamide, nitro- or cyano-phenol, hydantoin, barbiturate |
| `nCation74` | Bases protonated at pH 7.4: aliphatic amines, amidines, guanidines, quaternary ammonium |
| `nCationPartial74` | Bases 10-90% protonated at pH 7.4: morpholine, amine beside a carbonyl, imidazole, 2-aminopyridine |

| Expression | Interpretation |
|---|---|
| `indicator(nAnion74) * indicator(nCation74)` | Zwitterion at pH 7.4 |
| `nCation74 - nAnion74` | Net charge at pH 7.4 |

---

## Fragment / structural

Fragment counts, chemical-class indicators, element counts, ring membership, hybridisation. Use keys exactly as shown - not `fr_*` names.

### Element and atom counts

Per-element counts, pattern `n<Symbol>`: `nH`, `nC`, `nN`, `nO`, `nS`, `nP`, `nF`, `nCl`, `nBr`, `nI`. Aromatic: `nAromAtom`, `nAromBond`. Aggregates: `nX` (total halogens), `fragCpx` (fragment complexity index), `HeavyAtomCount`, `nAtom` (total, incl. H).



### Ring systems

RDKit ring counts. Each ring of the smallest ring set counts once; fused and bridged systems count every ring (naphthalene 2, adamantane 4).

| | Any atoms | Carbocycle (all C) | Heterocycle (≥1 heteroatom) |
|---|---|---|---|
| Any ring | `RingCount` | - | `NumHeterocycles` |
| Aromatic | `NumAromaticRings` | `NumAromaticCarbocycles` | `NumAromaticHeterocycles` |
| Aliphatic (any non-aromatic ring) | `NumAliphaticRings` | `NumAliphaticCarbocycles` | `NumAliphaticHeterocycles` |
| Saturated (all single bonds) | `NumSaturatedRings` | `NumSaturatedCarbocycles` | `NumSaturatedHeterocycles` |

Tetralin: 1 aromatic carbocycle + 1 aliphatic carbocycle; indole: 1 aromatic carbocycle + 1 aromatic heterocycle. Divide by `RingCount` for a fraction.

Mordred ring counts by size: `n<size><flags>Ring`.

| Part | Rule |
|---|---|
| `<size>` | Atoms in the ring, 3-12 (fused systems 4-12). `G12` = 12 or more. Omitted = any size |
| `F` | Fused ring systems: fused or bridged rings (sharing ≥2 atoms) merge into one system; `<size>` = atoms in the whole system |
| `a` / `A` | Lowercase `a` = aromatic (every atom of the ring or system aromatic); uppercase `A` = aliphatic |
| `H` | Contains at least one heteroatom |

Flags appear in this order: `F`, then `a`/`A`, then `H` - e.g. `n6aHRing`, `n10FaRing`, `nG12FRing`.

| Molecule | Keys that count it |
|---|---|
| naphthalene | `n6aRing` = 2, `n10FaRing` = 1 |
| tetralin | `n6aRing` = 1, `n6ARing` = 1, `n10FARing` = 1 |
| indole | `n9FaHRing` = 1 |
| norbornane | `n7FRing` = 1 |
| anthracene | `nG12FRing` = 1 |
| biphenyl | `nFRing` = 0 |

### Hybridisation / carbon substitution

`C<n>SP<h>`: hybridisation `<h>` (1 = sp, 2 = sp2 including aromatic, 3 = sp3); `<n>` = number of carbon neighbours (heteroatom neighbours ignored). A carbon with no carbon neighbour (N-CH3, O-CH3, the urea carbon) is in no key.

| Key | Carbon | Examples |
|---|---|---|
| `C1SP1` | sp, 1 C neighbour | nitrile C, terminal alkyne CH |
| `C2SP1` | sp, 2 C neighbours | internal alkyne C |
| `C1SP2` | sp2, 1 C neighbour | aldehyde C, acid/ester/amide C=O on a carbon, terminal =CH2 |
| `C2SP2` | sp2, 2 C neighbours | aromatic CH, ketone C=O |
| `C3SP2` | sp2, 3 C neighbours | substituted or fused aromatic C |
| `C1SP3` | sp3, 1 C neighbour | CH3 on carbon; CH2 in -CH2-OH / -CH2-N |
| `C2SP3` | sp3, 2 C neighbours | chain or ring CH2 |
| `C3SP3` | sp3, 3 C neighbours | branch CH |
| `C4SP3` | sp3, 4 C neighbours | quaternary C |

Ratios over these, e.g. `(C2SP2 + C3SP2) / (C2SP3 + C3SP3 + C4SP3)`.

### Stereocentres, bridgehead, spiro, amide bonds

| Key | Rule |
|---|---|
| `NumAtomStereoCenters` | All atom stereocentres, labelled or not |
| `NumUnspecifiedAtomStereoCenters` | Those without a stereo label in the SMILES |
| `NumBridgeheadAtoms` | Atoms where bridged rings join (norbornane 2, adamantane 4); fused junctions (decalin) are 0 |
| `NumSpiroAtoms` | Atoms that are the only atom two rings share |
| `NumAmideBonds` | C(=O)-N bonds: amides and lactams 1, carbamates 1, ureas and imides 2; sulfonamides and thioamides 0 |

`(NumAtomStereoCenters - NumUnspecifiedAtomStereoCenters) / NumAtomStereoCenters` is the fraction of stereocentres that are defined.

### Chemical-class fragment descriptors

Fragments grouped by intrinsic chemistry - the character a substructure carries independent of any endpoint. Each is a count; `indicator(fragment)` makes a presence flag, and flags multiply (AND), sum (OR), or weight a continuous descriptor into named motifs.

**Electrophilic / reactive centres**: intrinsically electron-poor or strained.
`Epoxide`, `Isocyanate`, `Isothiocyanate`, `Thiocyanate`, `Azide`, `Diazo_group`, `Azo_group`, `Nitroso_group`, `Nitro_group`, `Aromatic_nitro_group`, `Aromatic_nitro_non-ortho`, `Aldehyde`, `Alkyl_halide`, `Hydrazine`, `Hydrazone`, `Hydroxamic_acid_or_N-oxide`

**Activated C-H / electron-rich sites**: intrinsically weakened C-H, or electron-enriched ring positions.
`Allylic_oxidation_site`, `Aryl_methyl_group`, `Para-hydroxyphenyl`, `Dihydropyridine`, `Terminal_alkyne`

**Ionisable bases**: nitrogen or permanent cation, protonatable near physiological pH.
`Quaternary_nitrogen`, `Amidine`, `Guanidine`, `Primary_amine`, `Secondary_amine`, `Tertiary_amine`, `Aniline`, `Aromatic_amine`, `N-dealkylation_substrate_type_1`, `N-dealkylation_substrate_type_2`

**Ionisable acids & bioisosteres**: acidic proton, or a recognised acid isostere, ionisable near physiological pH.
`Carboxylic_acid`, `Aliphatic_carboxylic_acid`, `Aromatic_carboxylic_acid`, `Tetrazole_ring`, `Phosphate_ester`, `Sulfonamide`, `Phosphoric_acid`

**Neutral H-bonding / polar**: neutral hydrogen-bond donors and/or acceptors, without dominant ionisation or reactivity.
`Aliphatic_alcohol`, `Primary_or_secondary_aliphatic_alcohol`, `Phenol`, `Aromatic_hydroxyl_phenol`, `Sulfide`, `Thiol`, `Oxime`, `Imine`, `Nitrile`, `Sulfone`, `Ether`, `Methoxy_group`, `Phenol_no_ortho_H-bond_donor`, `Beta-amino_alcohol`

**Carbonyl / acyl backbone**: C=O and thiocarbonyl, and their acyl derivatives.
`Carbonyl_group`, `Carbonyl_excluding_carboxyl`, `Ketone`, `Primary_amide`, `Imide`, `Urea`, `Lactone`, `Alkyl_carbamate`, `Thioketone_or_thioester`, `Amide`, `Ester`, `Lactam`, `Ketone_Topliss_definition`, `Aromatic_carbonyl`

**Aromatic & heteroaromatic rings**: planar aromatic π-systems, carbocyclic or heteroaromatic.
`Benzene_ring`, `Pyridine_ring`, `Nitrogen_on_aromatic_ring`, `Imidazole_ring`, `Oxazole_ring`, `Thiazole_ring`, `Furan_ring`, `Thiophene_ring`, `Pyrrole-type_NH`

**Saturated / scaffold rings**: non-aromatic rings and recurring saturated scaffolds.
`Piperidine_ring`, `Piperazine_ring`, `Morpholine_ring`, `Bicyclic_ring_system`, `Barbiturate_scaffold`, `Benzodiazepine_scaffold`

**Apolar hydrocarbon bulk & halogen**: saturated hydrocarbon and halogen; low intrinsic polarity.
`Unbranched_alkane`, `Halogen_any`

**Fragment matches**: listed where the match-set is broader than, or differs from, the name; detectors not listed match their name.
- `Allylic_oxidation_site`: sp³ C-H adjacent to a C=C.
- `Amide`: any acyl-nitrogen (ureas, imides, carbamates included).
- `Aniline`: aromatic-attached sp³ nitrogen (anilides and N,N-dialkyl included).
- `Aromatic_amine`: aryl-NH₂, aryl-hydrazides, and aryl-amidines.
- `Aromatic_carbonyl`: C=O whose carbon is part of an aromatic ring
- `Aryl_methyl_group`: benzylic C-H; any aryl-alkyl, not only methyl.
- `Beta-amino_alcohol`: HO-C-C-N with the nitrogen ring-bound or tert-alkyl-bound.
- `Diazo_group`: the `[N+]#N` (diazonium) form.
- `Ester`: acyclic esters and lactones.
- `Ether`: C-O-C, ester oxygens included.
- `Hydrazone`: C=N-N, semicarbazones included.
- `Hydroxamic_acid_or_N-oxide`: any N-O single bond (hydroxylamines, N-oxides, hydroxamic acids).
- `Ketone_Topliss_definition`: ketone, excluding diaryl and α-heteroatom forms.
- `Lactam`: β-lactam (four-membered) only.
- `Methoxy_group`: any O-CH₃, methyl esters included.
- `N-dealkylation_substrate_type_1`: N-CH₃ or N-CH₂CH₃ with an activated β-carbon.
- `N-dealkylation_substrate_type_2`: N-methyl on a saturated ring.
- `Nitroso_group`: C-nitroso and N-nitrosamine N=O.
- `Para-hydroxyphenyl`: a ring position open to para-hydroxylation (free para C-H with an activating substituent).
- `Phenol_no_ortho_H-bond_donor`: aromatic OH; matches catechol.
- `Phosphoric_acid`: phosphorus oxoacids and their esters.
- `Primary_amine`: any nitrogen carrying two H (primary amides, sulfonamides included), so `Primary_amine` overlaps `Primary_amide` and `Sulfonamide` as a column.
- `Secondary_amine`: any nitrogen carrying one H (pyrrole-type ring NH included).
- `Tertiary_amine`: any nitrogen carrying no H (pyridine-type ring N included).


---

## Shape

| Descriptor / concept | Definition / note |
| --- | --- |
Notation: `A` = heavy atoms, `dist(i,j)` = shortest bond distance, `P1` / `P2` / `P3` = number of 1- / 2- / 3-bond paths, `a` = `HallKierAlpha`.

| Descriptor / concept | Formula and reading |
| --- | --- |
| `Diameter` | `max_pairs dist(i,j)`: end-to-end length of the skeleton in bonds |
| `Radius` | `min_i max_j dist(i,j)`: from the most central atom to the farthest; ~`Diameter / 2` if acyclic, `= Diameter` in a single ring |
| `Kappa1` | `(A + a) * (A + a - 1)^2 / (P1 + a)^2`: `= A` for any acyclic skeleton; drops with each ring |
| `Kappa2` | `(A + a - 1) * (A + a - 2)^2 / (P2 + a)^2`: linearity; highest for an unbranched chain, lowered by every branch and ring |
| `Kappa3` | `(A + a - 1) * (A + a - 3)^2 / (P3 + a)^2` (A odd; `A + a - 2` in front if A even): high when branches sit at chain ends, low when they meet at the centre |
| `HallKierAlpha` | `sum_atoms(i) alpha_i`, `alpha` = size correction by element and hybridisation, sp3 C = 0: sp2/aromatic C -0.13, C=O oxygen -0.20, sp3 N/O -0.04, F -0.07, Cl +0.29, S +0.35, Br +0.48. Enters `Kappa1`-`Kappa3` as `a` |
| `Phi` | `Kappa1 * Kappa2 / A`: high for long unbranched acyclic chains, low for rings and branching |
| `Diameter / Radius` | Cyclicity: ~2 for any acyclic skeleton, towards 1 with rings (a single ring = 1) |
| `Phi` vs. `Kappa1` / `Kappa2` | `Phi` is a function of `Kappa1` and `Kappa2`, so carrying `Phi` alongside either repeats their values |

---

## Fingerprint density
`distinct_Morgan_environments(radius 0..r) / A`, `A` = heavy atoms. Low for repetitive, symmetric skeletons (benzene 0.33 at r = 1), high for varied ones (isohexane 1.33).

| Descriptor | Radius |
| --- | --- |
| `FpDensityMorgan1` | 1 |
| `FpDensityMorgan2` | 2 |
| `FpDensityMorgan3` | 3 |


---

## ErG pharmacophore pairs

| Key pattern | Interpretation |
|---|---|
| `ErG_<pair>_<band>` | Count of atom pairs carrying two pharmacophore properties (table below) at a topological separation; unordered pair, self-pairs allowed; separation is counted in bonds along the shortest path; one atom pair can contribute to several keys. |
| `<pair>` | `D_D`, `D_Ac`, `D_pos`, `D_neg`, `D_Hf`, `D_Ar`, `D_F`, `D_Hal`, `Ac_Ac`, `Ac_pos`, `Ac_neg`, `Ac_Hf`, `Ac_Ar`, `Ac_F`, `Ac_Hal`, `pos_pos`, `pos_neg`, `pos_Hf`, `pos_Ar`, `pos_F`, `pos_Hal`, `neg_neg`, `neg_Hf`, `neg_Ar`, `neg_F`, `neg_Hal`, `Hf_Hf`, `Hf_Ar`, `Hf_F`, `Hf_Hal`, `Ar_Ar`, `Ar_F`, `Ar_Hal`, `F_F`, `F_Hal`, `Hal_Hal` |
| `<band>` | `near` = 1-4, `mid` = 5-7, `far` = 8-15; each key sums counts across its band; `0` where no matching pair is present in the band. |
| Where each property sits | `Ar` sits at the aromatic ring centre, one step from each ring atom; two directly bonded rings are an `Ar`-`Ar` pair at separation 3. `F` and `Hal` sit at the halogen, so a halogen on an aromatic ring is an `Ar`-`F` or `Ar`-`Hal` pair at separation 2; each halogenated carbon counts once (CF3 is one `F`), and `F` and `Hal` on the same carbon are not paired with each other. |

Properties (RDKit ErG typing; one atom can carry several):

| Code | Assigned to |
|---|---|
| `D` | Heavy atom with a donatable H: N-H (amines, amides, ureas, sulfonamides, pyrrole/imidazole NH), O-H (alcohol, phenol, acid OH), S-H |
| `Ac` | Any oxygen (carbonyl, ether, ester, hydroxyl, sulfonyl, nitro, furan); N with a lone pair: non-quaternary amines, pyridine-type ring N, nitrile N, amidine =N, aniline N |
| `pos` | Amine N (primary, secondary, tertiary, ring amines, anilines), quaternary N, amidine/guanidine NH-type N, formally positive N (nitro N) |
| `neg` | The acid centre atom: carboxyl C, sulfonic S (acid or anion) |
| `Hf` | Branch carbon (isopropyl CH, tert-butyl C), ketone carbon, thioether S, and each aliphatic ring as one node |
| `Ar` | One node at the centre of each aromatic ring |
| `F` | A carbon carrying fluorine; one site per carbon (CF3 = one) |
| `Hal` | A carbon carrying Cl, Br or I; one site per carbon |

Illustrative composites:

| Form | Interpretation |
|---|---|
| `ErG_<pair>_<band> / HeavyAtomCount` | Pair contacts per heavy atom, molecular size removed. |
| `(ErG_<pair>_far - ErG_<pair>_near) / (ErG_<pair>_far + ErG_<pair>_near)` | One pair's separation balance, bounded [−1, +1], size-free. |
| `ErG_<pair_a>_<band> / (1 + ErG_<pair_b>_<band>)` | One pharmacophore relation against another at the same separation. |
| `indicator(ErG_<pair_a>_<band>) * indicator(ErG_<pair_b>_<band>)` | Two pharmacophore relations co-occurring. |
| `indicator(ErG_<pair_ab>_<band>) * indicator(ErG_<pair_ac>_<band>) * indicator(ErG_<pair_bc>_<band>)` | Three properties mutually in range, one band per edge. |
| `indicator(ErG_<pair>_<band>) * <descriptor>` | Descriptor read only where the pair is present at that separation. |

- `indicator(ErG_pos_Ar_mid) * indicator(ErG_Ac_pos_mid) * indicator(ErG_Ac_Ar_mid)` - a cation, an aromatic centre and an acceptor, each mid-range from the other two


---

## Topological indices

Graph invariants over the heavy-atom graph. Notation: `d_i` = heavy-atom degree of atom i, `dist(i,j)` = shortest bond distance, `sum_bonds(u,v)` / `sum_atoms(i)` / `sum_pairs(i<j)` = sum over bonds / atoms / unordered atom pairs.

| Key | Formula |
|---|---|
| `ABC` | `sum_bonds(u,v) sqrt((d_u + d_v - 2) / (d_u * d_v))` |
| `ABCGG` | `sum_bonds(u,v) sqrt((n_u + n_v - 2) / (n_u * n_v))`, `n_u` = number of atoms closer to u than to v |
| `AvgIpc` | Mean information content of the coefficients of the adjacency matrix's characteristic polynomial |
| `BalabanJ` | `B / (C + 1) * sum_bonds(u,v) 1 / sqrt(s_u * s_v)`, `s_i = sum_j dist(i,j)`, `B` = bonds, `C` = rings |
| `BertzCT` | Bond-connectivity complexity + atom-type diversity |
| `DetourIndex` | `sum_pairs(i<j) longest_simple_path(i,j)`; `= WPath` if acyclic, larger with rings (benzene 63 vs 27) |
| `ECIndex` | `sum_atoms(i) max_j dist(i,j) * d_i` |
| `SPS` | `mean_atoms(i) hyb_i * stereo_i * ring_i * d_i^2`, `hyb` = 1/2/3 for sp/sp2/sp3, `stereo` = 2 if stereocentre or stereo double-bond atom else 1, `ring` = 2 if in a non-aromatic ring else 1 (cyclohexane 24, benzene 8, butane 7.5) |
| `WPath` | `sum_pairs(i<j) dist(i,j)` |
| `WPol` | `count_pairs(i<j) dist(i,j) == 3` |
| `Zagreb1` | `sum_atoms(i) d_i^2` |
| `Zagreb2` | `sum_bonds(u,v) d_u * d_v` |

Illustrative composites:
- `WPath / DetourIndex` - tree-likeness
- `Zagreb1 / HeavyAtomCount` - branching density

---

## Surface area (VSA)

Each `<family>_VSA<n>` is the surface area of the atoms whose property value falls in bin n (bin 1 = lowest value). `LabuteASA` is the total surface, unbinned. The tables group adjacent bins that hold the same chemistry; sum a group's bins to use it as one quantity. Several bins mix atom types - read the atoms, not the bin number.

| Form | The column |
|---|---|
| `(bins) / LabuteASA` | Surface fraction |
| `(low bins) - (high bins)` | Surface asymmetry, e.g. `(PEOE_VSA1 + PEOE_VSA2) - (PEOE_VSA13 + PEOE_VSA14)` |
| `((low bins) - (high bins)) / ((low bins) + (high bins))` | That asymmetry normalised - bounded [−1, +1] and size-free (VSA areas are non-negative) |

Written out: `(SlogP_VSA1 - SlogP_VSA12) / (SlogP_VSA1 + SlogP_VSA12)` = polar N/O surface against halogen and sulfur surface.

Counter-ions in a salt are included; they fall in `PEOE_VSA14` and `SMR_VSA1`.

### `PEOE_VSA1`-`PEOE_VSA14` - Gasteiger partial charge (bin 1 = most negative)

| Bins | Charge | Atoms |
|---|---|---|
| 1-5 | < −0.10 | N and O. 1: ether and hydroxyl O, amide and aniline N. 2: carbonyl O, mainly amide C=O. 3-5: pyridine-type N, sulfonyl O, F; thioether and aromatic S, Cl (bin 5 zero in most molecules) |
| 6-7 | −0.10 to 0 | Hydrocarbon surface: mainly aromatic CH, with CH3 and CH2; Cl sits in bin 6 |
| 8-11 | 0 to 0.20 | Carbon next to heteroatoms or in substituted rings: sp3 C bonded to N or O (8-9), heteroatom-bearing and fused aromatic C (10-11). Mixed |
| 12-13 | 0.20 to 0.30 | Mainly amide and urea carbonyl C, with sulfonyl S |
| 14 | ≥ 0.30 | Mainly acid and ester carbonyl C, with CF3 C and counter-ions |

### `SlogP_VSA1`-`SlogP_VSA12` - Wildman-Crippen logP contribution (bin 1 = most hydrophilic)

| Bins | logP contribution | Atoms |
|---|---|---|
| 1 | < −0.4 | Polar N and O: amide and aniline N, ether and hydroxyl O |
| 2-3 | −0.4 to 0 | Mixed: mainly carbon bonded to N or O, with N and carbonyl O. Not polar surface |
| 4-5 | 0 to 0.15 | sp3 hydrocarbon (CH, CH2, CH3); bin 5 also carbon-substituted aromatic C |
| 6 | 0.15 to 0.20 | Almost entirely aromatic CH |
| 7-11 | 0.20 to 0.60 | Substituted and fused aromatic C; aromatic and CF3 F in bin 10; bin 9 never populated |
| 12 | ≥ 0.60 | Cl, Br and S |

### `SMR_VSA1`-`SMR_VSA10` - molar refractivity contribution (bin 1 = least polarisable)

| Bins | MR contribution | Atoms |
|---|---|---|
| 1 | < 1.29 | O (hydroxyl, ether, carbonyl, sulfonyl) and F |
| 2-3 | 1.29 to 2.24 | N only: pyridine-type, amide, amine N; bin 2 is nitrile N and rarely populated |
| 4-5 | 2.24 to 2.75 | sp3 hydrocarbon (CH2, CH3; branched CH and quaternary C in bin 4, with some primary-amine and imine N) |
| 6 | 2.75 to 3.05 | Almost entirely sp3 C bonded to N or O |
| 7 | 3.05 to 3.63 | Mostly aromatic CH |
| 8-9 | 3.63 to 4.0 | Substituted and fused aromatic C; bin 8 never populated |
| 10 | ≥ 4.0 | Mixed high-refractivity atoms: carbonyl C, S, Cl and Br, fused aromatic C |

### `EState_VSA1`-`EState_VSA11` - E-state index (bin 1 = lowest)

| Bins | E-state | Atoms |
|---|---|---|
| 1-2 | < 0.29 | Carbon bonded to heteroatoms: carbonyl C, sp3 C bonded to O or N; sulfonyl S |
| 3-5 | 0.29 to 1.54 | Mixed carbon: sp3, substituted aromatic and aromatic CH |
| 6-7 | 1.54 to 2.05 | Mostly aromatic CH |
| 8 | 2.05 to 4.69 | Mainly N, with aromatic CH |
| 9 | 4.69 to 9.17 | Ether and hydroxyl O, Cl |
| 10-11 | ≥ 9.17 | Carbonyl and sulfonyl O, F; bin 11 zero in nearly all molecules |

Cl, Br, I are near-neutral in charge (central `PEOE_VSA` bins) but lipophilic and polarisable (high `SlogP_VSA` / `SMR_VSA` bins).

`EState_VSA` bins atoms by E-state and sums their surface area. `VSA_EState1`-`VSA_EState10` is the transpose: it bins atoms by surface area and sums their E-state, so its values are summed E-state, not surface area.



---

## Illustrative cross-family composites

- `(MaxEStateIndex - MinEStateIndex) * (Diameter / Radius)` - electronic range × elongation
- `(NumAromaticHeterocycles / RingCount) * MolLogP` - lipophilic aromatic-heterocycle
- `(nN + nO + nS) / nC` - heteroatom-to-carbon ratio
- `ln1p(BertzCT) / HeavyAtomCount` - complexity per atom on a compressed scale


