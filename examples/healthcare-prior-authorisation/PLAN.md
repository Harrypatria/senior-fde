# Plan · Healthcare Prior Authorisation

## Wave 1 — Rule engine core (SYS-01, SYS-02, SYS-03)
- W1.1 `mvp/rules.py` CSV loaders and typed records.
- W1.2 SYS-01 identity + coverage evaluator with reason codes.
- W1.3 SYS-02 duplicate detector (earliest `submitted_at` wins).
- W1.4 SYS-03 policy-version selector by (plan, procedure, service_date).

## Wave 2 — Document and criterion evaluation (SYS-04, SYS-05, SYS-06)
- W2.1 SYS-04 document gate (type + patient + date window).
- W2.2 SYS-05 regex extractor for `conservative_therapy_weeks`,
  `symptom_duration_months`, `bmi`, `imaging_finding_confirmed`.
- W2.3 SYS-06 criterion evaluator, conflict detection (R6), unmet listing (R7),
  final outcome assignment (R8).

## Wave 3 — Action gate and audit (SYS-07, SYS-08)
- W3.1 SYS-07 role + permission + sequencing checks for view/approve/submit.
- W3.2 SYS-08 append-only JSONL writer with the five-key schema.

## Wave 4 — Entry points and UI
- W4.1 `mvp/run.py` CLI (`--data`, `--out`) satisfying OUTPUT_CONTRACT.md.
- W4.2 `mvp/main.py` FastAPI read-only surface with role-scoped envelopes.
- W4.3 `mvp/app.py` four-tab Streamlit viewer, same engine modules.

## Wave 5 — Evidence (SYS-01..08 end-to-end)
- W5.1 `scripts/verify_ola.py` in-process harness: runs `run.py`, runs
  `evaluation/score.py`, writes `VERIFICATION.md` with `[PASS]`/`[FAIL]` rows
  for OLA-1..OLA-7 and the role-scoped negative test.
