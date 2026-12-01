"""Pipeline settings: dataset, paths, descriptor cache, threads and logging.

DATASET is one of the 22 TDC ADMET benchmark keys:

    Regression                          Metric
    caco2_wang                          MAE
    lipophilicity_astrazeneca           MAE
    solubility_aqsoldb                  MAE
    ppbr_az                             MAE
    ld50_zhu                            MAE
    vdss_lombardo                       Spearman
    half_life_obach                     Spearman
    clearance_hepatocyte_az             Spearman
    clearance_microsome_az              Spearman

    Classification                      Metric
    ames                                AUROC
    bbb_martins                         AUROC
    bioavailability_ma                  AUROC
    hia_hou                             AUROC
    pgp_broccatelli                     AUROC
    herg                                AUROC
    dili                                AUROC
    cyp3a4_substrate_carbonmangels      AUROC
    cyp2c9_veith                        AUPRC
    cyp2d6_veith                        AUPRC
    cyp3a4_veith                        AUPRC
    cyp2c9_substrate_carbonmangels      AUPRC
    cyp2d6_substrate_carbonmangels      AUPRC
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent

DATASET = "caco2_wang"          # the dataset to run; keys listed above

DATA_DIR = ROOT / "data"        # TDC benchmark data, downloaded by setup_data.py
RUNS_DIR = ROOT / "runs"        # one folder per run
RESULTS_DIR = ROOT / "results"  # the runs reported in the paper
CACHE_DIR = ROOT / "cache"      #! descriptor cache; None -> every descriptor recomputed on every run
THREADS = None                  # BLAS thread limit; None leaves the library default
LOG_LEVEL = "INFO"              # DEBUG, INFO, WARNING
