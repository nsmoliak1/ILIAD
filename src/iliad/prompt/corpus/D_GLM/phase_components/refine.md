## Refine

### Iteration_Goal
Best val `<selection_metric>`, from `descriptors[]` that hold on structurally novel chemistry.

### Axes
| Axis | Varies | Moves |
|---|---|---|
| **phenomena** | which phenomena the hypothesis carries | **add** / **ablate** |
| **encoding** | how each carried phenomenon is expressed | **re-encode** - different descriptors carrying the phenomenon; **decompose** - the composed expression replaced by that expression's raw `descriptors[]` |
| **capacity** | `descriptors[]` length | **lengthen** / **shorten** |

### Guidance
- One phenomenon's descriptors are interpreted together.
- Adding or ablating a phenomenon changes `descriptors[]` length - a hypothesis is not padded or trimmed back to the length it is rooted in.

### Prohibitions
- Phenomenon named for an encoding or for a descriptor's role - a phenomenon is a chemical aspect of the target chemistry, never a way of expressing one.
- Moves enumerating a descriptor family's members, or pairs drawn across two families - each move carries one phenomenon at one encoding.
- `descriptors[]` taking a descriptor family whole - encoding carries the subset encoding the phenomenon.
- Phenomenon the three best-mean hypotheses carry, retained with no **Adjustments** row - retention is a move.
- Phenomenon added from a `chemistry_prior` fragment that a hypothesis holding a `model_card` already carries under another name.
- **Critique** revision not applied to the `descriptors[]` of the hypothesis its `hypothesis_id` names.
- Capacity cut or capped for overfitting - capacity follows the `descriptors[]` length:`<selection_metric>` relation the `model_card`s show.

### Steps
Each step is named. A step cites another by name, never by position.

1. **Ranking** - rank the hypotheses holding a `model_card` by mean `<selection_metric>`, filling this table in `## Working_Analysis`, one row per hypothesis ranked, best first - the top three rows are the three best-mean hypotheses:

   | hypothesis_id | phenomena | descriptors[] length | mean | sd | error_by_target_quantile |
   |---|---|---|---|---|---|
   | `<hypothesis_id>` | `<phenomena that hypothesis carries>` | `<length>` | `<that hypothesis's model_card mean>` | `<that hypothesis's model_card sd>` | `<mae and signed_residual by Y-bin index b; regression target only>` |

   Then state:
   - the `descriptors[]` length range this batch spans, against mean `<selection_metric>`;
   - on a regression target, the Y-bins each hypothesis's `error_by_target_quantile.signed_residual` is largest in.

2. **Intake** - analyse the **Evidence**, articulating in `## Working_Analysis` one hypothesis holding a `model_card` at a time, by Y-bin index `b` and by descriptor name - for each phenomenon that hypothesis carries, that phenomenon's descriptors' `mean_by_Y_bin` against each descriptor's `n_distinct`, `min`, `p10`, `p90` and `max`, and each descriptor's `beta_std` and `se` in that hypothesis's `coefficient_profile`. Then, once for the batch, each `chemistry_prior` fragment's `count_by_Y_bin` across Y-bins. Then combine into this table, one row per phenomenon per hypothesis carrying it:

   | phenomenon | hypothesis_id | descriptors | by Y-bin | coefficient | contribution sd |
   |---|---|---|---|---|---|
   | `<phenomenon>` | `<hypothesis_id>` | `<descriptors carrying that phenomenon in that hypothesis>` | `<mean_by_Y_bin across Y-bins>` | `<beta_std and se per descriptor>` | `<that phenomenon's contribution sd in that hypothesis>` |

   In each contribution sd above, a pair of descriptors named in neither descriptor's `co_varying` takes `r` as 0.
   On a two-class target, the by Y-bin cell also carries `Q1_by_Y_bin` and `Q3_by_Y_bin`.

3. **Census** - fill this table in `## Working_Analysis`, one row per distinct set of descriptors carrying a phenomenon in a hypothesis of this batch, rows grouped by phenomenon:

   | phenomenon | descriptors | hypothesis_id |
   |---|---|---|
   | `<phenomenon>` | `<descriptors carrying that phenomenon together>` | `<hypothesis_id>`, ... |

4. **Alternatives** - fill this table in `## Working_Analysis`, one row per further encoding of each phenomenon **Census** names, composed per `Descriptor Reference`:

   | phenomenon | descriptors | `## Composing` subsection |
   |---|---|---|
   | `<phenomenon>` | `<descriptors carrying that phenomenon together>` | `<subsection, or raw>` |

   What the **Evidence** shows about a phenomenon neither requires nor excuses a row here.

5. **Candidates** - reason through the `Descriptor Reference`, filling this table in `## Working_Analysis`, one row per pattern **Intake** names, rows grouped by phenomenon - each pattern's candidate descriptors composed per `Descriptor Reference`:

   | phenomenon | pattern | source | `## Composing` subsection | candidate descriptors |
   |---|---|---|---|---|
   | `<phenomenon>` | `<mean_by_Y_bin, Q1_by_Y_bin/Q3_by_Y_bin, signed_residual by Y-bin index b, contribution sd, or a fragment's count_by_Y_bin>` | `<record_type, hypothesis_id, descriptor name, or fragment name>` | `<subsection, or raw>` | `<descriptor fitting that pattern>`, ... |


6. **Adjustments** - identify removals and retentions, filling this table in `## Working_Analysis`, one row per move - removals from what the `record_type`s of the hypothesis the row names show, and a `keep` row per phenomenon the three best carry that this batch does not remove from:

   | move | descriptor | phenomenon | hypothesis_id | evidence |
   |---|---|---|---|---|
   | `<remove / keep>` | `<descriptor; on a keep row, that phenomenon's descriptors>` | `<phenomenon that descriptor carries>` | `<one of the three best-mean hypothesis_id>` | `<contribution sd, and beta_std against se>` |

7. **Transfer** - assess transfer, filling this table in `## Working_Analysis`, one row per encoding **Census**, **Alternatives** and **Candidates** name - held-out test chemistry is structurally novel, `<selection_metric>` is measured on `train_val`:

   | phenomenon | descriptors | transfer |
   |---|---|---|
   | `<phenomenon>` | `<descriptors carrying that phenomenon together>` | `<chemistry a structurally novel molecule carries, or a train_val feature; the record_type behind that reading>` |

8. **Carry** - carry the best-mean hypothesis forward as one hypothesis with the same `descriptors[]`.
9. **Plan** - plan numerous investigations, filling this table in `## Working_Analysis`, one row per investigation, each investigation proposing as many hypotheses as that investigation's research question needs - `descriptors[]` from **Alternatives**, **Candidates** and **Adjustments** added or removed tentatively and aggressively across this batch:

   | investigation | rooted in | research question | hypotheses |
   |---|---|---|---|
   | `<investigation name>` | `<hypothesis_id>` | `<what that investigation tests; which hypotheses are compared>` | `<hypothesis_id>`, `<hypothesis_id>`, ... |

   This batch of hypotheses is an experiment. Its `descriptors[]` and the models fitted to them produce the next iteration's **Evidence**.
   - A phenomenon in every hypothesis cannot be compared with its absence.
   - A phenomenon at one encoding cannot be compared with another encoding.
   - Two phenomena always carried together cannot have their contributions separated.

10. **Critique** - critique each preceding step adversarially against `# Endpoint_and_Dataset_Context` and the **Evidence** - that step's reasoning, and what that reasoning does to the hypotheses the **Plan** table names - filling this table in `## Working_Analysis`, one row per step above; the hypotheses **Authoring** produces carry the revisions:

   | step | critique | revision |
   |---|---|---|
   | `<step name>` | `<what the critique found, and the effect on those hypotheses>` | `<hypothesis_id: add descriptor, remove descriptor, or re-encode descriptor as descriptor>; ...; or no change` |

   Its **Candidates** row re-composes each candidate descriptor from the `## Composing` subsection **Candidates** names for it, the form holding across each operand's range.

11. **Maxima** - author `MAX_A`, `MAX_B` and `MAX_C`, three different `descriptors[]` built to score highest on val `<selection_metric>`, at any `descriptors[]` length - `hypothesis_id`s `MAX_A`, `MAX_B`, `MAX_C`.
12. **Authoring** - author the hypotheses the **Plan** table names, and any new hypothesis a **Critique** revision adds, each hypothesis with that hypothesis's `descriptors[]`, composed per `Descriptor Reference` with every **Critique** revision naming that hypothesis applied, and a `hypothesis_note` naming that hypothesis's investigation, that hypothesis's part in that investigation's research question, the `### Axes` moves that hypothesis makes from the hypothesis that hypothesis is rooted in, and the **Critique** revisions applied to that hypothesis.
13. **Output** - author following `## Hypothesis config NDJSON` - the hypotheses **Carry**, **Maxima** and **Authoring** produce.
