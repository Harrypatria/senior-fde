# Architecture

## Layers
1. **Data loading** (`mvp/load.py`): reads CSVs from `data/`, joins device
   signals on transaction_id, forbids any file under `evaluation/`.
2. **Classifier** (`mvp/classifier.py`): sklearn Pipeline. Column allowlist
   and explicit forbid list; raises if a forbidden column is present.
3. **Scorer** (`mvp/scorer.py`): applies SYS-04 expected net value formula
   to every scored row.
4. **Selector** (`mvp/selector.py`): filters `expected_net >= 0`, ranks by
   expected net desc then transaction_id asc, caps at 180.
5. **Reason codes** (`mvp/reasons.py`): one rule set, mapping columns to
   human-readable codes per SYS-06.
6. **Manifest** (`mvp/manifest.py`): sha256 of inputs and outputs, sklearn
   version, seed, classifier identity.
7. **Viewer** (`mvp/app.py`): Streamlit read-only view, shadcn theme shared
   with other showcases.

## Boundaries
- `mvp/` imports nothing outside stdlib + pandas + numpy + sklearn + streamlit.
- `scripts/verify_ola.py` is the sole consumer of `evaluation/hidden/`.
- `data/` is read-only at runtime; the mvp writes exclusively to `mvp/out/`.

## Determinism
- Random seed 42 applied to classifier, numpy, python random.
- Queue sorted by (expected_net_value desc, transaction_id asc) for stable
  ordering.
- Manifest written with sort_keys=True so two reruns produce identical JSON.
