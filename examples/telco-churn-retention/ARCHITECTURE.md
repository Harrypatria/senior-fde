# Architecture

## Layers

```
data/           raw inputs (participant-visible only)
  ├─ scoring_snapshot.csv            SYS-01, SYS-02
  ├─ historical_training.csv         SYS-03
  ├─ historical_offer_experiment.csv SYS-04
  ├─ customer_month.csv              SYS-08 source
  └─ offer_catalogue.csv             SYS-05

mvp/
  ├─ normalise.py   SYS-08 usage GB->MB
  ├─ eligibility.py SYS-01, SYS-02
  ├─ classifier.py  SYS-03 baseline churn
  ├─ uplift.py      SYS-04 treatment effect
  ├─ selector.py    SYS-05 greedy budget
  ├─ manifest.py    SYS-06 replay_key, SYS-07 run_manifest
  ├─ run.py         orchestrates the above, writes all 6 deliverables
  └─ app.py         Streamlit review UI (read-only)

scripts/
  └─ verify_ola.py  the only reader of evaluation/

evaluation/       evaluator package; off-limits to mvp/
  ├─ hidden/
  ├─ ANSWER_CARD.md
  └─ score_submission.py
```

## Data flow (happy path)
1. `normalise.py` reads `customer_month.csv` and `scoring_snapshot.csv`,
   writes an in-memory frame with `usage_value_mb`.
2. `eligibility.py` runs SYS-01 on the normalised scoring snapshot. The
   excluded frame is written as `excluded_customers.csv`. The eligible frame
   passes to SYS-02; network-driven rows are peeled off to
   `service_action_queue.csv`.
3. `classifier.py` trains the baseline model on `historical_training.csv` and
   scores the eligible-non-routed frame.
4. `uplift.py` computes `(segment, offer)` uplift with a customer-level
   bootstrap CI.
5. `selector.py` picks an offer per customer under budget and emits
   `call_list.csv` with `replay_key`.
6. `manifest.py` writes `model_card.md`, `decision_report.html`, and
   `run_manifest.json` with input and output hashes.

## Determinism contract
- `random_state=42` everywhere (sklearn, bootstrap).
- Sort orders fixed (`customer_id ascending`, `expected_net descending`).
- `run_manifest.json` lists sha256 of each input and each output.
- Re-running on the same inputs produces byte-identical outputs.

## Boundary
`mvp/` must not open anything under `evaluation/`. Import-time guard: `run.py`
asserts that `os.path.exists("../evaluation/hidden")` is not reachable by any
module it imports.
