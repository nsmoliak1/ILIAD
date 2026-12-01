# Fig. 3 — predicted changes on matched molecular pairs for oral toxicity

A matched molecular pair is two molecules that differ by one substitution. A predicted direction is
correct when the predicted change shares the sign of the measured change.

| File | What it holds | Panels |
|---|---|---|
| `scored_pairs.csv` | all 41,898 pairs: the substitution, the measured change, each model's predicted change, and whether matched-pair analysis predicts a direction | a |
| `direction_pairs.csv` | all 41,898 pairs, 28 columns: the substitution, the measured change, the predicted change and whether its direction is correct for each of three arms (ILIAD-linear, ILIAD-Boost, Basic-linear), the matched-pair analysis lookup columns, the rule's pool size and median, and the fold of each molecule | the direction percentages in the Results text |
| `panel_a_nine_pairs.csv` | the nine pairs drawn, each with the property carrying the largest term in the direction of the predicted change | a, key |
| `iliad_linear_hypothesis.csv` | the 61 descriptors of the submitted hypothesis, each with its fitted coefficient per fold | b |

`direction_pairs.csv` is the input to `analysis/pair_direction.py` and backs the direction percentages that
the Results text quotes. `scored_pairs.csv` backs panel a. The two files carry different arms.
`direction_pairs.csv` holds ILIAD-linear, ILIAD-Boost and Basic-linear. `scored_pairs.csv` holds
ILIAD-linear, a lasso linear model and a one-descriptor floor, and the paper does not print the last two.

Panel b allocates one pair's predicted change over the properties of ILIAD's interpretation. The
coefficients are in `iliad_linear_hypothesis.csv`; the property each descriptor is listed under is in the
submitted card of the run itself, `../../results/ld50_zhu/submission/card.ndjson`. The `run_id` column
names that run in the research layout it was taken from.

## No structures

The molecules are Polishchuk et al.'s oral-toxicity dataset and are not included. The `a`, `b` and `family`
columns hold ids of the form `q00000`. These are not that dataset's keys. They are assigned by position,
over the structures sorted by standardised SMILES, in this project's own standardisation of the dataset,
which includes a nitro repair that `analysis/pair_mining.py` does not carry. The two molecules of a pair
therefore cannot be joined back to their structures from these files alone. `pair_id` joins the two ids.

The files do support the substitution that distinguishes a pair, given as a SMIRKS transformation in the
`substitution`, `rule_t` and `transformation` columns, and every per-pair quantity: the measured change,
each model's predicted change, the rule's pool size and median, and the folds. The SMIRKS state the
substitution, not either molecule.

## Columns worth knowing

- `measured_change` — the measured value of `b` minus that of `a`.
- `pred_change_iliad_linear`, `pred_change_lasso_linear`, `pred_change_floor_one_descriptor` — each model's
  predicted change for the pair, with its per-molecule predictions in the `_a` and `_b` columns.
- `correct_*` — whether that model's predicted direction is correct.
- `lookup_direction`, `lookup_correct` — matched-pair analysis's predicted direction, where the measured
  pairs supply one. The analysis predicts a direction only where at least six measured pairs carry the
  substitution and the median change of those pairs is not zero. A pair that meets both conditions is
  covered; 7,975 pairs are covered and 33,923 are not. `lookup_direction` holds `+1` or `-1` for a
  covered pair, the string `no_rule` for 33,915 pairs with fewer than six measured pairs, and `0` for 8
  pairs that reach six but have a median of exactly zero. Those 8 predict no direction and belong to the
  uncovered slice.
- `n_pool_pairs` — how many measured pairs carry the substitution, which is what that threshold applies to.
- `fold_a`, `fold_b`, `n_fits_saw_a`, `n_fits_saw_b` — the cross-validation fold of each molecule and how
  many fitted models saw it. Every molecule is unseen by the models that predict it.

## The nine pairs

The nine were chosen to draw clearly, so the share of correct directions among them is higher than across
all 41,898. `pid` in `panel_a_nine_pairs.csv` matches `pair_id` in `scored_pairs.csv`.
