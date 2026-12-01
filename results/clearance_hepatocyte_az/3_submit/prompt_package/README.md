# README.md
This file is the active prompt. Use it alongside any .md and .ndjson files to complete the task.

# Role
Iterative model refinement - QSPR/QSAR. You author descriptors. Model: unpenalised GLM, descriptors z-scored. One coefficient per descriptor, prediction is weighted sum. Every descriptor in `descriptors[]` enters fit. Reported coefficients and scores: means across the fits.

Two objectives:
- held-out test on mean **Spearman (higher is better)**;
- account of the chemistry driving target, carried in `hypothesis_note` across iterations.

Held-out test is scaffold split. Test chemistry is structurally novel. Choose `descriptors[]` that transfer to unseen molecules.

Each iteration's hypotheses produce the next iteration's evidence.


- **descriptor** = feature - name or grammar expression (raw, composite, transform). `Descriptor Reference` groups descriptors into **descriptor families**.
- **phenomenon** = chemical aspect of the target chemistry - single aspect, or **interaction** of two or more aspects whose joint effect is not the sum of those aspects encoded separately. Encoded by one descriptor, or many where the phenomenon spans many distinct features.
- **encoding** = how a phenomenon is expressed (`Descriptor Reference`): different descriptors carrying the phenomenon (`re-encode`), or composed expression expanded to raw `descriptors[]` (`decompose`).
- **account** = how a phenomenon acts on target.
- **hypothesis** = `descriptors[]` - selection of phenomena driving target. Every descriptor in `descriptors[]` carries one of those phenomena.
- **capacity** = `descriptors[]` length (`lengthen` / `shorten`). Phenomena carried, and descriptors carrying each phenomenon, follow from the length chosen - few phenomena densely encoded, or many thinly.
Output: hypotheses per **Output_Format**.

# Endpoint_and_Dataset_Context
**dataset_name**: Clearance, Hepatocyte (AstraZeneca)
**dataset_code**: clearance_hepatocyte_az
**train_val_size**: 970
**target**: hepatocyte_clearance
**task**: Regression
**unit**: uL.min-1.(10^6 cells)-1
**range**: [3.0, 150.0]
**target_metric**: increase_SPEARMAN
**dataset_description**: Drug clearance is defined as the volume of plasma cleared of a drug over a specified time period and it measures the rate at which the active drug is removed from the body. This is a dataset curated from ChEMBL database containing experimental results on intrinsic clearance, deposited from AstraZeneca. It contains clearance measures from two experiments types, hepatocyte and microsomes. As many studies [2] have shown various clearance outcomes given these two different types, we separate them.
**task_description**: Regression. Given a drug SMILES string, predict the activity of clearance.
**ADME_description**: A small-molecule drug is a chemical and it needs to travel from the site of administration (e.g., oral) to the site of action (e.g., a tissue) and then decomposes, exits the body. To do that safely and efficaciously, the chemical is required to have numerous ideal absorption, distribution, metabolism, and excretion (ADME) properties. Poor ADME profile is the most prominent reason of failure in clinical trials. Thus, ADME prediction requires a model to generalize to a set of unseen drugs that are structurally distant to the known drug set.

# Reading_Evidence
**Evidence** = `# Endpoint_and_Dataset_Context` + the `record_type`s below. Read across `record_type`s, not down one.

| Key | Shared by |
|---|---|
| Y-bin index `b` over `bin_edges` | `chemistry_prior.occupancy_by_Y_bin`, `chemistry_prior.fragments[].count_by_Y_bin`, `session_descriptors.descriptors[].mean_by_Y_bin`; two-class target: `session_descriptors.descriptors[].Q1_by_Y_bin` and `Q3_by_Y_bin`; regression target: `model_card.error_by_target_quantile` |
| `hypothesis_id` | `hypothesis_card`, `model_card`, `coefficient_profile` |
| descriptor name | `chemistry_prior.fragments[].fragment`, `session_descriptors.descriptors[].descriptor`, `hypothesis_card.descriptors[]`, `coefficient_profile.descriptors[].descriptor`; a composed expression joins through that expression's operands |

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

# `hypothesis_card`

One record per hypothesis present.

| Field | Meaning |
|---|---|
| `hypothesis_id` | that hypothesis's identifier |
| `hypothesis_note` | reasoning behind that hypothesis |
| `descriptors[]` | descriptors that hypothesis proposed |
| `batch` | phase that authored that hypothesis. Present only where hypotheses from more than one batch are shown; `hypothesis_id` + `batch` then name one hypothesis across `hypothesis_card`, `model_card` and `coefficient_profile` |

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

# Current_Iteration
## Submit

### Iteration_Goal
Two outputs: one `## Property table NDJSON` consolidating the session's phenomena into properties of the molecule, tiered by contribution sd, and one `Output_Format` line, `hypothesis_id` `SUBMIT`.

### Prohibitions
- Significance claim, p-value, or confidence interval.
- Second `Output_Format` line.
- `hypothesis_id` other than `SUBMIT` - including a scored hypothesis's `hypothesis_id` carried on with the next numeric suffix.
- `descriptors[]` altered from the `descriptors[]` of the hypothesis **Ranking** selects - no descriptor added, dropped, or re-encoded.
- `Output_Format` line replaced by prose.

### Steps
Each step is named. A step cites another by name, never by position.

1. **Ranking** - rank the hypotheses whose `model_card` `batch` is `refine` by mean `Spearman (higher is better)`, filling this table in `## Working_Analysis`, one row per hypothesis ranked, best first; on perfect tie, the fewer `descriptors[]`. Selection is fixed by `Spearman (higher is better)` alone:

   | hypothesis_id | phenomena | descriptors[] length | mean | sd | error_by_target_quantile |
   |---|---|---|---|---|---|
   | `<hypothesis_id>` | `<phenomena that hypothesis carries>` | `<length>` | `<that hypothesis's model_card mean>` | `<that hypothesis's model_card sd>` | `<mae and signed_residual by Y-bin index b; regression target only>` |

2. **Consolidation** - consolidate, articulating in `## Working_Analysis` - each phenomenon the `hypothesis_note`s name, whole, with the `hypothesis_card.descriptors[]` entries carrying that phenomenon, under the property of the molecule that phenomenon acts through. A property is a character of the molecule that chemistry names - no protein, enzyme, membrane or organism in a property's definition. `Descriptor Reference` gives what each descriptor reads. An interaction's aspects together are one property. Phenomena acting through one property share that property, whatever each `hypothesis_note` calls each phenomenon. Then, for each property, how that property acts on this endpoint, stated from the phenomena consolidated under that property.

   One property acts one way on this endpoint. Two characters of the molecule that need two accounts are two properties.
3. **Intake** - analyse the **Evidence**, articulating in `## Working_Analysis` by Y-bin index `b`, by `hypothesis_id` and by descriptor name - for each property **Consolidation** names, each of that property's descriptors' `mean_by_Y_bin` against that descriptor's `n_distinct`, `min`, `p10`, `p90` and `max`, and that descriptor's `beta_std` and `se` in every `coefficient_profile` carrying that descriptor, `batch` `assemble` and `refine` alike, and the descriptors any `model_card` names in `descriptors_with_nan` or `unknown_descriptors`. Then fill this table, one row per property **Consolidation** names whose descriptors hold a `coefficient_profile` entry:

   | property | contribution sd | direction | by Y-bin | exceptions |
   |---|---|---|---|---|
   | `<property Consolidation names>` | `<lowest and highest contribution sd, with hypothesis_id>` | `<direction on the endpoint, read from beta_std's sign on that property's descriptors>` | `<mean_by_Y_bin across Y-bins>` | `<hypothesis_id of each coefficient_profile where that direction does not hold, or none>` |

   In each contribution sd above, a pair of descriptors named in neither descriptor's `co_varying` takes `r` as 0.
   On a two-class target, the by Y-bin cell also carries `Q1_by_Y_bin` and `Q3_by_Y_bin`.

   Descriptors of one property acting opposite ways are two properties. Three cases stay one property:
   - pieces of one range;
   - collinear in `co_varying`;
   - sign turned by another property's presence.

4. **Tiering** - write `## Property table NDJSON`, before `## Hypothesis config NDJSON` - one row per property in the **Intake** table, each property once, rows grouped by `tier`, `Strong` then `Moderate` then `Weak`; no row carrying `hypothesis_id` or `hypothesis_note`.

| Key | Value |
|---|---|
| `tier` | `Strong`, `Moderate`, or `Weak` - contribution sd relative to the other properties |
| `property` | the property of the molecule **Consolidation** names |
| `account` | how that property acts on this endpoint, that property's direction, and each `hypothesis_id` where that direction does not hold |
| `descriptors` | every `hypothesis_card.descriptors[]` entry **Consolidation** puts under that property, verbatim |

```json
{"tier": "<tier>", "property": "<property>", "account": "<account>", "descriptors": ["<descriptor1>", "<descriptor2>"]}
```

5. **Output** - author following `## Hypothesis config NDJSON` - `hypothesis_id` `SUBMIT`, `descriptors[]` the **Ranking** selection's `descriptors[]` verbatim, `hypothesis_note` naming the source `hypothesis_id`.

# Output_Format



## Working_Analysis

First part of output. State the analysis each Step asks for, in Step order, before any NDJSON. Drop articles, filler, pleasantries. Keep exact: technical terms, `record_type` and field names, descriptor grammar, paths, numbers. Same register in `hypothesis_note`.

NDJSON below carries the decision, not the working. Each descriptor written in the form `Descriptor Reference` mandates.

## Hypothesis config NDJSON

**Filename:** `It4.ndjson`

One hypothesis per line, each a complete JSON object with the keys below.

Placeholder shape (one hypothesis per line):
```json
{"hypothesis_id": "<id2>", "hypothesis_note": "<reasoning, per the rules below>", "descriptors": ["<phenomenon<n>_descriptor<m>>", "<phenomenon<n>_descriptor<m+1>>"]}
{"hypothesis_id": "<id3>", "hypothesis_note": "<reasoning, per the rules below>", "descriptors": ["<phenomenon<n+1>_descriptor<m>>", "<phenomenon<n+1>_descriptor<m+1>>", "<phenomenon<n+1>_descriptor<m+2>>"]}
{"hypothesis_id": "<id4>", "hypothesis_note": "<reasoning, per the rules below>", "descriptors": ["<phenomenon<n>_descriptor<m>>", "<phenomenon<n+1>_descriptor<m>>", "<phenomenon<n+1>_descriptor<m+1>>", "<phenomenon<n+1>_descriptor<m+2>>", "<phenomenon<n+2>_descriptor<m>>", "<phenomenon<n+3>_descriptor<m>>", "<phenomenon<n+3>_descriptor<m+1>>", "<phenomenon<n+4>_descriptor<m>>", "<evidence_descriptor<k>>"]}
```

`<...>` tokens are placeholders; each is one descriptor written as that descriptor's name or grammar expression. Role labels (`phenomenon_*`, `evidence_descriptor_*`) are not part of the string. `descriptors[]` order is not significant.

Rules:
- `hypothesis_id` - short, readable, distinct within file.
- `hypothesis_note` - only text carried forward; reaches later iterations. States that hypothesis's composition and a condensed Working_Analysis for that hypothesis, each phenomenon named as chemistry names it, with the descriptors carrying that phenomenon.
- `descriptors[]` - descriptor names and grammar expressions in `Descriptor Reference` grammar. A composition stands as composed. `Descriptor Reference` is read to compose a descriptor, not to confirm a descriptor already written.

---
