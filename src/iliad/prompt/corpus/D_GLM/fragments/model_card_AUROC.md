# `model_card` - AUROC target

`val_AUROC` carries `mean`, `sd` and `splits[]` - `mean` and `sd` are the average and spread across splits.

| Field | Shape | Meaning |
|---|---|---|
| `batch` | scalar | phase that authored that hypothesis; present only where hypotheses from more than one batch are shown |
| `val_AUROC.splits[i]` | per split | AUROC on the val fold of split `i` |
| `descriptors_with_nan` | array | descriptors that evaluated to NaN on some molecules |
| `unknown_descriptors` | array | descriptor names in the hypothesis absent from the registry - no feature column was built for those names |


- Split index `i` names the same `train_val` partition for every hypothesis present. `A.splits[i] - B.splits[i]` is the paired difference within partition `i`.
