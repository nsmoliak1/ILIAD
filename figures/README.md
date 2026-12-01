# figures

The data behind the display items of the paper, one folder per item. Figure-drawing code is not included.

| Folder | Display item |
|---|---|
| `fig2_admet_benchmark/` | Fig. 2, performance of ILIAD-linear and ILIAD-Boost on the TDC ADMET benchmark |
| `fig3_matched_pairs_oral_toxicity/` | Fig. 3, ILIAD-linear's predicted changes on matched molecular pairs for oral toxicity |
| `fig4_artificial_relations/` | Fig. 4, ILIAD's interpretation of artificial relations on the ADMET benchmark |
| `table2_ablations/` | Table 2, ablations, Basic-linear and lasso regression against ILIAD-linear |

Fig. 1 is a schematic of the architecture and rests on no data.

The ILIAD runs these items draw on are in `../results/`, one folder per endpoint. Table 2's two ablation
arms carry their own runs, in `table2_ablations/runs/`.

## Scope

This folder covers the 22 TDC ADMET benchmark endpoints. The paper's tasks beyond that benchmark, its
Extended Data tables and its Supplementary tables are not included; the code and data for the other tasks
are available from the corresponding authors on request.

## Molecular structures

No molecular structures are included. The ADMET benchmark datasets are available through the TDC API
(https://tdcommons.ai). The oral-toxicity dataset behind Fig. 3 is Polishchuk et al.'s and is available
from that publication. The Fig. 3 files do not use that dataset's identifiers. They number the molecules
(`q00000` and so on) by position, over the structures sorted by their standardised SMILES in this
project's own standardisation of the dataset, which includes a nitro repair that `analysis/pair_mining.py`
does not carry. A reader therefore cannot join the structures back from these files alone. See the Fig. 3
README for what the files do support.

## Reading the numbers

Every test score is the mean over the five models of a submitted hypothesis, in the endpoint's benchmark
metric. Each folder's README states which file feeds which panel and where the file came from.
