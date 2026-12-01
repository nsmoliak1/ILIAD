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
## Assemble

### Iteration_Goal
Each hypothesis combines phenomena this session has tested with phenomena the endpoint implies and none has tested, toward better val `Spearman (higher is better)`. Across the batch every axis varies - many phenomena, at capacities from few descriptors to many.

### Axes
| Axis | Varies | Moves |
|---|---|---|
| **phenomena** | which phenomena the hypothesis carries | **add** / **ablate** |
| **encoding** | how each carried phenomenon is expressed | **re-encode** - different descriptors carrying the phenomenon; **decompose** - the composed expression replaced by that expression's raw `descriptors[]` |
| **capacity** | `descriptors[]` length | **lengthen** / **shorten** |

### Guidance
- Hypothesis's `descriptors[]` may hold expressions no `hypothesis_card` that hypothesis draws from held.
- Adding or ablating a phenomenon changes `descriptors[]` length - a hypothesis is not padded or trimmed back to the length it was built from.

### Prohibitions
- Phenomenon named for an encoding or for a descriptor's role - a phenomenon is a chemical aspect of the target chemistry, never a way of expressing one.
- `SPAN_ASSEMBLE`, the hypothesis carrying every phenomenon, narrowed to phenomena that scored well.
- Two phenomena for one aspect that chemistry names once - `hypothesis_card`s combined carry that aspect as one phenomenon.
- Phenomenon added from **Endpoint** or a `chemistry_prior` fragment that a `hypothesis_card` already carries under another name.
- **Critique** revision not applied to the `descriptors[]` of the hypothesis its `hypothesis_id` names.
- Capacity cut or capped for overfitting - capacity follows the `descriptors[]` length:`Spearman (higher is better)` relation the `model_card`s show.

### Steps
Each step is named. A step cites another by name, never by position.

1. **Endpoint** - analyse `# Endpoint_and_Dataset_Context`, before reading any `record_type`, open `## Working_Analysis` with the processes producing the target, how those processes combine, and the phenomena those processes imply.
2. **Ranking** - rank the `hypothesis_card`s by mean `Spearman (higher is better)`, filling this table in `## Working_Analysis`, one row per `hypothesis_card`, best first:

   | hypothesis_id | phenomena | descriptors[] length | mean | sd | error_by_target_quantile |
   |---|---|---|---|---|---|
   | `<hypothesis_id>` | `<phenomena that hypothesis carries>` | `<length>` | `<that hypothesis's model_card mean>` | `<that hypothesis's model_card sd>` | `<mae and signed_residual by Y-bin index b; regression target only>` |

   Then state:
   - the `descriptors[]` length range this batch spans, against mean `Spearman (higher is better)`;
   - on a regression target, the Y-bins each `hypothesis_card`'s `error_by_target_quantile.signed_residual` is largest in.

3. **Intake** - analyse the **Evidence**, articulating in `## Working_Analysis` one `hypothesis_card` at a time, by Y-bin index `b` and by descriptor name - for each phenomenon that hypothesis carries, that phenomenon's descriptors' `mean_by_Y_bin` against each descriptor's `n_distinct`, `min`, `p10`, `p90` and `max`, and each descriptor's `beta_std` and `se` in that hypothesis's `coefficient_profile`. Then, once for the batch, each `chemistry_prior` fragment's `count_by_Y_bin` across Y-bins. Then combine into this table, one row per phenomenon per hypothesis carrying it:

   | phenomenon | hypothesis_id | descriptors | by Y-bin | coefficient | contribution sd |
   |---|---|---|---|---|---|
   | `<phenomenon>` | `<hypothesis_id>` | `<descriptors carrying that phenomenon in that hypothesis>` | `<mean_by_Y_bin across Y-bins>` | `<beta_std and se per descriptor>` | `<that phenomenon's contribution sd in that hypothesis>` |

   In each contribution sd above, a pair of descriptors named in neither descriptor's `co_varying` takes `r` as 0.
   On a two-class target, the by Y-bin cell also carries `Q1_by_Y_bin` and `Q3_by_Y_bin`.

   Then state:
   - the phenomena the **Evidence** shows clearly govern the target, from the contribution sd, `beta_std` and `se` the rows above carry;
   - the phenomena that no `hypothesis_card` carries - the phenomena **Endpoint** implies that no `hypothesis_card` carries, and the phenomena implied by the `chemistry_prior` fragments whose `count_by_Y_bin` separates Y-bins that no `hypothesis_card` encodes.

4. **Census** - fill this table in `## Working_Analysis`, one row per distinct set of descriptors carrying a phenomenon in a hypothesis of this batch, rows grouped by phenomenon:

   | phenomenon | descriptors | hypothesis_id |
   |---|---|---|
   | `<phenomenon>` | `<descriptors carrying that phenomenon together>` | `<hypothesis_id>`, ... |

5. **Alternatives** - fill this table in `## Working_Analysis`, one row per further encoding of each phenomenon **Census** names, composed per `Descriptor Reference`:

   | phenomenon | descriptors | `## Composing` subsection |
   |---|---|---|
   | `<phenomenon>` | `<descriptors carrying that phenomenon together>` | `<subsection, or raw>` |

   What the **Evidence** shows about a phenomenon neither requires nor excuses a row here.

6. **Candidates** - reason through the `Descriptor Reference`, filling this table in `## Working_Analysis`, one row per pattern **Endpoint** or **Intake** names, rows grouped by phenomenon - each pattern's candidate descriptors composed per `Descriptor Reference`:

   | phenomenon | pattern | source | `## Composing` subsection | candidate descriptors |
   |---|---|---|---|---|
   | `<phenomenon>` | `<mean_by_Y_bin, Q1_by_Y_bin/Q3_by_Y_bin, signed_residual by Y-bin index b, contribution sd, the processes combining, or a fragment's count_by_Y_bin>` | `<record_type, hypothesis_id, descriptor name, Endpoint, or fragment name>` | `<subsection, or raw>` | `<descriptor fitting that pattern>`, ... |

   A phenomenon **Intake** names that no `hypothesis_card` carries takes a row here.

7. **Removals** - identify removals, filling this table in `## Working_Analysis`, one row per removal - from what the `record_type`s of the hypothesis the row names show:

   | descriptor | phenomenon | hypothesis_id | evidence |
   |---|---|---|---|
   | `<descriptor>` | `<phenomenon that descriptor carries>` | `<hypothesis_id>` | `<contribution sd, and beta_std against se>` |

8. **Transfer** - assess transfer, filling this table in `## Working_Analysis`, one row per encoding **Census**, **Alternatives** and **Candidates** name - held-out test chemistry is structurally novel, `Spearman (higher is better)` is measured on `train_val`:

   | phenomenon | descriptors | transfer |
   |---|---|---|
   | `<phenomenon>` | `<descriptors carrying that phenomenon together>` | `<chemistry a structurally novel molecule carries, or a train_val feature; the record_type behind that reading>` |

9. **Plan** - plan numerous investigations, filling this table in `## Working_Analysis`, one row per investigation, each investigation proposing as many hypotheses as that investigation's research question needs - investigations building up by combining the best-mean `hypothesis_card`s phenomenon by phenomenon, up to every phenomenon **Endpoint** and **Intake** name and every phenomenon the `hypothesis_card`s carry, investigations building down by shortening the `SPAN_*` `hypothesis_card`s by removing `descriptors[]` strategically, and investigations adding phenomena from several `hypothesis_card`s, and phenomena from **Endpoint** or a `chemistry_prior` fragment that no `hypothesis_card` carries, to the phenomena **Intake** names as clearly governing the target, `descriptors[]` from **Alternatives**, **Candidates** and **Removals** added and removed tentatively and aggressively across this batch:

   | investigation | draws on | research question | hypotheses |
   |---|---|---|---|
   | `<investigation name>` | `<hypothesis_id>`s | `<what that investigation tests; which hypotheses are compared>` | `<hypothesis_id>`, `<hypothesis_id>`, ... |

   This batch of hypotheses is an experiment. Its `descriptors[]` and the models fitted to them produce the next iteration's **Evidence**.
   - A phenomenon in every hypothesis cannot be compared with its absence.
   - A phenomenon at one encoding cannot be compared with another encoding.
   - Two phenomena always carried together cannot have their contributions separated.
10. **Critique** - critique each preceding step adversarially against `# Endpoint_and_Dataset_Context` and the **Evidence** - that step's reasoning, and what that reasoning does to the hypotheses the **Plan** table names - filling this table in `## Working_Analysis`, one row per step above; the hypotheses **Authoring** produces carry the revisions:

   | step | critique | revision |
   |---|---|---|
   | `<step name>` | `<what the critique found, and the effect on those hypotheses>` | `<hypothesis_id: add descriptor, remove descriptor, or re-encode descriptor as descriptor>; ...; or no change` |

   Its **Candidates** row re-composes each candidate descriptor from the `## Composing` subsection **Candidates** names for it, the form holding across each operand's range.

11. **Authoring** - author the hypotheses the **Plan** table names, and any new hypothesis a **Critique** revision adds, each hypothesis with that hypothesis's `descriptors[]`, composed per `Descriptor Reference` with every **Critique** revision naming that hypothesis applied, and a `hypothesis_note` naming that hypothesis's investigation, that hypothesis's part in that investigation's research question, the `### Axes` moves that hypothesis makes from the `hypothesis_card`s that hypothesis draws on, and the **Critique** revisions applied to that hypothesis.
12. **Span** - author `SPAN_ASSEMBLE` - `hypothesis_id` `SPAN_ASSEMBLE`, carrying every phenomenon the batch of `hypothesis_card`s names, less the **Removals** descriptors' phenomena no other descriptor carries, plus every phenomenon a hypothesis of this batch adds.
13. **Output** - author following `## Hypothesis config NDJSON` - the hypotheses **Authoring** and **Span** produce.

# Output_Format



## Working_Analysis

First part of output. State the analysis each Step asks for, in Step order, before any NDJSON. Drop articles, filler, pleasantries. Keep exact: technical terms, `record_type` and field names, descriptor grammar, paths, numbers. Same register in `hypothesis_note`.

NDJSON below carries the decision, not the working. Each descriptor written in the form `Descriptor Reference` mandates.

## Hypothesis config NDJSON

**Filename:** `It2.ndjson`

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
