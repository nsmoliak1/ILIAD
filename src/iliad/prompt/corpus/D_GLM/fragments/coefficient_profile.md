# `coefficient_profile`

Per hypothesis: the weight fitted to each descriptor in `descriptors[]`, averaged across splits, with that weight's spread across splits.

One fit per split; split count = length of `model_card.val_<metric>.splits[]`. Each fit trains on four-fifths of `train_val` (`chemistry_prior.occupancy_by_Y_bin` summed), every descriptor standardised to mean 0, sd 1 over that split's training rows.

| Field | Shape | Meaning |
|---|---|---|
| `batch` | scalar | phase that authored that hypothesis; present only where hypotheses from more than one batch are shown |
| `intercept` | scalar | mean across splits of the fitted constant - model output with every descriptor at that descriptor's training mean |
| `descriptors[].descriptor` | per descriptor | name or grammar expression as written in `descriptors[]` |
| `descriptors[].beta_std` | per descriptor | mean across splits of the fitted coefficient - change in model output per 1 sd of that descriptor, other descriptors held fixed |
| `descriptors[].se` | per descriptor | sd across splits of the per-split coefficients - an empirical spread, not an analytic standard error; `beta_std / se` is dimensionless |

Units of `intercept`, `beta_std`, `se`: target units on a regression target; log-odds on a two-class target.

- `beta_std` carries no bound.
- Descriptors carrying overlapping information raise each other's `se`.
- `hypothesis_id` (with `batch` where present) joins that hypothesis's `model_card` and `hypothesis_card`.

Null: `beta_std` and `se` null - no split fitted a coefficient for that descriptor.
