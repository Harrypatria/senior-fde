# Plan

## Wave 1 - Data and boundary (SYS-01, SYS-03 part 1)
- [x] load.py: read csvs from data/, join scoring_device_signals on
      transaction_id, hard-fail if any path touches evaluation/.
- [x] classifier.py: feature allowlist + forbid list; raise on violation.

## Wave 2 - Classifier (SYS-03 part 2)
- [x] chronological split: train event_month <= 2025-09, test 2025-10.
- [x] sklearn Pipeline with ColumnTransformer + LogisticRegression.
- [x] report ROC-AUC and PR-AUC on the test slice.

## Wave 3 - Scoring and selection (SYS-02, SYS-04, SYS-05, SYS-06)
- [x] scorer.py: compute expected_net = p*amount*0.65 - 6 - (1-p)*2.
- [x] selector.py: filter expected_net >= 0, rank, cap at 180.
- [x] reasons.py: SYS-06 code map from transaction fields.
- [x] replay_key = f"fraud-review:2025-11:{transaction_id}".

## Wave 4 - Manifest, diagnostics, viewer (SYS-07, SYS-08)
- [x] manifest.py: sha256 of every input csv and every output file.
- [x] model_card.md: subgroup tables by tier, channel, merchant_category,
      country_mismatch; precision and share; SPARSE flag below 30 rows.
- [x] app.py: Streamlit viewer, shadcn theme.

## Wave 5 - Verification and handoff
- [x] scripts/verify_ola.py: OLA-1..OLA-8 PASS rows + 2 negative tests.
- [x] VERIFICATION.md generated from harness output.
- [x] HANDOFF.md.
