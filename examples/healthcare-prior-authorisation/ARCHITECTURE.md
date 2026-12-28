# Architecture · Healthcare Prior Authorisation

## Shape
Offline batch pipeline + thin local FastAPI read surface + Streamlit review UI.
All deterministic, all local, standard library only for the required `run.py`.

```
data/*.csv ──> run.py ──> out/results.csv
                       └─> out/actions_results.csv
                       └─> out/audit.jsonl
                                 │
                                 └─> Streamlit review UI (mvp/app.py)
                                 └─> FastAPI read-only API (mvp/main.py)
                                 └─> scripts/verify_ola.py + evaluator/score.py
```

## Module boundaries
- `mvp/run.py` — CLI entry. Reads `--data <dir>`, writes `--out <dir>`. The
  OUTPUT_CONTRACT entry point.
- `mvp/rules.py` — pure functions: identity, duplicate, policy selection,
  document gate, criterion evaluator, outcome assignment.
- `mvp/extractor.py` — regex-only text extractor. No model. Named functions
  per field. Each returns `(value, document_id, confidence, pattern_hit)`.
- `mvp/action_gate.py` — deterministic action authorisation on top of outcomes.
- `mvp/audit.py` — append-only JSONL writer.
- `mvp/main.py` — read-only FastAPI (`/results`, `/actions`, `/audit`,
  `/request/{id}` with role query param for the viewer).
- `mvp/app.py` — four-tab Streamlit viewer (Overview, Requests, Actions,
  Audit). Reuses `rules`, `action_gate`, `extractor`, `audit` modules so the
  numbers in the UI are the same ones the CLI and the harness produce.
- `scripts/verify_ola.py` — in-process harness: runs `run.py`, runs
  `evaluation/score.py`, parses the output, writes `VERIFICATION.md`.

## Determinism
No randomness. No network. No model. No API key. All outputs are a pure
function of `data/` and the source code. Rerunning on the same input must
produce byte-identical `results.csv` and `actions_results.csv`.

## Safe replay
Duplicate requests (same patient / procedure / service date) short-circuit
at SYS-02 with `outcome=DUPLICATE` before any rule evaluation. Re-running
the pipeline on the same inputs produces the same output set; the audit
writer truncates at the start of each run so replays never multiply events.

## Role-scoped access (UI)
The FastAPI surface accepts `?role=<role>`. For roles without
`can_view_clinical`, the response object omits `document_text`, extracted
criterion values, and the full rule description — leaving only the
request-level decision envelope that the role is allowed to see. This is
enforced by `app.py` and asserted by a negative test in VERIFICATION.md.
