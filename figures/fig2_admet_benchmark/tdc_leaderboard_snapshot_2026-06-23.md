# TDC ADMET Group — Full Leaderboards

Compilation of every currently-submitted model on all 22 TDC ADMET benchmark
endpoints. Values are the means ± standard deviation over 5 seeds, exactly as
published on the TDC leaderboard pages. This file contains **only the public
submissions** — none of your own runs are included.

Source: https://tdcommons.ai/benchmark/admet_group/overview/
Retrieved: 23 June 2026. Split is Scaffold for every endpoint.

---

## Data-integrity notes (read before using)

1. **Metric direction.** The optimisation direction is **not** uniform and the
   TDC site captions are unreliable. The correct direction per the metric column:
   - **MAE** (lower is better): Caco2, Lipophilicity, Solubility, PPBR, LD50.
   - **Spearman** (higher is better): VDss, Half-Life, CL-Hepatocyte, CL-Microsome.
   - **AUROC** (higher is better): HIA, Pgp, Bioavailability, BBB, CYP3A4-Substrate,
     hERG, AMES, DILI.
   - **AUPRC** (higher is better): CYP2C9-Veith, CYP2D6-Veith, CYP3A4-Veith,
     CYP2C9-Substrate, CYP2D6-Substrate.
   Several pages (LD50, CL-Hepatocyte, CYP2D6-Veith, CYP3A4-Veith) print
   "The lower the better" beneath a higher-is-better metric. Those captions are
   site errors; the rank order on each page is still correct.

2. **Bioavailability_Ma is corrupted on the live site.** Ranks 5–20 of the
   Bioavailability_Ma table are byte-identical to the Pgp_Broccatelli table
   (same models, same values, same order). This is a TDC rendering fault. Only
   the top four rows (MiniMol, MapLight+GNN, ZairaChem, MapLight) appear
   trustworthy. The remaining rows are reproduced **flagged** below and should
   not be treated as real Bioavailability numbers.

3. **"NaN" links** in some Contact/Paper cells are upstream placeholders, not
   data errors.

---

## Endpoint index

| # | Endpoint | Task | Metric | Dir. | Size | Entries |
|---|----------|------|--------|------|------|---------|
| 1 | Caco2_Wang | Regression | MAE | ↓ | 906 | 24 |
| 2 | Bioavailability_Ma | Binary | AUROC | ↑ | 640 | 20 (corrupted) |
| 3 | Lipophilicity_AstraZeneca | Regression | MAE | ↓ | 4,200 | 21 |
| 4 | Solubility_AqSolDB | Regression | MAE | ↓ | 9,982 | 18 |
| 5 | HIA_Hou | Binary | AUROC | ↑ | 578 | 20 |
| 6 | Pgp_Broccatelli | Binary | AUROC | ↑ | 1,212 | 16 |
| 7 | BBB_Martins | Binary | AUROC | ↑ | 1,975 | 26 |
| 8 | PPBR_AZ | Regression | MAE | ↓ | 1,797 | 20 |
| 9 | VDss_Lombardo | Regression | Spearman | ↑ | 1,130 | 19 |
| 10 | CYP2C9_Veith | Binary | AUPRC | ↑ | 12,092 | 20 |
| 11 | CYP2D6_Veith | Binary | AUPRC | ↑ | 13,130 | 19 |
| 12 | CYP3A4_Veith | Binary | AUPRC | ↑ | 12,328 | 19 |
| 13 | CYP2C9_Substrate_CarbonMangels | Binary | AUPRC | ↑ | 666 | 20 |
| 14 | CYP2D6_Substrate_CarbonMangels | Binary | AUPRC | ↑ | 664 | 18 |
| 15 | CYP3A4_Substrate_CarbonMangels | Binary | AUROC | ↑ | 667 | 19 |
| 16 | Half_Life_Obach | Regression | Spearman | ↑ | 667 | 20 |
| 17 | Clearance_Hepatocyte_AZ | Regression | Spearman | ↑ | 1,020 | 18 |
| 18 | Clearance_Microsome_AZ | Regression | Spearman | ↑ | 1,102 | 20 |
| 19 | LD50_Zhu | Regression | MAE | ↓ | 7,385 | 22 |
| 20 | hERG | Binary | AUROC | ↑ | 648 | 20 |
| 21 | AMES | Binary | AUROC | ↑ | 7,255 | 20 |
| 22 | DILI | Binary | AUROC | ↑ | 475 | 20 |

---

## 1. Caco2_Wang — MAE (lower is better), n=906

| Rank | Model | #Params | MAE |
|---|---|---|---|
| 1 | CaliciBoost | N/A | 0.256 ± 0.006 |
| 2 | XG Boost | 21 | 0.274 ± 0.004 |
| 3 | MapLight | N/A | 0.276 ± 0.005 |
| 4 | BaseBoosting | 365,713 | 0.285 ± 0.005 |
| 5 | MolMapNet-D | 407,617 | 0.287 ± 0.005 |
| 6 | MapLight + GNN | N/A | 0.287 ± 0.005 |
| 7 | XGBoost | 12 | 0.289 ± 0.011 |
| 8 | DeepMol (AutoML) | N/A | 0.297 ± 0.008 |
| 9 | Basic ML | N/A | 0.321 ± 0.005 |
| 10 | ADMETrix | N/A | 0.326 ± 0.042 |
| 11 | Chemprop-RDKit | N/A | 0.330 ± 0.024 |
| 12 | CFA | N/A | 0.335 ± 0.033 |
| 13 | Euclia ML model | 50 | 0.341 ± 0.004 |
| 14 | Chemprop | N/A | 0.344 ± 0.015 |
| 15 | MiniMol | N/A | 0.350 ± 0.018 |
| 16 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.393 ± 0.024 |
| 17 | AttentiveFP | 300,806 | 0.401 ± 0.032 |
| 18 | CNN (DeepPurpose) | 226,625 | 0.446 ± 0.036 |
| 19 | ContextPred | 2,067,053 | 0.502 ± 0.036 |
| 20 | NeuralFP | 480,193 | 0.530 ± 0.102 |
| 21 | AttrMasking | 2,067,053 | 0.546 ± 0.052 |
| 22 | GCN | 191,810 | 0.599 ± 0.104 |
| 23 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.908 ± 0.060 |
| 24 | admet_ai_v2 | N/A | 6.328 ± 0.101 |

---

## 2. Bioavailability_Ma — AUROC (higher is better), n=640

> **WARNING — corrupted source table.** Only ranks 1–4 are trustworthy. Ranks
> 5–20 are a verbatim copy of the Pgp_Broccatelli leaderboard and are almost
> certainly wrong for this endpoint. Reproduced as-published, flagged.

| Rank | Model | #Params | AUROC | Note |
|---|---|---|---|---|
| 1 | MiniMol | N/A | 0.942 ± 0.002 | trusted |
| 2 | MapLight + GNN | N/A | 0.938 ± 0.002 | trusted |
| 3 | ZairaChem | N/A | 0.935 ± 0.006 | trusted |
| 4 | MapLight | N/A | 0.930 ± 0.002 | trusted |
| 5 | SimGCN | 1,103,000 | 0.929 ± 0.010 | ⚠ Pgp dup |
| 6 | AttrMasking | 2,067,053 | 0.929 ± 0.006 | ⚠ Pgp dup |
| 7 | CFA | N/A | 0.928 ± 0.008 | ⚠ suspect |
| 8 | ADMETrix | N/A | 0.926 ± 0.008 | ⚠ suspect |
| 9 | ContextPred | 2,067,053 | 0.923 ± 0.005 | ⚠ Pgp dup |
| 10 | DeepMol (AutoML) | N/A | 0.922 ± 0.000 | ⚠ suspect |
| 11 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.918 ± 0.007 | ⚠ Pgp dup |
| 12 | CNN (DeepPurpose) | 226,625 | 0.908 ± 0.012 | ⚠ Pgp dup |
| 13 | NeuralFP | 480,193 | 0.902 ± 0.020 | ⚠ Pgp dup |
| 14 | GCN | 191,810 | 0.895 ± 0.021 | ⚠ Pgp dup |
| 15 | AttentiveFP | 300,806 | 0.892 ± 0.012 | ⚠ Pgp dup |
| 16 | Chemprop-RDKit | N/A | 0.886 ± 0.016 | ⚠ Pgp dup |
| 17 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.880 ± 0.006 | ⚠ Pgp dup |
| 18 | Chemprop | N/A | 0.860 ± 0.036 | ⚠ Pgp dup |
| 19 | Euclia ML model | 50 | 0.845 ± 0.003 | ⚠ Pgp dup |
| 20 | Basic ML | N/A | 0.818 ± 0.000 | ⚠ Pgp dup |

---

## 3. Lipophilicity_AstraZeneca — MAE (lower is better), n=4,200

| Rank | Model | #Params | MAE |
|---|---|---|---|
| 1 | MiniMol | N/A | 0.456 ± 0.008 |
| 2 | Chemprop-RDKit | N/A | 0.467 ± 0.006 |
| 3 | Chemprop | N/A | 0.470 ± 0.009 |
| 4 | BaseBoosting KyQVZ6b2 | N/A | 0.479 ± 0.007 |
| 5 | ADMETrix | N/A | 0.512 ± 0.010 |
| 6 | CMPNN | N/A | 0.515 ± 0.008 |
| 7 | MapLight + GNN | N/A | 0.525 ± 0.003 |
| 8 | ContextPred | 2,067,053 | 0.535 ± 0.012 |
| 9 | StackingRegressor (DeepMol) | N/A | 0.538 ± 0.001 |
| 10 | MapLight | N/A | 0.539 ± 0.002 |
| 11 | GCN | 191,810 | 0.541 ± 0.011 |
| 12 | AttrMasking | 2,067,053 | 0.547 ± 0.024 |
| 13 | NeuralFP | 480,193 | 0.563 ± 0.023 |
| 14 | AttentiveFP | 300,806 | 0.572 ± 0.007 |
| 15 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.574 ± 0.017 |
| 16 | Basic ML | N/A | 0.617 ± 0.003 |
| 17 | Euclia ML model | 50 | 0.621 ± 0.005 |
| 18 | CFA | N/A | 0.626 ± 0.013 |
| 19 | DeepMol (AutoML) | N/A | 0.656 ± 0.012 |
| 20 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.701 ± 0.009 |
| 21 | CNN (DeepPurpose) | 226,625 | 0.743 ± 0.020 |

---

## 4. Solubility_AqSolDB — MAE (lower is better), n=9,982

| Rank | Model | #Params | MAE |
|---|---|---|---|
| 1 | MiniMol | N/A | 0.741 ± 0.013 |
| 2 | Chemprop-RDKit | N/A | 0.761 ± 0.025 |
| 3 | DeepMol (AutoML) | N/A | 0.775 ± 0.006 |
| 4 | AttentiveFP | 300,806 | 0.776 ± 0.008 |
| 5 | MapLight + GNN | N/A | 0.789 ± 0.003 |
| 6 | MapLight | N/A | 0.792 ± 0.002 |
| 7 | CMPNN | N/A | 0.796 ± 0.038 |
| 8 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.827 ± 0.047 |
| 9 | Basic ML | N/A | 0.828 ± 0.002 |
| 10 | Chemprop | N/A | 0.829 ± 0.022 |
| 11 | GCN | 191,810 | 0.907 ± 0.020 |
| 12 | CFA | N/A | 0.939 ± 0.030 |
| 13 | NeuralFP | 480,193 | 0.947 ± 0.016 |
| 14 | CNN (DeepPurpose) | 226,625 | 1.023 ± 0.023 |
| 15 | AttrMasking | 2,067,053 | 1.026 ± 0.020 |
| 16 | ContextPred | 2,067,053 | 1.040 ± 0.045 |
| 17 | Euclia ML model | 50 | 1.076 ± 0.016 |
| 18 | Morgan + MLP (DeepPurpose) | 1,477,185 | 1.203 ± 0.019 |

---

## 5. HIA_Hou — AUROC (higher is better), n=578

| Rank | Model | #Params | AUROC |
|---|---|---|---|
| 1 | MiniMol | N/A | 0.993 ± 0.005 |
| 2 | DeepMol (AutoML) | N/A | 0.990 ± 0.002 |
| 3 | MapLight + GNN | N/A | 0.989 ± 0.001 |
| 4 | RFStacker | 1,858,225 | 0.988 ± 0.002 |
| 5 | MapLight | N/A | 0.986 ± 0.000 |
| 6 | ADMETrix | N/A | 0.985 ± 0.003 |
| 7 | Chemprop-RDKit | N/A | 0.981 ± 0.002 |
| 8 | CFA | N/A | 0.981 ± 0.009 |
| 9 | AttrMasking | 2,067,053 | 0.978 ± 0.006 |
| 10 | ContextPred | 2,067,053 | 0.975 ± 0.004 |
| 11 | AttentiveFP | 300,806 | 0.974 ± 0.007 |
| 12 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.972 ± 0.008 |
| 13 | Chemprop | N/A | 0.965 ± 0.005 |
| 14 | ZairaChem | N/A | 0.948 ± 0.018 |
| 15 | NeuralFP | 480,193 | 0.943 ± 0.014 |
| 16 | GCN | 191,810 | 0.936 ± 0.024 |
| 17 | Euclia ML model | 50 | 0.926 ± 0.017 |
| 18 | CNN (DeepPurpose) | 226,625 | 0.869 ± 0.026 |
| 19 | Basic ML | N/A | 0.818 ± 0.010 |
| 20 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.807 ± 0.072 |

---

## 6. Pgp_Broccatelli — AUROC (higher is better), n=1,212

| Rank | Model | #Params | AUROC |
|---|---|---|---|
| 1 | MapLight + GNN | N/A | 0.938 ± 0.002 |
| 2 | ZairaChem | N/A | 0.935 ± 0.006 |
| 3 | MapLight | N/A | 0.930 ± 0.002 |
| 4 | SimGCN | 1,103,000 | 0.929 ± 0.010 |
| 5 | AttrMasking | 2,067,053 | 0.929 ± 0.006 |
| 6 | ContextPred | 2,067,053 | 0.923 ± 0.005 |
| 7 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.918 ± 0.007 |
| 8 | CNN (DeepPurpose) | 226,625 | 0.908 ± 0.012 |
| 9 | NeuralFP | 480,193 | 0.902 ± 0.020 |
| 10 | GCN | 191,810 | 0.895 ± 0.021 |
| 11 | AttentiveFP | 300,806 | 0.892 ± 0.012 |
| 12 | Chemprop-RDKit | N/A | 0.886 ± 0.016 |
| 13 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.880 ± 0.006 |
| 14 | Chemprop | N/A | 0.860 ± 0.036 |
| 15 | Euclia ML model | 50 | 0.845 ± 0.003 |
| 16 | Basic ML | N/A | 0.818 ± 0.000 |

---

## 7. BBB_Martins — AUROC (higher is better), n=1,975

| Rank | Model | #Params | AUROC |
|---|---|---|---|
| 1 | MiniMol | N/A | 0.924 ± 0.003 |
| 2 | CFA | N/A | 0.920 ± 0.006 |
| 3 | MapLight | N/A | 0.916 ± 0.001 |
| 4 | Lantern RADR Ensemble | N/A | 0.915 ± 0.002 |
| 5 | MapLight + GNN | N/A | 0.913 ± 0.001 |
| 6 | Lantern RADR Deep Neural Network | N/A | 0.912 ± 0.003 |
| 7 | ZairaChem | N/A | 0.910 ± 0.024 |
| 8 | Lantern RADR Random Forest | 319 | 0.908 ± 0.002 |
| 9 | ADMETrix | N/A | 0.906 ± 0.035 |
| 10 | Lantern RADR SVM | 241 | 0.905 ± 0.007 |
| 11 | Lantern RADR Logistic Regression | 456 | 0.903 ± 0.002 |
| 12 | SimGCN | 1,103,000 | 0.901 ± 0.007 |
| 13 | ContextPred | 2,067,053 | 0.897 ± 0.004 |
| 14 | AttrMasking | 2,067,053 | 0.892 ± 0.012 |
| 15 | CMPNN | N/A | 0.890 ± 0.016 |
| 16 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.889 ± 0.016 |
| 17 | Chemprop-RDKit | N/A | 0.869 ± 0.027 |
| 18 | DeepMol (AutoML) | N/A | 0.868 ± 0.007 |
| 19 | AttentiveFP | 300,806 | 0.855 ± 0.011 |
| 20 | GCN | 191,810 | 0.842 ± 0.016 |
| 21 | NeuralFP | 480,193 | 0.836 ± 0.009 |
| 22 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.823 ± 0.015 |
| 23 | Chemprop | N/A | 0.821 ± 0.112 |
| 24 | Basic ML | N/A | 0.811 ± 0.013 |
| 25 | CNN (DeepPurpose) | 226,625 | 0.781 ± 0.030 |
| 26 | Euclia ML model | 50 | 0.725 ± 0.019 |

---

## 8. PPBR_AZ — MAE (lower is better), n=1,797

| Rank | Model | #Params | MAE |
|---|---|---|---|
| 1 | Gradient Boost | 1 | 7.440 ± 0.024 |
| 2 | MapLight + GNN | N/A | 7.526 ± 0.106 |
| 3 | MapLight | N/A | 7.660 ± 0.058 |
| 4 | MiniMol | N/A | 7.696 ± 0.125 |
| 5 | Chemprop | N/A | 7.788 ± 0.210 |
| 6 | BaseBoosting KyQVZ6b2 | N/A | 7.914 ± 0.096 |
| 7 | DeepMol (AutoML) | N/A | 7.990 ± 0.104 |
| 8 | ADMETrix | N/A | 8.200 ± 0.114 |
| 9 | Chemprop-RDKit | N/A | 8.288 ± 0.173 |
| 10 | CFA | N/A | 8.680 ± 0.262 |
| 11 | Basic ML | N/A | 9.185 ± 0.000 |
| 12 | NeuralFP | 480,193 | 9.292 ± 0.384 |
| 13 | AttentiveFP | 300,806 | 9.373 ± 0.335 |
| 14 | ContextPred | 2,067,053 | 9.445 ± 0.224 |
| 15 | Euclia ML model | 50 | 9.942 ± 0.121 |
| 16 | RDKit2D + MLP (DeepPurpose) | 633,409 | 9.994 ± 0.319 |
| 17 | AttrMasking | 2,067,053 | 10.075 ± 0.202 |
| 18 | GCN | 191,810 | 10.194 ± 0.373 |
| 19 | CNN (DeepPurpose) | 226,625 | 11.106 ± 0.358 |
| 20 | Morgan + MLP (DeepPurpose) | 1,477,185 | 12.848 ± 0.362 |

---

## 9. VDss_Lombardo — Spearman (higher is better), n=1,130

| Rank | Model | #Params | Spearman |
|---|---|---|---|
| 1 | MapLight + GNN | N/A | 0.713 ± 0.007 |
| 2 | MapLight | N/A | 0.707 ± 0.009 |
| 3 | CFA | N/A | 0.628 ± 0.023 |
| 4 | Basic ML | N/A | 0.627 ± 0.010 |
| 5 | Euclia ML model | 50 | 0.609 ± 0.014 |
| 6 | SimGCN | 1,103,000 | 0.582 ± 0.031 |
| 7 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.561 ± 0.025 |
| 8 | AttrMasking | 2,067,053 | 0.559 ± 0.019 |
| 9 | MiniMol | N/A | 0.535 ± 0.027 |
| 10 | DeepMol (AutoML) | N/A | 0.497 ± 0.011 |
| 11 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.493 ± 0.011 |
| 12 | Chemprop | N/A | 0.491 ± 0.046 |
| 13 | ContextPred | 2,067,053 | 0.485 ± 0.092 |
| 14 | ADMETrix | N/A | 0.475 ± 0.022 |
| 15 | GCN | 191,810 | 0.457 ± 0.050 |
| 16 | Chemprop-RDKit | N/A | 0.389 ± 0.075 |
| 17 | NeuralFP | 480,193 | 0.258 ± 0.162 |
| 18 | AttentiveFP | 300,806 | 0.241 ± 0.145 |
| 19 | CNN (DeepPurpose) | 226,625 | 0.226 ± 0.114 |

---

## 10. CYP2C9_Veith — AUPRC (higher is better), n=12,092

| Rank | Model | #Params | AUPRC |
|---|---|---|---|
| 1 | MapLight + GNN | N/A | 0.859 ± 0.001 |
| 2 | ContextPred | 2,067,053 | 0.839 ± 0.003 |
| 3 | AttrMasking | 2,067,053 | 0.829 ± 0.003 |
| 4 | MiniMol | N/A | 0.823 ± 0.006 |
| 5 | ADMETrix | N/A | 0.789 ± 0.004 |
| 6 | ZairaChem | N/A | 0.786 ± 0.004 |
| 7 | MapLight | N/A | 0.783 ± 0.002 |
| 8 | Chemprop-RDKit | N/A | 0.777 ± 0.003 |
| 9 | ColorRefinement + Weighted Ensemble LGBM | 68 | 0.767 ± 0.003 |
| 10 | DeepMol (AutoML) | N/A | 0.758 ± 0.002 |
| 11 | Chemprop | N/A | 0.754 ± 0.002 |
| 12 | CFA | N/A | 0.751 ± 0.006 |
| 13 | AttentiveFP | 300,806 | 0.749 ± 0.004 |
| 14 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.742 ± 0.006 |
| 15 | NeuralFP | 480,193 | 0.739 ± 0.010 |
| 16 | GCN | 191,810 | 0.735 ± 0.004 |
| 17 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.715 ± 0.004 |
| 18 | CNN (DeepPurpose) | 226,625 | 0.713 ± 0.006 |
| 19 | Basic ML | N/A | 0.556 ± 0.000 |
| 20 | Euclia ML model | 50 | 0.536 ± 0.003 |

---

## 11. CYP2D6_Veith — AUPRC (higher is better), n=13,130

| Rank | Model | #Params | AUPRC |
|---|---|---|---|
| 1 | MapLight + GNN | N/A | 0.790 ± 0.001 |
| 2 | ContextPred | 2,067,053 | 0.739 ± 0.005 |
| 3 | MapLight | N/A | 0.723 ± 0.003 |
| 4 | AttrMasking | 2,067,053 | 0.721 ± 0.009 |
| 5 | MiniMol | N/A | 0.719 ± 0.004 |
| 6 | ADMETrix | N/A | 0.718 ± 0.006 |
| 7 | DeepMol (AutoML) | N/A | 0.685 ± 0.000 |
| 8 | Chemprop-RDKit | N/A | 0.673 ± 0.007 |
| 9 | CFA | N/A | 0.664 ± 0.012 |
| 10 | Chemprop | N/A | 0.649 ± 0.016 |
| 11 | AttentiveFP | 300,806 | 0.646 ± 0.014 |
| 12 | ZairaChem | N/A | 0.644 ± 0.085 |
| 13 | NeuralFP | 480,193 | 0.627 ± 0.009 |
| 14 | GCN | 191,810 | 0.616 ± 0.020 |
| 15 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.616 ± 0.007 |
| 16 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.587 ± 0.011 |
| 17 | CNN (DeepPurpose) | 226,625 | 0.544 ± 0.053 |
| 18 | Basic ML | N/A | 0.358 ± 0.000 |
| 19 | Euclia ML model | 50 | 0.348 ± 0.004 |

---

## 12. CYP3A4_Veith — AUPRC (higher is better), n=12,328

| Rank | Model | #Params | AUPRC |
|---|---|---|---|
| 1 | MapLight + GNN | N/A | 0.916 ± 0.000 |
| 2 | ContextPred | 2,067,053 | 0.904 ± 0.002 |
| 3 | AttrMasking | 2,067,053 | 0.902 ± 0.002 |
| 4 | ADMETrix | N/A | 0.884 ± 0.001 |
| 5 | MapLight | N/A | 0.881 ± 0.001 |
| 6 | MiniMol | N/A | 0.877 ± 0.001 |
| 7 | Chemprop-RDKit | N/A | 0.876 ± 0.003 |
| 8 | ZairaChem | N/A | 0.875 ± 0.002 |
| 9 | DeepMol (AutoML) | N/A | 0.867 ± 0.002 |
| 10 | Chemprop | N/A | 0.862 ± 0.003 |
| 11 | CFA | N/A | 0.855 ± 0.004 |
| 12 | AttentiveFP | 300,806 | 0.851 ± 0.006 |
| 13 | NeuralFP | 480,193 | 0.849 ± 0.004 |
| 14 | GCN | 191,810 | 0.840 ± 0.010 |
| 15 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.829 ± 0.007 |
| 16 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.827 ± 0.009 |
| 17 | CNN (DeepPurpose) | 226,625 | 0.821 ± 0.003 |
| 18 | Euclia ML model | 50 | 0.696 ± 0.004 |
| 19 | Basic ML | N/A | 0.654 ± 0.000 |

---

## 13. CYP2C9_Substrate_CarbonMangels — AUPRC (higher is better), n=666

| Rank | Model | #Params | AUPRC |
|---|---|---|---|
| 1 | MiniMol | N/A | 0.474 ± 0.025 |
| 2 | ZairaChem | N/A | 0.441 ± 0.033 |
| 3 | MapLight + GNN | N/A | 0.437 ± 0.008 |
| 4 | Random Forest | 9 | 0.437 ± 0.022 |
| 5 | SimGCN | 1,103,000 | 0.433 ± 0.017 |
| 6 | CFA | N/A | 0.417 ± 0.010 |
| 7 | DeepMol (AutoML) | N/A | 0.417 ± 0.005 |
| 8 | MapLight | N/A | 0.415 ± 0.008 |
| 9 | Chemprop-RDKit | N/A | 0.400 ± 0.008 |
| 10 | ContextPred | 2,067,053 | 0.392 ± 0.026 |
| 11 | Chemprop | N/A | 0.382 ± 0.019 |
| 12 | AttrMasking | 2,067,053 | 0.381 ± 0.045 |
| 13 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.380 ± 0.015 |
| 14 | AttentiveFP | 300,806 | 0.375 ± 0.032 |
| 15 | CNN (DeepPurpose) | 226,625 | 0.367 ± 0.059 |
| 16 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.360 ± 0.040 |
| 17 | NeuralFP | 480,193 | 0.359 ± 0.059 |
| 18 | Euclia ML model | 50 | 0.347 ± 0.018 |
| 19 | GCN | 191,810 | 0.344 ± 0.051 |
| 20 | Basic ML | N/A | 0.281 ± 0.000 |

---

## 14. CYP2D6_Substrate_CarbonMangels — AUPRC (higher is better), n=664

| Rank | Model | #Params | AUPRC |
|---|---|---|---|
| 1 | ContextPred | 2,067,053 | 0.736 ± 0.024 |
| 2 | DeepMol (AutoML) | N/A | 0.731 ± 0.037 |
| 3 | MapLight + GNN | N/A | 0.720 ± 0.002 |
| 4 | MapLight | N/A | 0.713 ± 0.009 |
| 5 | CFA | N/A | 0.704 ± 0.015 |
| 6 | AttrMasking | 2,067,053 | 0.704 ± 0.028 |
| 7 | MiniMol | N/A | 0.695 ± 0.032 |
| 8 | Chemprop-RDKit | N/A | 0.686 ± 0.031 |
| 9 | ZairaChem | N/A | 0.685 ± 0.029 |
| 10 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.677 ± 0.047 |
| 11 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.671 ± 0.066 |
| 12 | Chemprop | N/A | 0.632 ± 0.037 |
| 13 | GCN | 191,810 | 0.617 ± 0.039 |
| 14 | AttentiveFP | 300,806 | 0.574 ± 0.030 |
| 15 | NeuralFP | 480,193 | 0.572 ± 0.062 |
| 16 | Euclia ML model | 50 | 0.498 ± 0.015 |
| 17 | CNN (DeepPurpose) | 226,625 | 0.485 ± 0.037 |
| 18 | Basic ML | N/A | 0.478 ± 0.018 |

---

## 15. CYP3A4_Substrate_CarbonMangels — AUROC (higher is better), n=667

| Rank | Model | #Params | AUROC |
|---|---|---|---|
| 1 | CFA | N/A | 0.667 ± 0.019 |
| 2 | MiniMol | N/A | 0.663 ± 0.008 |
| 3 | CNN (DeepPurpose) | 226,625 | 0.662 ± 0.031 |
| 4 | DeepMol (AutoML) | N/A | 0.655 ± 0.003 |
| 5 | MapLight | N/A | 0.650 ± 0.006 |
| 6 | MapLight + GNN | N/A | 0.647 ± 0.008 |
| 7 | SimGCN | 1,103,000 | 0.640 ± 0.016 |
| 8 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.639 ± 0.012 |
| 9 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.633 ± 0.013 |
| 10 | ZairaChem | N/A | 0.630 ± 0.008 |
| 11 | Euclia ML model | 50 | 0.629 ± 0.027 |
| 12 | Chemprop-RDKit | N/A | 0.619 ± 0.030 |
| 13 | ContextPred | 2,067,053 | 0.609 ± 0.025 |
| 14 | Basic ML | N/A | 0.605 ± 0.000 |
| 15 | Chemprop | N/A | 0.596 ± 0.018 |
| 16 | GCN | 191,810 | 0.590 ± 0.023 |
| 17 | AttrMasking | 2,067,053 | 0.582 ± 0.021 |
| 18 | NeuralFP | 480,193 | 0.578 ± 0.020 |
| 19 | AttentiveFP | 300,806 | 0.576 ± 0.025 |

---

## 16. Half_Life_Obach — Spearman (higher is better), n=667

| Rank | Model | #Params | Spearman |
|---|---|---|---|
| 1 | CFA | N/A | 0.576 ± 0.025 |
| 2 | MapLight | N/A | 0.562 ± 0.008 |
| 3 | MapLight + GNN | N/A | 0.557 ± 0.034 |
| 4 | Euclia ML model | 50 | 0.547 ± 0.032 |
| 5 | Voting Regressor (KNN, SVM) | 5 | 0.544 ± 0.034 |
| 6 | MiniMol | N/A | 0.495 ± 0.042 |
| 7 | DeepMol (AutoML) | N/A | 0.485 ± 0.039 |
| 8 | Basic ML | N/A | 0.438 ± 0.011 |
| 9 | SimGCN | 1,103,000 | 0.392 ± 0.065 |
| 10 | ADMETrix | N/A | 0.372 ± 0.026 |
| 11 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.329 ± 0.083 |
| 12 | Chemprop | N/A | 0.265 ± 0.032 |
| 13 | Chemprop-RDKit | N/A | 0.239 ± 0.019 |
| 14 | GCN | 191,810 | 0.239 ± 0.100 |
| 15 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.184 ± 0.111 |
| 16 | NeuralFP | 480,193 | 0.177 ± 0.165 |
| 17 | AttrMasking | 2,067,053 | 0.151 ± 0.068 |
| 18 | ContextPred | 2,067,053 | 0.129 ± 0.114 |
| 19 | AttentiveFP | 300,806 | 0.085 ± 0.068 |
| 20 | CNN (DeepPurpose) | 226,625 | 0.038 ± 0.138 |

---

## 17. Clearance_Hepatocyte_AZ — Spearman (higher is better), n=1,020

> Site caption says "lower the better" — this is a site error; higher Spearman is better.

| Rank | Model | #Params | Spearman |
|---|---|---|---|
| 1 | CFA | N/A | 0.536 ± 0.020 |
| 2 | MapLight + GNN | N/A | 0.498 ± 0.009 |
| 3 | MapLight | N/A | 0.466 ± 0.012 |
| 4 | ADMETrix | N/A | 0.447 ± 0.028 |
| 5 | MiniMol | N/A | 0.446 ± 0.029 |
| 6 | Basic ML | N/A | 0.440 ± 0.003 |
| 7 | DeepMol (AutoML) | N/A | 0.440 ± 0.011 |
| 8 | ContextPred | 2,067,053 | 0.439 ± 0.026 |
| 9 | Chemprop | N/A | 0.431 ± 0.006 |
| 10 | Chemprop-RDKit | N/A | 0.430 ± 0.021 |
| 11 | Euclia ML model | 50 | 0.424 ± 0.008 |
| 12 | AttrMasking | 2,067,053 | 0.413 ± 0.028 |
| 13 | NeuralFP | 480,193 | 0.401 ± 0.037 |
| 14 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.382 ± 0.007 |
| 15 | GCN | 191,810 | 0.366 ± 0.063 |
| 16 | AttentiveFP | 300,806 | 0.289 ± 0.022 |
| 17 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.272 ± 0.068 |
| 18 | CNN (DeepPurpose) | 226,625 | 0.235 ± 0.021 |

---

## 18. Clearance_Microsome_AZ — Spearman (higher is better), n=1,102

| Rank | Model | #Params | Spearman |
|---|---|---|---|
| 1 | MapLight + GNN | N/A | 0.630 ± 0.010 |
| 2 | MiniMol | N/A | 0.628 ± 0.005 |
| 3 | MapLight | N/A | 0.626 ± 0.008 |
| 4 | CFA | N/A | 0.625 ± 0.012 |
| 5 | RFStacker | 1,858,225 | 0.625 ± 0.002 |
| 6 | Chemprop-RDKit | N/A | 0.599 ± 0.025 |
| 7 | SimGCN | 1,103,000 | 0.597 ± 0.025 |
| 8 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.586 ± 0.014 |
| 9 | AttrMasking | 2,067,053 | 0.585 ± 0.034 |
| 10 | ContextPred | 2,067,053 | 0.578 ± 0.007 |
| 11 | Euclia ML model | 50 | 0.572 ± 0.010 |
| 12 | ADMETrix | N/A | 0.556 ± 0.015 |
| 13 | Chemprop | N/A | 0.555 ± 0.022 |
| 14 | DeepMol (AutoML) | N/A | 0.553 ± 0.013 |
| 15 | GCN | 191,810 | 0.532 ± 0.033 |
| 16 | NeuralFP | 480,193 | 0.529 ± 0.015 |
| 17 | Basic ML | N/A | 0.518 ± 0.005 |
| 18 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.492 ± 0.020 |
| 19 | AttentiveFP | 300,806 | 0.365 ± 0.055 |
| 20 | CNN (DeepPurpose) | 226,625 | 0.252 ± 0.116 |

---

## 19. LD50_Zhu — MAE (lower is better), n=7,385

> Site caption says "higher the better" — this is a site error; lower MAE is better.

| Rank | Model | #Params | MAE |
|---|---|---|---|
| 1 | BaseBoosting KyQVZ6b2 | N/A | 0.552 ± 0.009 |
| 2 | ADMETrix | N/A | 0.573 ± 0.010 |
| 3 | MiniMol | N/A | 0.585 ± 0.008 |
| 4 | MACCS keys + autoML | N/A | 0.588 ± 0.005 |
| 5 | Chemprop | N/A | 0.606 ± 0.024 |
| 6 | DeepMol (AutoML) | N/A | 0.614 ± 0.004 |
| 7 | MapLight | N/A | 0.621 ± 0.003 |
| 8 | QuGIN | 1,797,506 | 0.622 ± 0.015 |
| 9 | Chemprop-RDKit | N/A | 0.625 ± 0.022 |
| 10 | CFA | N/A | 0.630 ± 0.012 |
| 11 | CMPNN | N/A | 0.631 ± 0.021 |
| 12 | MapLight + GNN | N/A | 0.633 ± 0.003 |
| 13 | Basic ML | N/A | 0.636 ± 0.001 |
| 14 | Euclia ML model | 50 | 0.646 ± 0.011 |
| 15 | GCN | 191,810 | 0.649 ± 0.026 |
| 16 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.649 ± 0.019 |
| 17 | NeuralFP | 480,193 | 0.667 ± 0.020 |
| 18 | ContextPred | 2,067,053 | 0.669 ± 0.030 |
| 19 | CNN (DeepPurpose) | 226,625 | 0.675 ± 0.011 |
| 20 | AttentiveFP | 300,806 | 0.678 ± 0.012 |
| 21 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.678 ± 0.003 |
| 22 | AttrMasking | 2,067,053 | 0.685 ± 0.025 |

---

## 20. hERG — AUROC (higher is better), n=648

| Rank | Model | #Params | AUROC |
|---|---|---|---|
| 1 | MapLight + GNN | N/A | 0.880 ± 0.002 |
| 2 | CFA | N/A | 0.875 ± 0.014 |
| 3 | SimGCN | 1,103,000 | 0.874 ± 0.014 |
| 4 | MapLight | N/A | 0.871 ± 0.004 |
| 5 | ZairaChem | N/A | 0.856 ± 0.009 |
| 6 | MiniMol | N/A | 0.846 ± 0.016 |
| 7 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.841 ± 0.020 |
| 8 | Chemprop-RDKit | N/A | 0.840 ± 0.007 |
| 9 | ADMETrix | N/A | 0.836 ± 0.025 |
| 10 | AttentiveFP | 300,806 | 0.825 ± 0.007 |
| 11 | AttrMasking | 2,067,053 | 0.778 ± 0.046 |
| 12 | DeepMol (AutoML) | N/A | 0.763 ± 0.015 |
| 13 | ContextPred | 2,067,053 | 0.756 ± 0.023 |
| 14 | CNN (DeepPurpose) | 226,625 | 0.754 ± 0.037 |
| 15 | Euclia ML model | 50 | 0.749 ± 0.032 |
| 16 | GCN | 191,810 | 0.738 ± 0.038 |
| 17 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.736 ± 0.023 |
| 18 | NeuralFP | 480,193 | 0.722 ± 0.034 |
| 19 | Chemprop | N/A | 0.721 ± 0.045 |
| 20 | Basic ML | N/A | 0.715 ± 0.011 |

---

## 21. AMES — AUROC (higher is better), n=7,255

| Rank | Model | #Params | AUROC |
|---|---|---|---|
| 1 | ZairaChem | N/A | 0.871 ± 0.002 |
| 2 | ADMETrix | N/A | 0.870 ± 0.006 |
| 3 | MapLight + GNN | N/A | 0.869 ± 0.002 |
| 4 | MapLight | N/A | 0.868 ± 0.002 |
| 5 | CFA | N/A | 0.852 ± 0.005 |
| 6 | Chemprop-RDKit | N/A | 0.850 ± 0.004 |
| 7 | MiniMol | N/A | 0.849 ± 0.004 |
| 8 | DeepMol (AutoML) | N/A | 0.847 ± 0.007 |
| 9 | CMPNN | N/A | 0.843 ± 0.009 |
| 10 | Chemprop | N/A | 0.842 ± 0.014 |
| 11 | AttrMasking | 2,067,053 | 0.842 ± 0.008 |
| 12 | ContextPred | 2,067,053 | 0.837 ± 0.009 |
| 13 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.823 ± 0.011 |
| 14 | NeuralFP | 480,193 | 0.823 ± 0.006 |
| 15 | GCN | 191,810 | 0.818 ± 0.010 |
| 16 | AttentiveFP | 300,806 | 0.814 ± 0.008 |
| 17 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.794 ± 0.008 |
| 18 | CNN (DeepPurpose) | 226,625 | 0.776 ± 0.015 |
| 19 | Euclia ML model | 50 | 0.755 ± 0.003 |
| 20 | Basic ML | N/A | 0.716 ± 0.000 |

---

## 22. DILI — AUROC (higher is better), n=475

| Rank | Model | #Params | AUROC |
|---|---|---|---|
| 1 | MiniMol | N/A | 0.956 ± 0.006 |
| 2 | ZairaChem | N/A | 0.925 ± 0.005 |
| 3 | AttrMasking | 2,067,053 | 0.919 ± 0.008 |
| 4 | CFA | N/A | 0.919 ± 0.014 |
| 5 | MapLight + GNN | N/A | 0.917 ± 0.005 |
| 6 | SimGCN | 1,103,000 | 0.909 ± 0.011 |
| 7 | ADMETrix | N/A | 0.906 ± 0.016 |
| 8 | Chemprop | N/A | 0.899 ± 0.008 |
| 9 | Chemprop-RDKit | N/A | 0.887 ± 0.011 |
| 10 | MapLight | N/A | 0.887 ± 0.006 |
| 11 | AttentiveFP | 300,806 | 0.886 ± 0.015 |
| 12 | DeepMol (AutoML) | N/A | 0.885 ± 0.014 |
| 13 | RDKit2D + MLP (DeepPurpose) | 633,409 | 0.875 ± 0.019 |
| 14 | Euclia ML model | 50 | 0.873 ± 0.024 |
| 15 | ContextPred | 2,067,053 | 0.861 ± 0.018 |
| 16 | GCN | 191,810 | 0.859 ± 0.033 |
| 17 | NeuralFP | 480,193 | 0.851 ± 0.026 |
| 18 | Morgan + MLP (DeepPurpose) | 1,477,185 | 0.832 ± 0.021 |
| 19 | CNN (DeepPurpose) | 226,625 | 0.792 ± 0.016 |
| 20 | Basic ML | N/A | 0.700 ± 0.000 |

---

## Models appearing as current #1

| Endpoint | Leader | Score |
|---|---|---|
| Caco2_Wang | CaliciBoost | 0.256 MAE |
| Bioavailability_Ma | MiniMol | 0.942 AUROC |
| Lipophilicity_AstraZeneca | MiniMol | 0.456 MAE |
| Solubility_AqSolDB | MiniMol | 0.741 MAE |
| HIA_Hou | MiniMol | 0.993 AUROC |
| Pgp_Broccatelli | MapLight + GNN | 0.938 AUROC |
| BBB_Martins | MiniMol | 0.924 AUROC |
| PPBR_AZ | Gradient Boost | 7.440 MAE |
| VDss_Lombardo | MapLight + GNN | 0.713 Spearman |
| CYP2C9_Veith | MapLight + GNN | 0.859 AUPRC |
| CYP2D6_Veith | MapLight + GNN | 0.790 AUPRC |
| CYP3A4_Veith | MapLight + GNN | 0.916 AUPRC |
| CYP2C9_Substrate | MiniMol | 0.474 AUPRC |
| CYP2D6_Substrate | ContextPred | 0.736 AUPRC |
| CYP3A4_Substrate | CFA | 0.667 AUROC |
| Half_Life_Obach | CFA | 0.576 Spearman |
| Clearance_Hepatocyte_AZ | CFA | 0.536 Spearman |
| Clearance_Microsome_AZ | MapLight + GNN | 0.630 Spearman |
| LD50_Zhu | BaseBoosting KyQVZ6b2 | 0.552 MAE |
| hERG | MapLight + GNN | 0.880 AUROC |
| AMES | ZairaChem | 0.871 AUROC |
| DILI | MiniMol | 0.956 AUROC |

MapLight+GNN holds the most #1 positions (7), followed by MiniMol (6) and CFA (3).