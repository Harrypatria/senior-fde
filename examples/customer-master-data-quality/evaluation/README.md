# Evaluation files — instructor and verification use

These files contain synthetic expected outcomes and must remain separate from runtime logic.

- `record_entity_truth.csv`: source record to synthetic canonical entity mapping.
- `pair_labels.csv`: expected same_entity / different_entity relationship for candidate pairs.
- `change_request_labels.csv`: expected disposition for change requests.

Keep development and holdout rows separate. Report pair precision, recall, false positives, false negatives and false-merge count. For change requests, show a confusion matrix and per-class counts. A synthetic gold label is not legal proof of customer identity. Inspect label quality before treating results as acceptance evidence.
