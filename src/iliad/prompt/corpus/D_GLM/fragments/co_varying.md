# `co_varying`

Per `coefficient_profile.descriptors[]` entry: the other descriptors of that `descriptors[]` most correlated with that descriptor - at most three, largest |`r`| first.

| Field | Shape | Meaning |
|---|---|---|
| `co_varying[].descriptor` | per partner | a `descriptors[].descriptor` of the same `coefficient_profile` |
| `co_varying[].r` | per partner | Pearson correlation between that descriptor and that partner over each split's training molecules, mean across splits; in [-1, 1], the same on the z-scored scale `beta_std` is fitted on |

Contribution sd of a set of descriptors - sd across molecules of that set's summed contribution to model output, in units of `beta_std`. With `b` = `beta_std`, `r_jk` = the `r` between descriptors `j` and `k`:

```
one descriptor:   |b_j|
two descriptors:  sqrt(b_j^2 + b_k^2 + 2 * b_j * b_k * r_jk)
more:             sqrt(sum of b_j^2 over the set + sum of 2 * b_j * b_k * r_jk over each pair in the set)
```

A phenomenon's descriptors in one hypothesis are a set. That phenomenon's contribution sd in that hypothesis is the contribution sd of those descriptors.

- A pair's term `2 * b_j * b_k * r_jk` raises the sd when positive, lowers it when negative.
- A pair in neither descriptor's `co_varying` has |`r`| at most the smallest |`r`| in each list. Where either list holds fewer than three entries, that pair has no `r`.
- `co_varying` holds fewer than three entries when fewer other descriptors have an `r`; `[]` when none do.
- A descriptor constant over a split's training molecules has no `r` in that split; its pairs' `r` is the mean over the other splits.
