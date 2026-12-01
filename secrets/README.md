# secrets

Put your LLM API key here as a single-line text file. Everything in this folder except this README is ignored by Git.

The file name is set by `LLM_KEY_FILE` in `iliad/config_llm.py` (default `secrets/llm.key`). If the file is absent, the key is read from the environment variable `ILIAD_LLM_KEY`.

A key is only needed for `python -m iliad run`. `python -m iliad reproduce` and the tests make no LLM calls.
