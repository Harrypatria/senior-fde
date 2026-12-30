# Plan

Atomic waves. Each wave lands with tests before the next starts.

## Wave 1 - normalise and eligibility (SYS-01, SYS-02, SYS-08)
- `mvp/normalise.py`: GB->MB converter; raises on unknown unit.
- `mvp/eligibility.py`: consent / vulnerability / open-complaint filter;
  network-driven router at `>= 100` outage minutes.
- Tests: synthetic rows show correct exclusion reasons and router split.

## Wave 2 - classifier (SYS-03)
- `mvp/classifier.py`: sklearn `Pipeline(ColumnTransformer + LogisticRegression)`.
- Feature allowlist constant; post-decision names forbidden.
- Time-held split: train on `month in Jan-Sep 2025`, test on `Oct-Nov 2025`.
- Report AUC and Brier calibration.

## Wave 3 - uplift (SYS-04)
- `mvp/uplift.py`: customer-level aggregation then `(segment, offer)` means.
- 300-iter customer-id bootstrap for 95% CI.
- Mark `inconclusive` when CI straddles zero.

## Wave 4 - selector and manifest (SYS-05, SYS-06, SYS-07)
- `mvp/selector.py`: greedy pick under MYR 18,000.
- `mvp/manifest.py`: sha256 hashes, run_manifest, model_card, decision_report.
- Verify `len(call_list) == n unique replay_keys`.

## Wave 5 - verification harness
- `scripts/verify_ola.py`: runs `mvp/run.py`, then reads `evaluation/hidden/`
  and the submission to compute each OLA row.
- Writes `VERIFICATION.md` as [PASS] / [FAIL] rows.

## Wave 6 - review UI and handoff
- `mvp/app.py`: Streamlit viewer (read-only tabs: OLA Scorecard, Call List,
  Excluded, Service Queue, Model Card).
- `HANDOFF.md`: how to run, what each file means, where the boundary is.
- `README.md`: Without / With senior-fde framing + screenshot.
