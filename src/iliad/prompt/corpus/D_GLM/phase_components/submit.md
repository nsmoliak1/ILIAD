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

1. **Ranking** - rank the hypotheses whose `model_card` `batch` is `refine` by mean `<selection_metric>`, filling this table in `## Working_Analysis`, one row per hypothesis ranked, best first; on perfect tie, the fewer `descriptors[]`. Selection is fixed by `<selection_metric>` alone:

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
