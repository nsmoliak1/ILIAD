# results

The 22 TDC ADMET benchmark runs reported in the paper, one folder per endpoint, in the layout of `runs/`
(see `runs/README.md`).

Twenty-one endpoints come from the paper's first batch. `bioavailability_ma/` comes from the second,
because the first batch holds no bioavailability run.

Each run holds, for every iteration, the prompt package the LLM read, `llm/work.txt` with its reasoning
and its answer, and `cards.ndjson` with the hypotheses it authored. `tracker.ndjson` carries the evidence
across the iterations. `submission/` holds the submitted hypothesis, its five-fold validation and the
paper's test scores.

ILIAD-linear is the submitted hypothesis fitted with the linear model. ILIAD-Boost is the same hypothesis
fitted with CatBoost on the full training and validation data. `submission/tdc_results.json` gives both.

The fitted models and the test predictions are not included. Rebuild them from the submitted card:

```
python main.py reproduce <endpoint> --card results/<endpoint>/submission/card.ndjson
```

The datasets come from the TDC API; `python setup_data.py` fetches them.
