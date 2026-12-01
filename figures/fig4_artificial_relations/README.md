# Fig. 4 — ILIAD's interpretation of artificial relations on the ADMET benchmark

On each of the 21 endpoints an artificial relation is introduced between one functional group and the
endpoint: the measured values of the molecules carrying the group are raised or lowered, against the
group's own association with those values. ILIAD then runs on the altered data with no change to its
prompts. The test has a known answer, so identifying the group in the direction given is the result.

| File | What it holds | Panels |
|---|---|---|
| `endpoints_identification.csv` | per endpoint: the group, the direction imposed, whether ILIAD identified it, the property named, its tier and stated direction | b |
| `endpoints_recovery.csv` | per endpoint: the share of the introduced relation recovered, with the control, the verdict and its basis, and the descriptors carrying it | b |
| `panel_a_half_life_property_table.md` | the 13 properties ILIAD reported for half-life, in three tiers, with the direction of each | a |

## The runs

The 21 runs on the altered data are not included here. They are available from the corresponding authors
on request. Fig. 4a is the run `half_life_obach_SYNTHETIC_STRONG_run1` of the batch `plant_batch_v3_1010`,
whose submitted property table holds the 13 properties.

## Reading the recovery columns

ILIAD-linear is fitted twice to a submitted hypothesis, once to the altered values and once to the
unaltered ones, over a shared five-fold split, each molecule predicted by the fold that excludes it.

- `share_reproduced_P` — the share of the introduced change recovered with the hypothesis submitted on the
  altered data.
- `share_reproduced_G` — the same for the hypothesis submitted on the unaltered data. This is the control:
  where the unaltered hypothesis also recovers the change, recovery does not show that ILIAD identified
  the relation.
- `r2_count_cv_*` — the share of the variance in the group's count that each hypothesis's descriptors
  explain, cross-validated over the folds of the fit.
- `verdict`, `verdict_basis` — whether the relation counts as identified, and on what ground. For
  Lipophilicity AZ and VDss Lombardo the group is not named in the written output, and identification
  rests on the recovery threshold with its control instead.
