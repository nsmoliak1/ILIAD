# `session_descriptors`

One record for the session. Lists every descriptor a hypothesis of this session has carried, composed expressions included; any descriptor or composite in `Descriptor Reference` is available whether listed here or not.

`bin_edges`, `unit`, `occupancy_by_Y_bin` describe the Y-axis over the whole `train_val` population; every other field is per descriptor, over `train_val`. Per-bin arrays have the length of `occupancy_by_Y_bin`.

| Field | Shape | Meaning |
|---|---|---|
| `bin_edges` | array | Regression: target-quantile edges; `bin_edges[0] == bin_edges[1]` marks a point mass at that target value, peeled into bin 0 so the remaining bins quantile the rest. Two-class: labels `[0, 1]`, one bin per class |
| `unit` | scalar | unit of `bin_edges` only; descriptor statistics are in each descriptor's native unit, not carried here |
| `occupancy_by_Y_bin[b]` | per Y-bin | molecules in Y-bin `b` |
| `n_distinct` | per descriptor | distinct values. On integer values, `n_distinct == max - min + 1` means every integer from `min` to `max` occurs |
| `min`, `max` | per descriptor | lowest and highest value - each a single molecule's value, not a robust bound |
| `p10`, `p90` | per descriptor | tenth and ninetieth percentile |
| `mean_by_Y_bin[b]` | per Y-bin, per descriptor | mean over molecules in Y-bin `b`; on an indicator descriptor, within-bin prevalence |
| `Q1_by_Y_bin[b]`, `Q3_by_Y_bin[b]` | per Y-bin, per descriptor | first and third quartile over molecules in Y-bin `b`. Two-class target only |

- On an unbounded descriptor a few extreme molecules move `mean_by_Y_bin[b]`, and move the one coefficient the fit gives that descriptor across that descriptor's whole range.
- `k` on a descriptor separates molecules only between `min` and `max`; `k` above `p90` leaves at most a tenth of `train_val` above `k`, `k` below `p10` at most a tenth below.
- Within a Y-bin, `mean_by_Y_bin[b]` nearer `Q3_by_Y_bin[b]` than `Q1_by_Y_bin[b]` means molecules beyond `Q3_by_Y_bin[b]` pull the mean up, and nearer `Q1_by_Y_bin[b]` means molecules below `Q1_by_Y_bin[b]` pull it down.
- Two-class target: the facing quartiles are the lower-mean class's `Q3_by_Y_bin` and the higher-mean class's `Q1_by_Y_bin`. Higher class's `Q1_by_Y_bin` minus lower class's `Q3_by_Y_bin` is positive where the two classes' middle halves are disjoint, negative where they overlap. The midpoint of the facing quartiles and the midpoint of the two `mean_by_Y_bin` values are two different `k`.
