# `chemistry_prior`

Chemistry on unified `train_val`.

| Field | Shape | Meaning |
|---|---|---|
| `bin_edges` | array | Y-axis. Regression: target-quantile bin edges, edge-delimited; `bin_edges[0] == bin_edges[1]` marks point mass at that target value, peeled into bin 0, remaining bins quantiling the rest of the range. Classification: class labels `[0, 1]`, one bin per class, not edge-delimited |
| `unit` | scalar | labels `bin_edges`, not `count_by_Y_bin` values |
| `occupancy_by_Y_bin[b]` | per Y-bin | molecules in Y-bin `b` across `train_val` |
| `n_fragments` | scalar | entries `fragments[]` carries |
| `fragments[].fragment` | per fragment | descriptor-registry key for that fragment (parens-stripped display name), usable as a descriptor in expressions |
| `fragments[].count_by_Y_bin[b]` | per Y-bin | molecules in Y-bin `b` carrying that fragment |

`fragments[]` is registry order, present-only - a fragment carried by no `train_val` molecule does not appear.
