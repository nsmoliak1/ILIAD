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

# `hypothesis_card`

One record per hypothesis present.

| Field | Meaning |
|---|---|
| `hypothesis_id` | that hypothesis's identifier |
| `hypothesis_note` | reasoning behind that hypothesis |
| `descriptors[]` | descriptors that hypothesis proposed |
| `batch` | phase that authored that hypothesis. Present only where hypotheses from more than one batch are shown; `hypothesis_id` + `batch` then name one hypothesis across `hypothesis_card`, `model_card` and `coefficient_profile` |

# Current_Iteration
## Explore

### Iteration_Goal
Span target-relevant phenomena, each phenomenon's encodings, and capacities from few descriptors to many.

### Guidance
Encode candidate driver phenomena bearing on this endpoint.

- `Endpoint_and_Dataset_Context` names how target is measured; phenomena governing that measurement govern the target.
- Encoding follows from the phenomenon and from what the `record_type`s show, composed per `Descriptor Reference`.
- Same descriptor may recur across one phenomenon's encodings.
- Capacity spread across this batch is what the next iteration reads against `Spearman (higher is better)`.

### Prohibitions
- Phenomenon named for an encoding or for a descriptor's role - a phenomenon is a chemical aspect of the target chemistry, never a way of expressing one.
- `SPAN_A`, `SPAN_B`, `SPAN_C`, the hypotheses carrying every phenomenon, narrowed to phenomena that clearly govern the target - speculative and tentative phenomena belong in each `SPAN_*`.
- `descriptors[]` taking a descriptor family whole - encoding carries the subset encoding the phenomenon.
- `hypothesis_note` whose subject is a descriptor family or grammar expression - composite, indicator, gate - in place of the phenomenon that expression or family encodes.
- Interaction's effect stated as the sum of the interaction's aspects encoded separately - interaction is those aspects acting as one, effect not divisible between those aspects.
- Several names in `hypothesis_note` for one aspect that chemistry names once.
- **Critique** revision not applied to the `descriptors[]` of the hypothesis its `hypothesis_id` names.
- Capacity cut or capped for overfitting - capacity follows the `descriptors[]` length:`Spearman (higher is better)` relation the next iteration reads.

### Steps
Each step is named. A step cites another by name, never by position.

1. **Endpoint** - analyse `# Endpoint_and_Dataset_Context`, before reading any `record_type`, open `## Working_Analysis` with the processes producing the target, how those processes combine, and the phenomena those processes imply.
2. **Intake** - analyse the **Evidence**, articulating in `## Working_Analysis` by Y-bin index `b` and by descriptor name - each `chemistry_prior` fragment's `count_by_Y_bin` across Y-bins, and the phenomena **Endpoint** names that no `chemistry_prior` fragment carries.
3. **Candidates** - reason through the `Descriptor Reference`, filling this table in `## Working_Analysis`, one row per pattern **Endpoint** and **Intake** show, rows grouped by phenomenon **Endpoint** names - each pattern's candidate descriptors composed per `Descriptor Reference`:

   | phenomenon | pattern | source | `## Composing` subsection | candidate descriptors |
   |---|---|---|---|---|
   | `<phenomenon>` | `<the processes combining, or a fragment's count_by_Y_bin>` | `<Endpoint, or fragment name>` | `<subsection, or raw>` | `<descriptor fitting that pattern>`, ... |

4. **Transfer** - assess transfer, filling this table in `## Working_Analysis`, one row per phenomenon **Endpoint** names - held-out test chemistry is structurally novel, `Spearman (higher is better)` is measured on `train_val`:

   | phenomenon | candidate descriptors | transfer |
   |---|---|---|
   | `<phenomenon Endpoint names>` | `<descriptors Candidates gives for that phenomenon>` | `<chemistry a structurally novel molecule carries, or a train_val feature; the record_type behind that reading>` |

5. **Spans** - author `SPAN_A`, `SPAN_B` and `SPAN_C`, each carrying every phenomenon, each phenomenon encoded differently in each from the **Candidates** descriptors - `hypothesis_id`s `SPAN_A`, `SPAN_B`, `SPAN_C`.
6. **Lengths** - state in `## Working_Analysis` the `descriptors[]` length range this batch spans, from minimal to the `SPAN_*`.
7. **Plan** - plan numerous investigations across the phenomena **Endpoint** names, filling this table in `## Working_Analysis`, one row per investigation, each investigation proposing as many hypotheses as that investigation's research question needs, `descriptors[]` lengths within the range **Lengths** states:

   | investigation | research question | hypotheses |
   |---|---|---|
   | `<investigation name>` | `<what that investigation tests; which hypotheses are compared>` | `<hypothesis_id>`, `<hypothesis_id>`, ... |

   This batch of hypotheses is an experiment. Its `descriptors[]` and the models fitted to them produce the next iteration's **Evidence**.
   - A phenomenon in every hypothesis cannot be compared with its absence.
   - A phenomenon at one encoding cannot be compared with another encoding.
   - Two phenomena always carried together cannot have their contributions separated.
8. **Critique** - critique each preceding step adversarially against `# Endpoint_and_Dataset_Context` and the **Evidence** - that step's reasoning, and what that reasoning does to the hypotheses the **Plan** table names - filling this table in `## Working_Analysis`, one row per step above; the hypotheses **Authoring** produces carry the revisions:

   | step | critique | revision |
   |---|---|---|
   | `<step name>` | `<what the critique found, and the effect on those hypotheses>` | `<hypothesis_id: add descriptor, remove descriptor, or re-encode descriptor as descriptor>; ...; or no change` |

   Its **Candidates** row re-composes each candidate descriptor from the `## Composing` subsection **Candidates** names for it, the form holding across each operand's range.

9. **Authoring** - author the hypotheses the **Plan** table names, and any new hypothesis a **Critique** revision adds, each hypothesis with that hypothesis's `descriptors[]`, composed per `Descriptor Reference` with every **Critique** revision naming that hypothesis applied, and a `hypothesis_note` naming that hypothesis's investigation, that hypothesis's part in that investigation's research question, and the **Critique** revisions applied to that hypothesis.
10. **Output** - author following `## Hypothesis config NDJSON` - the hypotheses **Spans** and **Authoring** produce.

# Output_Format



## Working_Analysis

First part of output. State the analysis each Step asks for, in Step order, before any NDJSON. Drop articles, filler, pleasantries. Keep exact: technical terms, `record_type` and field names, descriptor grammar, paths, numbers. Same register in `hypothesis_note`.

NDJSON below carries the decision, not the working. Each descriptor written in the form `Descriptor Reference` mandates.

## Hypothesis config NDJSON

**Filename:** `It1.ndjson`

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
