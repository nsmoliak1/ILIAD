# Table 2 — ablations, Basic-linear and lasso regression against ILIAD-linear

Every row fits the same linear model, so the rows differ only in their descriptors.

| Row | Descriptors | Built from |
|---|---|---|
| ILIAD-linear | 30 | the paper's runs, in `../../results/` |
| Without iteration | 21 | one LLM call carrying the explore prompt package |
| Without iteration or prompt package | 28 | one call carrying a plain prompt and the descriptor names |
| Basic-linear | 31 | BasicML's fixed 31 descriptors, on every endpoint |
| Lasso regression, validation-tuned | 129 | one lasso path per endpoint, best set by cross-validated score |
| Lasso regression, test-tuned | 54 | the same path, best set by test score |

The test-tuned row selects its descriptors on the test set. That row is an upper reference for algorithmic
selection, not a comparable model.

## Files

| File | Holds |
|---|---|
| `summary.csv` | the six rows as printed |
| `per_endpoint.csv` | every row's score and rank on each of the 21 endpoints |
| `basic_linear_scores.csv`, `basic_linear_descriptors.ndjson` | Basic-linear's scores, and its fixed hypothesis |
| `lasso_scores.csv`, `lasso_descriptor_sets/<endpoint>.json` | both lasso rows' scores, and the descriptors each row selected |
| `runs/` | the two ablation arms' runs |

`analysis/rank_statistics.py` recomputes the mean rank, the rank of 18 and the Holm p value from
`per_endpoint.csv`. `analysis/README.md` states the ranking rules.

## The two ablation arms' runs

`runs/without_iteration/` holds 22 runs and `runs/without_iteration_or_prompt_package/` holds 21, one
folder per endpoint, in the layout of `../../results/`. Both arms rank over the same 21 endpoints as the
rest of the table; the extra run is bioavailability, which the table leaves out.

Each arm replaces ILIAD's four LLM calls with one, so each run holds one explore iteration and one submit
iteration. The bare arm's prompt package is a single `prompt.txt`, the plain prompt that defines that arm.
`3_submit/val_select.json` records which hypothesis the submit rule chose, and the ranking behind the
choice. The released `main.py` runs the four-call loop only, so `main.py` does not reproduce either arm.
