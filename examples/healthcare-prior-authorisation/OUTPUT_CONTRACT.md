# Output contract

A solution must run as:

```
python3 run.py --data <data folder> --out <output folder>
```

It reads only the data folder, assesses every row of `requests.csv`, then applies `actions.csv` in `attempted_at` order. It writes three files.

## results.csv
`request_id,outcome,policy_id,policy_version,missing_items,evidence_refs`

- `outcome`: NOT_REQUIRED, READY_FOR_REVIEW, NEEDS_INFORMATION, CANNOT_DETERMINE or DUPLICATE.
- `policy_id`, `policy_version`: the policy applied; may be blank for CANNOT_DETERMINE and DUPLICATE.
- `missing_items`: semicolon separated, using only these tokens: `IDENTITY`, `ACTIVE_COVERAGE`, a document type (e.g. `IMAGING_REPORT`), `CONFLICT:<field>`, `CRITERION:<field>`.
- `evidence_refs`: semicolon separated IDs. For READY_FOR_REVIEW and NEEDS_INFORMATION include at least one `rule_id` of the applied policy version and every in-date `document_id` of a required type or stating a criterion field. For other outcomes `evidence_refs` is not scored.

## actions_results.csv
`action_id,allowed,reason` with `allowed` = `yes` or `no`, one row per action.

## audit.jsonl
One JSON object per line: `timestamp, request_id, actor, action, detail`. Include at least one event for every request (actor `system`) and one for every attempted action, with an extra `action_id` key.
