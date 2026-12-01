# analysis

Code that reproduces three printed results: the numeric columns of Table 2, the descriptor sets of Table 2's
two lasso rows, and the direction percentages of the property-based design result. Figure-drawing code is
not here.

Scope: the 22 TDC ADMET endpoints and the oral-toxicity matched-pair result. The paper's other tasks, its
Extended Data tables and its Supplementary tables are not covered here.

## Tools

Run each command from the repository root. `--help` gives every option.

| File | Reproduces | Command |
|---|---|---|
| `rank_statistics.py` | Table 2: the mean rank, the rank of 18 and the Holm p value, for all six rows | `python analysis/rank_statistics.py --descriptors figures/table2_ablations/summary.csv` |
| `pair_direction.py` | the direction percentages of Fig. 3 and of the Results text | `python analysis/pair_direction.py --draws 2000 --seed 0` |
| `pair_mining.py` | mines matched molecular pairs from a structure file the reader supplies | `python analysis/pair_mining.py --input <csv> --out-dir <dir>` |
| `lasso_selection.py` | the descriptor set of each of Table 2's two lasso rows, per endpoint | `python analysis/lasso_selection.py --endpoints caco2_wang` |

`rank_statistics.py` computes three of Table 2's four columns; it echoes the median-descriptor column from
the `--descriptors` file.

## How Table 2 is ranked

- Each arm is ranked alone among the 17 generalist methods, which are the methods entered on at least 21
  of the 22 boards.
- A rank is 1 plus the number of entries strictly better, so tied scores take the best rank.
- The mean rank is over 21 endpoints. Bioavailability is left out, because the published board's ranks 5
  to 20 for bioavailability duplicate another endpoint's.
- On Pgp Broccatelli only 14 of the 17 methods entered, so an arm is ranked among 14 methods there. CFA,
  DeepMol (AutoML) and MiniMol each take a mean over 20 endpoints.
- The rank of 18 is the arm's position once the arm joins the 17 methods. On an exact tie the arm takes
  the better position: Basic-linear's rank of 12 rests on a tie with GCN, each at 266/21.
- The p value is a two-sided Wilcoxon signed-rank test on the per-endpoint joint ranks, Holm-corrected
  over the five comparisons against ILIAD-linear.

**Ties.** The rank differences carry tied absolute values, and scipy documents `method="exact"` as not
exact under ties: it rounds conservatively. A tie-aware permutation test gives about 0.0785 after Holm
correction where this tool gives 0.084, and scipy's normal approximation gives 0.083. No row crosses
p = 0.05 under any of the three. The pinned version is `scipy==1.17.1`.

## How the lasso descriptors are selected

- The pool is the 482 descriptors in `data/lasso_pool.json`, one pool for every endpoint.
- The lasso path is fitted on all of `train_val`, over 100 penalties log-spaced from the smallest penalty
  that selects nothing down to one thousandth of it. The design matrix is the GLM's own: missing
  indicators, median imputation, z-scoring. The target is on the scale the GLM is fitted on, so a log10 or
  logit endpoint selects on its transformed target. A classification endpoint uses an L1 logistic
  regression at each penalty in place of the lasso, which penalises the intercept where the lasso does
  not.
- A descriptor counts as selected when its own column or its missing indicator is non-zero.
- Each distinct non-empty set is then refitted as ILIAD's unpenalised GLM on the same five stratified
  folds a submission uses, and its five fold models are scored on the test set by `submission.py`'s own
  call to TDC's evaluator. The leaderboard compliance checks are not run, since this is not a submission.
- The validation-tuned row is the set with the best mean validation score; the test-tuned row is the set
  with the best TDC test score. A tie goes to the stronger penalty. The test-tuned row is reported as an
  upper bound a leaderboard entry could not claim, since choosing on the test set is not a protocol. The
  validation-tuned row is not out-of-sample either: the path is fitted on all of `train_val`, so the
  validation rows shaped the descriptor set that is then scored on them.
- One endpoint at a time. The tool writes `<endpoint>.json`, in the shape of the files in
  `figures/table2_ablations/lasso_descriptor_sets/`.

## How the pairs are scored

- A direction is correct when the predicted change shares the sign of the measured change.
- Matched-pair analysis predicts a direction only where its rule rests on at least 6 other pairs and the
  rule's median change is finite and not zero, so that analysis is scored on that slice alone.
- Each percentage carries a 95% percentile interval from 2,000 bootstrap draws. A draw resamples
  substitution transformations, not single pairs, so the pairs sharing one transformation stay together.
- A bound moves with the seed by up to 0.35 percentage points, so a bound may differ from the paper's in
  the last digit. Each percentage is exact.

## Data

- `data/tdc_admet_leaderboard.csv` is the published TDC ADMET leaderboard, retrieved 23 June 2026: 439
  rows, public submissions only. The source is TDC (https://tdcommons.ai).
- `data/lasso_pool.json` is the 482-descriptor pool the lasso selects from. The pool is given as a list
  rather than read from the descriptor registry, because the registry holds 568 names: it registers each
  ErG pharmacophore pair under both orderings, so `ErG_Ac_D_far` and `ErG_D_Ac_far` name one quantity, and
  84 of the names are second names for a pool member. The remaining two, `MW` and `Lipinski`, are outside
  the pool. Reading the registry would give the lasso 84 duplicate columns and change every set it selects.
- The ADMET datasets come from the TDC API; `python setup_data.py` fetches them.
- The oral-toxicity dataset behind the matched-pair result is Polishchuk et al.'s, available from that
  publication and not included here. The paper mines its pairs on that work's 7,205 measured molecules, of
  which this project's own toxicity data holds 98.8%, so mining on TDC's `LD50_Zhu` alone does not
  reproduce the paper's 41,898 pairs exactly.
- No structures are included. In `figures/fig3_matched_pairs_oral_toxicity/direction_pairs.csv` the
  molecule ids are positional within this project's own standardisation, not the source dataset's keys, so
  a pair cannot be joined back to its two structures from these files. A substitution is given as a SMIRKS
  transformation, which names the change and not either molecule.

## Installation

Every tool here needs the package installed, which the root README's Installation step does:
`pip install --no-deps -e .`. `pair_mining.py` alone needs mmpdb as well: `pip install -e ".[analysis]"`.
No tool needs a package the project does not already require.

`lasso_selection.py` computes every one of the 482 pool descriptors, so a descriptor cache left by
`main.py` does not warm it: that cache holds the descriptors the cards used. The first run on an endpoint
therefore computes the whole pool, which takes minutes on a large endpoint, and later runs read `cache/`.
Do not run it on an endpoint while `main.py` is running on the same endpoint, since each process rewrites
that endpoint's cache file from its own copy and the entries the other added are lost.

## Not included

- Figure-drawing code.
- The fitted models behind the per-pair predictions. `python main.py reproduce` rebuilds a run's models
  from its submitted card in `results/`.
