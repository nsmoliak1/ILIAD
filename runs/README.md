# runs

Output of `python main.py run` and `python main.py reproduce`, one folder per run. Nothing here is tracked except this README; the paper's runs are in `results/`.

```
runs/<endpoint>/<YYYYMMDD_HHMM>/
  config.json            resolved settings, package versions, LLM model
  run.log
  0_explore/             one folder per LLM phase
    prompt_package/      exactly what the LLM read
    llm/                 work.txt, request.json, response.json
    cards.ndjson         cards the LLM authored in this phase
  1_assemble/ 2_refine/ 3_submit/
    ...                  as above, plus models/<card>/ with the validation
                         results of the cards authored in the previous phase
  submission/            the only output that touches the TDC test set
    card.ndjson          the SUBMIT card
    validation.json      the SUBMIT card's 5-fold validation results
    predictions.csv      test predictions per fold (GLM) and per seed (CatBoost)
    tdc_results.json     group.evaluate_many for each submission
    models/              GLM fold models (JSON) and CatBoost models (.cbm)
```
