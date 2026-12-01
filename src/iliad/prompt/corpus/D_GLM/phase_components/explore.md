## Explore

### Iteration_Goal
Span target-relevant phenomena, each phenomenon's encodings, and capacities from few descriptors to many.

### Guidance
Encode candidate driver phenomena bearing on this endpoint.

- `Endpoint_and_Dataset_Context` names how target is measured; phenomena governing that measurement govern the target.
- Encoding follows from the phenomenon and from what the `record_type`s show, composed per `Descriptor Reference`.
- Same descriptor may recur across one phenomenon's encodings.
- Capacity spread across this batch is what the next iteration reads against `<selection_metric>`.

### Prohibitions
- Phenomenon named for an encoding or for a descriptor's role - a phenomenon is a chemical aspect of the target chemistry, never a way of expressing one.
- `SPAN_A`, `SPAN_B`, `SPAN_C`, the hypotheses carrying every phenomenon, narrowed to phenomena that clearly govern the target - speculative and tentative phenomena belong in each `SPAN_*`.
- `descriptors[]` taking a descriptor family whole - encoding carries the subset encoding the phenomenon.
- `hypothesis_note` whose subject is a descriptor family or grammar expression - composite, indicator, gate - in place of the phenomenon that expression or family encodes.
- Interaction's effect stated as the sum of the interaction's aspects encoded separately - interaction is those aspects acting as one, effect not divisible between those aspects.
- Several names in `hypothesis_note` for one aspect that chemistry names once.
- **Critique** revision not applied to the `descriptors[]` of the hypothesis its `hypothesis_id` names.
- Capacity cut or capped for overfitting - capacity follows the `descriptors[]` length:`<selection_metric>` relation the next iteration reads.

### Steps
Each step is named. A step cites another by name, never by position.

1. **Endpoint** - analyse `# Endpoint_and_Dataset_Context`, before reading any `record_type`, open `## Working_Analysis` with the processes producing the target, how those processes combine, and the phenomena those processes imply.
2. **Intake** - analyse the **Evidence**, articulating in `## Working_Analysis` by Y-bin index `b` and by descriptor name - each `chemistry_prior` fragment's `count_by_Y_bin` across Y-bins, and the phenomena **Endpoint** names that no `chemistry_prior` fragment carries.
3. **Candidates** - reason through the `Descriptor Reference`, filling this table in `## Working_Analysis`, one row per pattern **Endpoint** and **Intake** show, rows grouped by phenomenon **Endpoint** names - each pattern's candidate descriptors composed per `Descriptor Reference`:

   | phenomenon | pattern | source | `## Composing` subsection | candidate descriptors |
   |---|---|---|---|---|
   | `<phenomenon>` | `<the processes combining, or a fragment's count_by_Y_bin>` | `<Endpoint, or fragment name>` | `<subsection, or raw>` | `<descriptor fitting that pattern>`, ... |

4. **Transfer** - assess transfer, filling this table in `## Working_Analysis`, one row per phenomenon **Endpoint** names - held-out test chemistry is structurally novel, `<selection_metric>` is measured on `train_val`:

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
