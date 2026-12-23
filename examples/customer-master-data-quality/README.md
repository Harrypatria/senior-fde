# Customer and Master Data Quality Resolution

**Senior FDE masterclass case | Use case 9**

A B2B company has customer records spread across CRM, billing, support and customer-success spreadsheets. Some records may refer to the same organisation; others only look similar. Staff need evidence-backed recommendations and safe review controls before linking or correcting records.

## Start here
1. Read `PROBLEM_STATEMENT.txt` as the customer's initial brief.
2. Read `PRD_OVERVIEW.txt` as preliminary context, not an approved specification.
3. Inspect `data/README.md` and all source CSVs.
4. Read `INSTRUCTOR_NOTES.txt` only when teaching.
5. Use `RUN_WITH_SENIOR_FDE.txt` to run the repository workflow.

## Contents
- `data/source_records.csv` — 258 synthetic source records.
- `data/candidate_pairs.csv` — 160 candidate pairs.
- `data/change_requests.csv` — 60 proposed field changes.
- `data/field_source_rules.csv` — proposed source-trust guidance.
- `evaluation/record_entity_truth.csv` — instructor-only entity mapping.
- `evaluation/pair_labels.csv` — pair-level expected relationships.
- `evaluation/change_request_labels.csv` — expected change-request dispositions.

## Important
All data is synthetic. Evaluation labels must not be loaded into runtime decision logic. The exercise can demonstrate matching, false-merge safeguards, evidence handling and auditability; it cannot establish production accuracy, legal identity or time savings.
