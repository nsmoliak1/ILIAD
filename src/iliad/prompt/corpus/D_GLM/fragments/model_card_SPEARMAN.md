# `model_card` - Spearman target

`val_Spearman` carries `mean`, `sd` and `splits[]` - `mean` and `sd` are the average and spread across splits.

| Field | Shape | Meaning |
|---|---|---|
| `batch` | scalar | phase that authored that hypothesis; present only where hypotheses from more than one batch are shown |
| `val_Spearman.splits[i]` | per split | Spearman correlation on the val fold of split `i` |
| `error_by_target_quantile.mae[b]` | per Y-bin | mean absolute error over molecules in Y-bin `b` |
| `error_by_target_quantile.signed_residual[b]` | per Y-bin | mean `y_true - y_pred` over molecules in Y-bin `b`. Positive = under-prediction (true above predicted); negative = over-prediction |
| `descriptors_with_nan` | array | descriptors that evaluated to NaN on some molecules |
| `unknown_descriptors` | array | descriptor names in the hypothesis absent from the registry - no feature column was built for those names |


`error_by_target_quantile` is indexed across `bin_edges` - target-quantile Y-bins, equipopulated.

- Split index `i` names the same `train_val` partition for every hypothesis present. `A.splits[i] - B.splits[i]` is the paired difference within partition `i`.
- Headline `val_Spearman` ranks; per-bin absolute error and per-bin rank contribution can diverge.
- Bias of constant sign preserves rank order; sign flip across the range distorts rank order.
