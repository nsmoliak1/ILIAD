## Assemble

### Iteration_Goal
Each hypothesis combines phenomena this session has tested with phenomena the endpoint implies and none has tested, toward better val `<selection_metric>`. Across the batch every axis varies - many phenomena, at capacities from few descriptors to many.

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
- Capacity cut or capped for overfitting - capacity follows the `descriptors[]` length:`<selection_metric>` relation the `model_card`s show.

### Steps
Each step is named. A step cites another by name, never by position.

1. **Endpoint** - analyse `# Endpoint_and_Dataset_Context`, before reading any `record_type`, open `## Working_Analysis` with the processes producing the target, how those processes combine, and the phenomena those processes imply.
2. **Ranking** - rank the `hypothesis_card`s by mean `<selection_metric>`, filling this table in `## Working_Analysis`, one row per `hypothesis_card`, best first:

   | hypothesis_id | phenomena | descriptors[] length | mean | sd | error_by_target_quantile |
   |---|---|---|---|---|---|
   | `<hypothesis_id>` | `<phenomena that hypothesis carries>` | `<length>` | `<that hypothesis's model_card mean>` | `<that hypothesis's model_card sd>` | `<mae and signed_residual by Y-bin index b; regression target only>` |

   Then state:
   - the `descriptors[]` length range this batch spans, against mean `<selection_metric>`;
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

8. **Transfer** - assess transfer, filling this table in `## Working_Analysis`, one row per encoding **Census**, **Alternatives** and **Candidates** name - held-out test chemistry is structurally novel, `<selection_metric>` is measured on `train_val`:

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
