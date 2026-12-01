# `hypothesis_card`

One record per hypothesis present.

| Field | Meaning |
|---|---|
| `hypothesis_id` | that hypothesis's identifier |
| `hypothesis_note` | reasoning behind that hypothesis |
| `descriptors[]` | descriptors that hypothesis proposed |
| `batch` | phase that authored that hypothesis. Present only where hypotheses from more than one batch are shown; `hypothesis_id` + `batch` then name one hypothesis across `hypothesis_card`, `model_card` and `coefficient_profile` |
