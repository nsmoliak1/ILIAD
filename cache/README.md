# cache

On-disk cache of computed descriptor values, shipped empty. Descriptors are computed on first use and written here, so later runs on the same endpoint skip the computation.

- One cache per endpoint, keyed by molecule (endpoint, Drug_ID, SMILES) and descriptor expression.
- Values are written once and never overwritten.
- A manifest records the cache format and the RDKit and Mordred versions. If they differ from the installed versions, the cache refuses to load; delete this folder's contents to rebuild it.

Disable or relocate the cache in `config.py`.
