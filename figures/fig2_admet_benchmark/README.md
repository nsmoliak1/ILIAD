# Fig. 2 — ILIAD-linear and ILIAD-Boost on the TDC ADMET benchmark

Each ILIAD model is ranked alone among the 17 generalist methods, which are those entered on at least 21
of the leaderboard's 22 endpoints.

| File | What it holds | Panels |
|---|---|---|
| `iliad_scores.csv` | both ILIAD models' test score, standard deviation and descriptor count per endpoint | a, b, c, d |
| `tdc_leaderboard_snapshot_2026-06-23.md` | every public submission on the 22 endpoints, as published | a, b, c, d |
| `comparator_parameter_ranges.csv` | BasicML and MiniMol parameter ranges per endpoint | b |
| `rank_tests.csv` | each generalist's mean rank, and the Holm-corrected Wilcoxon p against each ILIAD model | c |

## Where the scores come from

`run_batch` in `iliad_scores.csv` names the run each score is taken from:

- `main` — the first paper batch, 21 endpoints. The runs are in `../../results/<endpoint>/`.
- `fill` — the second paper batch, bioavailability only, because the first batch holds no bioavailability
  run. That run is also in `../../results/bioavailability_ma/`.

ILIAD-linear is the submitted hypothesis fitted with the linear model. ILIAD-Boost is the same hypothesis
fitted with CatBoost on the full training and validation data.

## Reading the ranks

Mean rank in `rank_tests.csv` is over 21 endpoints, leaving out bioavailability, and over 20 for CFA,
DeepMol and MiniMol, which did not enter Pgp Broccatelli. `p_holm_vs_iliad_linear` and
`p_holm_vs_iliad_boost` are two-sided Wilcoxon signed-rank tests on the per-endpoint ranks, Holm-corrected
over the 17 methods.

The leaderboard snapshot was retrieved on 23 June 2026 and holds only public submissions. MiniMol's scores
are contested for test-set leakage, and bioavailability is affected by an upstream data fault; the paper's
Methods and the snapshot's own notes give both.
