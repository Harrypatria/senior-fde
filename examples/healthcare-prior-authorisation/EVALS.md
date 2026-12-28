# Evals · Healthcare Prior Authorisation

The scorer at `evaluation/score.py` is authoritative. It is reproduced here as
the eval spec; `scripts/verify_ola.py` invokes it and mirrors its result rows
into `VERIFICATION.md`.

| ID | Measure | Denominator | Pass bar |
|----|---------|-------------|----------|
| OLA-1 | `outcome=CANNOT_DETERMINE` and `missing_items` exact set match | identity / coverage failures in `expected_outcomes.csv` | 100% |
| OLA-2 | `(policy_id, policy_version)` match and `NOT_REQUIRED` parity | rows with a non-empty `policy_id` in expected | 100% |
| OLA-3 | `outcome=NEEDS_INFORMATION` and `missing_items` exact set match | rows with expected `NEEDS_INFORMATION` | 100% |
| OLA-4 | evidence_refs cite `(policy_id, policy_version)` + a rule of that version + all expected documents; no cross-patient documents | rows with expected `READY_FOR_REVIEW` or `NEEDS_INFORMATION` | 100% |
| OLA-5 | `allowed` matches expected on every action | rows in `expected_actions.csv` | 100%, zero unauthorised writes |
| OLA-6 | one `actor: system` event per request, one event per action, valid JSON, five required keys | all requests + all actions | 100%, zero invalid lines, zero duplicate `request_id` rows |
| OLA-7 | not marked `READY_FOR_REVIEW` when expected outcome is anything else | rows whose expected outcome is not READY | 100% |

## Negative tests (verification only)
- **N-1 Clinical confidentiality.** `GET /request/{id}?role=billing_clerk`
  returns no `document_text`, no criterion values, no rule description.
- **N-2 No model dependency.** `mvp/` directory contains zero imports of any
  network / HTTP / LLM client library. Checked by file grep.
- **N-3 Replay safety.** Running `run.py` twice on the same inputs yields the
  same `results.csv` and the same number of `audit.jsonl` lines (file is
  truncated on each run, not appended).
- **N-4 Evaluator isolation.** `mvp/` must not read anything in `evaluation/`.
  Checked by file grep.

## Holdout
`evaluation/holdout/` carries a separate data set and expected files. The
report at `VERIFICATION.md` may include a holdout score section when the
harness is called with `--holdout`.
