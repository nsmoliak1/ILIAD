```text
          █▀▄ ▄▀▄ ▄▀▀ █ █   ▀█▀ ▄▀▄   ▀█▀ █ █ █▀▀   █▀▀ █▀▀ ▄▀▄ ▀█▀ █ █ █▀▄ █▀▀
      ▄█  █▀▄ █▄█ █   █▀▄    █  █ █    █  █▀█ █▀    █▀  █▀  █▄█  █  █ █ ██  █▀
  ▄▄████  █▄▀ █ █ ▀▄▄ █ █    █  ▀▄▀    █  █ █ █▄▄   █   █▄▄ █ █  █  █▄█ █ █ █▄▄
 ████████████████████████████████████████████████████████████████████████████ ██ █ █ █
  ▀▀████                                                                         █▄
      ▀█  █ █ █████████████████████████████████████████████████████████████████████▄
         █ █           ███   ██████████          █████▀    ▀█████        ▀██████████▄
        █ █ ███    ██████   █████████████    ██████▀  ▄██▄  ▀███   ███▄   ███████████▄
       █ █ ███    ██████   █████████████    ██████   ████   ███   ████   █████████████▄
      █ █ ███    ██████   █████████████    ██████          ███   ████   █████████████▀
     █ █ ███    ██████   █████████████    ██████   ████   ███   ███▀   ███████████▀
    █ █           ███          ███          ███   ████   ███        ▄██████████▀
   █ █ █████████████████████████████████████████████████████████████████████▀
                                                                        █▀
```

# ILIAD

ILIAD is an architecture in which a large language model (LLM) designs interpretable molecular descriptors for a prediction task, reads how a simple model performs with them, and revises them. This repository runs ILIAD on the [TDC ADMET benchmark group](https://tdcommons.ai/benchmark/admet_group/overview/) and produces TDC-leaderboard submissions.

## How it works

For one ADMET endpoint, a session runs four LLM phases:

| Phase | What the LLM does |
|---|---|
| explore | proposes descriptor "cards": named combinations of molecular descriptors, each carrying a chemical hypothesis |
| assemble | combines the evidence into broader cards |
| refine | edits the cards that the evidence supports |
| submit | chooses one card, `SUBMIT` |

After each phase, every card is computed into a descriptor matrix and fitted with an unpenalised generalised linear model (GLM) on five stratified folds of TDC's `train_val` set. The validation results, coefficients and descriptor statistics are rendered into a prompt package that the LLM reads in the next phase. The LLM never sees the test set.

The descriptors available to the LLM are exactly those defined in its descriptor reference (`src/iliad/prompt/corpus/D_GLM/descriptor_docs/descriptor_referenceV1.md`): RDKit physicochemical, surface-area, topological and fragment descriptors, a subset of Mordred 2D descriptors, extended reduced graph (ErG) pharmacophore pairs, formal-charge and ionisation counts, and locus descriptors.

From the `SUBMIT` card, two leaderboard submissions are produced:

| Submission | Training | Runs scored by `group.evaluate_many` |
|---|---|---|
| GLM | one model per fold, each trained on that fold's training rows (four fifths of `train_val`) | 5, one per fold model, each predicting the full test set |
| CatBoost | 100% of `train_val` | 5, CatBoost seeds 1-5 |

Both follow the TDC leaderboard protocol, and each submission checks this against its own data and models before scoring (logged, and saved to `submission/compliance.json`): data from TDC's `admet_group` loader, training on `train_val` only, at least five runs, and scoring with TDC's evaluator. TDC's loader returns the test set alongside `train_val`; in the pipeline only `src/iliad/submission.py` requests or uses it, and the LLM loop discards it. One tool outside the pipeline reads it too: `analysis/lasso_selection.py`, because Table 2's test-tuned lasso row is defined by choosing a descriptor set on the test score, and the paper reports that row as a bound rather than as a leaderboard entry.

## Installation

Python 3.11.

```
git clone https://github.com/nsmoliak1/ILIAD.git
cd ILIAD
py -3.11 -m venv .venv          # Linux/macOS: python3.11 -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pip install --no-deps PyTDC==1.1.15
pip install --no-deps -e .
python setup_data.py            # downloads and checks the TDC ADMET data
```

Then put your LLM API key in `secrets/llm.key` and set `DATASET` in `config.py`.

`setup_data.py` downloads the TDC ADMET benchmark group into `data/` from TDC's own source, checks it against the version ILIAD was verified with (sha256), and unpacks it. Run it once; `main.py` reads only that local copy.

PyTDC is installed without its declared dependencies: they pin older pandas and RDKit releases and pull in large optional stacks, while the ADMET benchmark group needs only the packages already in `requirements.txt`.

`requirements.txt` pins the versions of the environment the code was verified in. Descriptor values depend on the RDKit and Mordred versions, so other versions can give different numbers.

## Usage

Set the dataset in `config.py` (`DATASET = "caco2_wang"`; all 22 keys are listed at the top of that file), then run with:

```
python main.py                                      # four LLM iterations, then the submission (needs an API key)
python main.py reproduce                            # rebuild the submission from a saved SUBMIT hypothesis, no API call
python main.py run --replay runs/<dataset>/<run>    # re-run the hypotheses of an earlier run, no API call
```

- `reproduce` uses the newest submitted hypothesis under `results/<dataset>/`, else under `runs/<dataset>/`; `--card <file>` picks a specific one.
- `--replay` needs a run folder holding `<k>_<iteration>/cards.ndjson` for the four iterations.
- A dataset key after `run` or `reproduce` overrides `DATASET`, for example `python main.py run herg`.

## Configuration

| File | Holds |
|---|---|
| `config.py` | the dataset to run, paths (data, runs, results, descriptor cache), thread limit, log level |
| `config_llm.py` | LLM base URL, model, key file, request settings |

Everything else — fold count, seeds, model settings, what each phase's prompt contains — is fixed as part of the method.

### Threads and cores

| Step | Cores used | Set by |
|---|---|---|
| Descriptor calculation (RDKit, Mordred, ErG) | 1 | fixed: Mordred must run serially, as it shares state between molecules |
| GLM fitting, VIF and other linear algebra (NumPy, SciPy, scikit-learn) | all, by default | `THREADS` in `config.py` (`None` = library default, an integer caps the BLAS/OpenMP pools) |
| CatBoost at submission (5 seeds) | all | CatBoost's own default; `THREADS` does not limit it |

No environment variables are needed. On a shared machine, set `THREADS` (for example `THREADS = 4`), and note that CatBoost will still use every core for the few seconds to minutes the submission takes. The descriptor cache matters more than threads for speed: the first run on a dataset computes every descriptor, later iterations and runs read them from `cache/`.

## LLM provider and API key

The LLM client speaks the Anthropic Messages API format, which both Anthropic and DeepSeek accept. DeepSeek is the shipped example. To use another provider, set its base URL and model in `config_llm.py`; a provider with a different API format needs its own client in `src/iliad/llm/`.

Put the key in `secrets/llm.key` (ignored by Git) or in the environment variable `ILIAD_LLM_KEY`. See `secrets/README.md`.
The paper runs used Claude Opus 5 (effort `high`, 64k output tokens) through the Claude Code command-line tool, with tools disabled and a fixed system prompt. That route is not part of this repository, and `config_llm.py` carries its model and settings as a commented block. LLM outputs are not deterministic, so a new run authors different cards from the paper's; the paper's cards are in `results/`.

## Outputs

Each run writes `runs/<endpoint>/<timestamp>/`: one folder per LLM phase with the prompt package the LLM read, its full reply, and the cards it authored, and a `submission/` folder with the SUBMIT card's validation results, test predictions, TDC scores and the trained models. See `runs/README.md`.

## Descriptor cache

Computed descriptor values are cached under `cache/`, which ships empty. See `cache/README.md`.

## Reproducibility

This repository is a refactor of the code that produced the paper runs.

Replaying a session re-runs its hypotheses with no LLM call. Replayed on one Windows machine, the paper's sessions for `caco2_wang`, `vdss_lombardo`, `ppbr_az`, `herg` and `cyp2c9_substrate_carbonmangels` reproduce the paper's TDC scores and SUBMIT fold validation scores exactly. The prompt packages are byte-identical for `caco2_wang` and `herg`; on the other three endpoints a few evidence records differ in the last digit (a distinct-value count of 865 against 863, a fold AUPRC of 0.265 against 0.266, a coefficient of about 1e-15 on a constant column), and CatBoost test predictions differ by at most 3.3e-16. The code that produced the paper runs shows the same differences on this machine, so they are platform floating-point effects and not changes to the method.

A new LLM run is not reproducible in this sense: the LLM authors different cards each time.

## Paper results

| Folder | Holds |
|---|---|
| `results/` | the 22 ADMET runs reported in the paper, one folder per endpoint: the prompt packages, the LLM replies, the authored cards and the submitted hypothesis with its scores |
| `figures/` | the data behind the paper's display items, one folder per item |
| `analysis/` | the code behind Table 2's numeric columns, the lasso rows' descriptor selection and the matched-pair direction percentages |

The fitted models and the test predictions are not included; `python main.py reproduce` rebuilds them from a submitted card. Each folder's README gives the detail.

## Tests

```
pip install pytest==9.0.2 ruff
pytest
```

## Data and attribution

The benchmark data are downloaded from Therapeutics Data Commons (TDC) at run time and are not redistributed here, although `results/` contains predictions and summaries derived from them. TDC datasets carry their own licences, mostly CC BY 4.0; cite TDC and the original dataset sources when using them.

Huang, K., Fu, T., Gao, W., Zhao, Y., Roohani, Y., Leskovec, J., Coley, C. W., Xiao, C., Sun, J., & Zitnik, M. (2021). Therapeutics Data Commons: Machine Learning Datasets and Tasks for Drug Discovery and Development. *NeurIPS Datasets and Benchmarks*.

## Citation

See `CITATION.cff`. The paper reference and the archived DOI are added on publication.

## Funding

Supported by the Engineering and Physical Sciences Research Council (EPSRC) through the University of Glasgow DTP (EP/W524359/1).

## Licence

MIT. See `LICENSE`.
