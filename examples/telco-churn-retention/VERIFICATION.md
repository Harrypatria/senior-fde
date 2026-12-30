# Verification

Produced by `python scripts/verify_ola.py`. Every row runs the MVP, reads the submission it wrote, and (for OLA-1 and OLA-2) cross-checks against `data/scoring_snapshot.csv`.

## Build run

- `python -m examples.telco-churn-retention.mvp.run` exit 0
## OLA Scorecard

```
REQ-01 / OLA-1     PASS   {'target': '100% of policy-flag customers excluded; 0 leakage to call list', 'expected_excluded': 1605, 'excluded_rows': 1605, 'missing_from_excluded': [], 'leaked_to_call_list': [], 'pass': True}
REQ-02 / OLA-2     PASS   {'target': '100% of network-driven eligible routed; 0 discounts to them', 'queued': 113, 'expected': 113, 'missing_from_queue': [], 'discounted': [], 'pass': True}
REQ-03 / OLA-3     PASS   {'target': 'classifier AUC >= 0.55', 'auc': 0.7561823099116589, 'brier': 0.08571821499968411, 'n_train': 45000, 'n_test': 10000, 'pass': True}
REQ-04 / OLA-4     PASS   {'target': 'per-segment uplift with 95% CI reported', 'missing_columns': [], 'pass': True}
REQ-05 / OLA-5     PASS   {'target': '0 budget overspend; <= MYR 18,000', 'spent_myr': 453.0, 'budget_myr': 18000.0, 'n_contacts': 20, 'pass': True}
REQ-06 / OLA-6     PASS   {'target': '0 duplicate replay keys; byte-identical rerun', 'duplicates': 0, 'n_rows': 20, 'rerun_byte_identical': True, 'pass': True}
REQ-07 / OLA-7     PASS   {'target': 'run_manifest.json present with every declared field', 'missing_fields': [], 'n_input_hashes': 4, 'n_output_hashes': 5, 'pass': True}
REQ-08 / OLA-8     PASS   {'target': 'usage unit change detected', 'units_seen': ['GB', 'MB'], 'pass': True}
```

## Negative tests (SRD invariants)

- [PASS] N-1 mvp/ has no references to evaluation/
- [PASS] N-2 feature allowlist excludes post-decision fields

## Overall

[PASS] All OLA rows PASS.
