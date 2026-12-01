
**dataset_name**: Caco-2 (Cell Effective Permeability)
**dataset_code**: caco2_wang
**train_val_size**: 728
**target**: caco2_permeability
**task**: Regression
**unit**: cm/s
**range**: [-7.76, -3.51]
**target_metric**: decrease_MAE
**dataset_description**: The human colon epithelial cancer cell line, Caco-2, is used as an in vitro model to simulate the human intestinal tissue. The experimental result on the rate of drug passing through the Caco-2 cells can approximate the rate at which the drug permeates through the human intestinal tissue.
**task_description**: Regression. Given a drug SMILES string, predict the Caco-2 cell effective permeability.
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: HIA (Human Intestinal Absorption)
**dataset_code**: hia_hou
**train_val_size**: 461
**target**: HIA_class
**task**: Binary
**unit**: %
**range**: [0, 1]
**target_metric**: increase_AUROC
**dataset_description**: When a drug is orally administered, it needs to be absorbed from the human gastrointestinal system into the bloodstream of the human body. This ability of absorption is called human intestinal absorption (HIA) and it is crucial for a drug to be delivered to the target.
**task_description**: Binary classification. Given a drug SMILES string, predict the activity of HIA. (absorbed = 1; not absorbed = 0)
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: Pgp (P-glycoprotein) Inhibition
**dataset_code**: pgp_broccatelli
**train_val_size**: 973
**target**: Pgp_inhibition_class
**task**: Binary
**unit**: %
**range**: [0, 1]
**target_metric**: increase_AUROC
**dataset_description**: P-glycoprotein (Pgp) is an ABC transporter protein involved in intestinal absorption, drug metabolism, and brain penetration, and its inhibition can seriously alter a drug's bioavailability and safety. In addition, inhibitors of Pgp can be used to overcome multidrug resistance.
**task_description**: Binary classification. Given a drug SMILES string, predict the activity of Pgp inhibition. (inhibitor = 1; non-inhibitor = 0)
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: Bioavailability
**dataset_code**: bioavailability_ma
**train_val_size**: 512
**target**: bioavailability_class
**task**: Binary
**unit**: %
**range**: [0, 1]
**target_metric**: increase_AUROC
**dataset_description**: Oral bioavailability is defined as "the rate and extent to which the active ingredient or active moiety is absorbed from a drug product and becomes available at the site of action".
**task_description**: Binary classification. Given a drug SMILES string, predict the activity of bioavailability. (bioavailable = 1; not bioavailable = 0)
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: Lipophilicity (AstraZeneca)
**dataset_code**: lipophilicity_astrazeneca
**train_val_size**: 3360
**target**: lipophilicity
**task**: Regression
**unit**: log-ratio
**range**: [-1.5, 4.5]
**target_metric**: decrease_MAE
**dataset_description**: Lipophilicity measures the ability of a drug to dissolve in a lipid (e.g. fats, oils) environment. High lipophilicity often leads to high rate of metabolism, poor solubility, high turn-over, and low absorption. From MoleculeNet.
**task_description**: Regression. Given a drug SMILES string, predict the activity of lipophilicity.
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: Solubility (AqSolDB)
**dataset_code**: solubility_aqsoldb
**train_val_size**: 7985
**target**: aqueous_solubility
**task**: Regression
**unit**: log mol/L
**range**: [-12.06, 1.968]
**target_metric**: decrease_MAE
**dataset_description**: Aqueous solubility measures a drug's ability to dissolve in water. Poor water solubility could lead to slow drug absorptions, inadequate bioavailability and even induce toxicity. More than 40% of new chemical entities are not soluble.
**task_description**: Regression. Given a drug SMILES string, predict the activity of solubility.
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: BBB (Blood-Brain Barrier)
**dataset_code**: bbb_martins
**train_val_size**: 1624
**target**: BBB_class
**task**: Binary
**unit**: %
**range**: [0, 1]
**target_metric**: increase_AUROC
**dataset_description**: As a membrane separating circulating blood and brain extracellular fluid, the blood-brain barrier (BBB) is the protection layer that blocks most foreign drugs. Thus the ability of a drug to penetrate the barrier to deliver to the site of action forms a crucial challenge in development of drugs for central nervous system From MoleculeNet.
**task_description**: Binary classification. Given a drug SMILES string, predict the activity of BBB. (penetrates BBB = 1; does not penetrate = 0)
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: PPBR (Plasma Protein Binding Rate, AstraZeneca)
**dataset_code**: ppbr_az
**train_val_size**: 2231
**target**: PPBR
**task**: Regression
**unit**: %
**range**: [10.09, 99.95]
**target_metric**: decrease_MAE
**dataset_description**: The human plasma protein binding rate (PPBR) is expressed as the percentage of a drug bound to plasma proteins in the blood. This rate strongly affect a drug's efficiency of delivery. The less bound a drug is, the more efficiently it can traverse and diffuse to the site of actions. From a ChEMBL assay deposited by AstraZeneca.
**task_description**: Regression. Given a drug SMILES string, predict the rate of PPBR.
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: VDss (Volume of Distribution at Steady State)
**dataset_code**: vdss_lombardo
**train_val_size**: 904
**target**: VDss
**task**: Regression
**unit**: L/kg
**range**: [0.01, 700.0]
**target_metric**: increase_SPEARMAN
**dataset_description**: The volume of distribution at steady state (VDss) measures the degree of a drug's concentration in body tissue compared to concentration in blood. Higher VD indicates a higher distribution in the tissue and usually indicates the drug with high lipid solubility, low plasma protein binding rate.
**task_description**: Regression. Given a drug SMILES string, predict the volume of distribution.
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: CYP P450 2D6 Inhibition
**dataset_code**: cyp2d6_veith
**train_val_size**: 10504
**target**: CYP2D6_class
**task**: Binary
**unit**: %
**range**: [0, 1]
**target_metric**: increase_AUPRC
**dataset_description**: The CYP P450 genes are involved in the formation and breakdown (metabolism) of various molecules and chemicals within cells. Specifically, CYP2D6 is primarily expressed in the liver. It is also highly expressed in areas of the central nervous system, including the substantia nigra.
**task_description**: Binary Classification. Given a drug SMILES string, predict CYP2D6 inhibition. (inhibitor = 1; non-inhibitor = 0)
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: CYP P450 3A4 Inhibition
**dataset_code**: cyp3a4_veith
**train_val_size**: 9861
**target**: CYP3A4_inhibition_class
**task**: Binary
**unit**: %
**range**: [0, 1]
**target_metric**: increase_AUPRC
**dataset_description**: The CYP P450 genes are involved in the formation and breakdown (metabolism) of various molecules and chemicals within cells. Specifically, CYP3A4 is an important enzyme in the body, mainly found in the liver and in the intestine. It oxidizes small foreign organic molecules (xenobiotics), such as toxins or drugs, so that they can be removed from the body.
**task_description**: Binary Classification. Given a drug SMILES string, predict CYP3A4 inhibition. (inhibitor = 1; non-inhibitor = 0)
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: CYP P450 2C9 Inhibition
**dataset_code**: cyp2c9_veith
**train_val_size**: 9673
**target**: CYP2C9_class
**task**: Binary
**unit**: %
**range**: [0, 1]
**target_metric**: increase_AUPRC
**dataset_description**: The CYP P450 genes are involved in the formation and breakdown (metabolism) of various molecules and chemicals within cells. Specifically, the CYP P450 2C9 plays a major role in the oxidation of both xenobiotic and endogenous compounds.
**task_description**: Binary Classification. Given a drug SMILES string, predict CYP2C9 inhibition. (inhibitor = 1; non-inhibitor = 0)
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: CYP2C9 Substrate
**dataset_code**: cyp2c9_substrate_carbonmangels
**train_val_size**: 534
**target**: CYP2C9_substrate_class
**task**: Binary
**unit**: %
**range**: [0, 1]
**target_metric**: increase_AUPRC
**dataset_description**: CYP P450 2C9 plays a major role in the oxidation of both xenobiotic and endogenous compounds. Substrates are drugs that are metabolized by the enzyme. TDC used a dataset from [1], which merged information on substrates and nonsubstrates from six publications.
**task_description**: Binary Classification. Given a drug SMILES string, predict if it is a substrate to the enzyme. (substrate = 1; non-substrate = 0)
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: CYP2D6 Substrate
**dataset_code**: cyp2d6_substrate_carbonmangels
**train_val_size**: 532
**target**: CYP2D6_substrate_class
**task**: Binary
**unit**: %
**range**: [0, 1]
**target_metric**: increase_AUPRC
**dataset_description**: CYP2D6 is primarily expressed in the liver. It is also highly expressed in areas of the central nervous system, including the substantia nigra. TDC used a dataset from [1], which merged information on substrates and nonsubstrates from six publications.
**task_description**: Binary Classification. Given a drug SMILES string, predict if it is a substrate to the enzyme. (substrate = 1; non-substrate = 0)
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: CYP3A4 Substrate
**dataset_code**: cyp3a4_substrate_carbonmangels
**train_val_size**: 535
**target**: CYP3A4_substrate_class
**task**: Binary
**unit**: %
**range**: [0, 1]
**target_metric**: increase_AUROC
**dataset_description**: CYP3A4 is an important enzyme in the body, mainly found in the liver and in the intestine. It oxidizes small foreign organic molecules (xenobiotics), such as toxins or drugs, so that they can be removed from the body. TDC used a dataset from [1], which merged information on substrates and nonsubstrates from six publications.
**task_description**: Binary Classification. Given a drug SMILES string, predict if it is a substrate to the enzyme. (substrate = 1; non-substrate = 0)
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: Half Life
**dataset_code**: half_life_obach
**train_val_size**: 532
**target**: half_life
**task**: Regression
**unit**: hr
**range**: [0.065, 1200.0]
**target_metric**: increase_SPEARMAN
**dataset_description**: Half life of a drug is the duration for the concentration of the drug in the body to be reduced by half. It measures the duration of actions of a drug.
**task_description**: Regression. Given a drug SMILES string, predict the half life duration.
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: LD50 Acute Toxicity (Zhu)
**dataset_code**: ld50_zhu
**train_val_size**: 5907
**target**: LD50
**task**: Regression
**unit**: log(1/(mol/kg))
**range**: [-0.343, 7.1]
**target_metric**: decrease_MAE
**dataset_description**: Acute toxicity LD50 measures the most conservative dose that can lead to lethal adverse effects. The higher the dose, the more lethal of a drug. This dataset is curated from the literature by Zhu et al. and provides oral rat LD50 values.
**task_description**: Regression. Given a drug SMILES string, predict the acute toxicity LD50 value in log(mol/kg).
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---

**dataset_name**: Clearance, Hepatocyte (AstraZeneca)
**dataset_code**: clearance_hepatocyte_az
**train_val_size**: 970
**target**: hepatocyte_clearance
**task**: Regression
**unit**: uL.min-1.(10^6 cells)-1
**range**: [3.0, 150.0]
**target_metric**: increase_SPEARMAN
**dataset_description**: Drug clearance is defined as the volume of plasma cleared of a drug over a specified time period and it measures the rate at which the active drug is removed from the body. This is a dataset curated from ChEMBL database containing experimental results on intrinsic clearance, deposited from AstraZeneca. It contains clearance measures from two experiments types, hepatocyte and microsomes. As many studies [2] have shown various clearance outcomes given these two different types, we separate them.
**task_description**: Regression. Given a drug SMILES string, predict the activity of clearance.
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.


---


**dataset_name**: Clearance, Microsome (AstraZeneca)
**dataset_code**: clearance_microsome_az
**train_val_size**: 881
**target**: microsome_clearance
**task**: Regression
**unit**: mL.min-1.g-1
**range**: [3.0, 150.0]
**target_metric**: increase_SPEARMAN
**dataset_description**: Drug clearance is defined as the volume of plasma cleared of a drug over a specified time period and it measures the rate at which the active drug is removed from the body. This is a dataset curated from ChEMBL database containing experimental results on intrinsic clearance, deposited from AstraZeneca. It contains clearance measures from two experiments types, hepatocyte and microsomes. As many studies [2] have shown various clearance outcomes given these two different types, we separate them.
**task_description**: Regression. Given a drug SMILES string, predict the activity of clearance.
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: AMES Mutagenicity
**dataset_code**: ames
**train_val_size**: 5821
**target**: AMES_class
**task**: Binary
**unit**:
**range**: [0, 1]
**target_metric**: increase_AUROC
**dataset_description**: Mutagenicity means the ability of a drug to induce genetic alterations. Drugs that can cause damage to the DNA can result in cell death or other severe adverse effects. Nowadays, the most widely used assay for testing the mutagenicity of compounds is the Ames experiment which was invented by a professor named Ames. The Ames test is a short term bacterial reverse mutation assay detecting a large number of compounds which can induce genetic damage and frameshift mutations. The dataset is aggregated from four papers.
**task_description**: Binary Classification. Given a drug SMILES string, predict whether it is mutagenic (mutagenic = 1; non-mutagenic = 0).
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: DILI (Drug Induced Liver Injury)
**dataset_code**: dili
**train_val_size**: 379
**target**: DILI_class
**task**: Binary
**unit**:
**range**: [0, 1]
**target_metric**: increase_AUROC
**dataset_description**: Drug-induced liver injury (DILI) is fatal liver disease caused by drugs and it has been the single most frequent cause of safety-related drug marketing withdrawals for the past 50 years (e.g. iproniazid, ticrynafen, benoxaprofen). This dataset is aggregated from U.S. FDA's National Center for Toxicological Research.
**task_description**: Binary Classification. Given a drug SMILES string, predict whether it can cause liver injury (hepatotoxic = 1; non-hepatotoxic = 0).
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---


**dataset_name**: hERG Blockers
**dataset_code**: herg
**train_val_size**: 523
**target**: hERG_class
**task**: Binary
**unit**:
**range**: [0, 1]
**target_metric**: increase_AUROC
**dataset_description**: Human ether-à-go-go related gene (hERG) is crucial for the coordination of the heart's beating. Thus, if a drug blocks the hERG, it could lead to severe adverse effects. Therefore, reliable prediction of hERG liability in the early stages of drug design is quite important to reduce the risk of cardiotoxicity-related attritions in the later development stages.
**task_description**: Binary Classification. Given a drug SMILES string, predict whether it blocks the hERG channel (blocker = 1; non-blocker = 0).
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

---
