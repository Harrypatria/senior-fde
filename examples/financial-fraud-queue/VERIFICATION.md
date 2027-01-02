# Verification

Produced by `python scripts/verify_ola.py`.
Every row was computed from the files `mvp/run.py` wrote; no numbers typed by hand.

## Results

Overall: [PASS]

```
  [PASS] REQ-01 / OLA-1: {'target': 'no customer-action columns in investigation_queue.csv', 'pass': True, 'forbidden_columns': []}
  [PASS] REQ-02 / OLA-2: {'target': 'queue size <= 180', 'pass': True, 'queue_size': 155}
  [PASS] REQ-03 / OLA-3: {'target': 'roc_auc >= 0.70 and pr_auc >= 0.10', 'pass': True, 'roc_auc': 0.7359, 'pr_auc': 0.1138, 'n_test': 8152}
  [PASS] REQ-04 / OLA-4: {'target': 'all selected rows have expected_net_value_myr >= 0', 'pass': True, 'rows_below_zero': 0}
  [PASS] REQ-05 / OLA-5: {'target': 'unique replay_key; prefix fraud-review:2025-11:', 'pass': True, 'duplicates': 0, 'prefix_ok': True, 'queue_sha256': '8a6c7aded5624f4a'}
  [PASS] REQ-06 / OLA-6: {'target': 'every queue row has reason_codes', 'pass': True, 'rows_without_codes': 0}
  [PASS] REQ-07 / OLA-7: {'target': 'manifest has all declared fields', 'pass': True, 'missing_fields': [], 'n_input_hashes': 4, 'n_output_hashes': 4}
  [PASS] REQ-08 / OLA-8: {'target': 'model_card.md has 4 subgroup tables', 'pass': True, 'sections_present': {'By customer_tier': True, 'By channel': True, 'By merchant_category': True, 'By country_mismatch': True}, 'sparse_flag_present': True}
  [PASS] N-1 / negative: {'target': 'mvp code does not touch evaluation/', 'pass': True, 'hits': []}
  [PASS] N-2 / negative: {'target': 'no forbidden column in classifier allowlist', 'pass': True, 'leaked': []}
```