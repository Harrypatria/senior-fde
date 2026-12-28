# SRD · Healthcare Prior Authorisation

Traces every REQ in BRD.md to one or more SYS-XX components. Every SYS listed
here is scheduled in PLAN.md.

## System components

**SYS-01 Identity & coverage resolver** (satisfies REQ-01).
Joins `requests.member_number` to `eligibility.member_number`; compares
`member_date_of_birth` to `patients.date_of_birth` and `member_last_name`
case-insensitively; checks `status == ACTIVE`, `plan_id` match and
`eligibility_start <= service_date <= eligibility_end`. On any miss:
`outcome=CANNOT_DETERMINE` with a reason code in `missing_items`.

**SYS-02 Duplicate detector** (satisfies REQ-01, supports R1).
Groups `(patient_id, procedure_code, requested_service_date)`, flags all but
the earliest `submitted_at` as `outcome=DUPLICATE`. Earliest is assessed.

**SYS-03 Policy-version selector** (satisfies REQ-02).
For each assessable request, selects the rule set whose
`(plan_id, procedure_code, effective_from..effective_to)` contains the
service date. Emits `(policy_id, policy_version)` and the rule subset.

**SYS-04 Document gate** (satisfies REQ-03 document half).
For each `DOCUMENT` rule in the applicable version, checks that a document
exists for the patient of the required type dated no later than submission
and within `max_age_days` of the service date. Emits missing document-type
codes.

**SYS-05 Text extractor** (satisfies REQ-03 criterion half).
Regex-only, offline, no API key. Produces `(field, value, document_id,
confidence)` records from in-date documents for the fields observed in
coverage rules: `conservative_therapy_weeks`, `symptom_duration_months`,
`bmi`, `imaging_finding_confirmed`. Confidence is informational; the rule
engine does not use it.

**SYS-06 Criterion evaluator** (satisfies REQ-03, REQ-04, REQ-07).
Compares extracted values against each `CRITERION` row with the stated
operator. Emits conflicting fields (R6) when in-date docs disagree, unmet
field names (R7), and a traceability pack: `policy_id`, `policy_version`,
rule_ids applied, and the `document_id`s used.

**SYS-07 Action gate** (satisfies REQ-05).
For each row of `actions.csv` in `attempted_at` order: load the actor from
`users_roles.csv` (must be `active`), check the required permission for the
action (`approve` needs `can_approve` + outcome `READY_FOR_REVIEW`; `submit`
needs `can_submit` + a prior allowed `approve` by a **different** user on the
same request; `view_clinical` needs `can_view_clinical`). Emits `allowed:
yes|no` into `actions_results.csv`. Never writes to the rule engine's state.

**SYS-08 Audit writer** (satisfies REQ-06).
Appends one `actor: system` JSONL event per request (with the assigned
outcome) and one event per attempted action (with `action_id` and allowed
flag). All lines validate against the five-key schema. File is append-only.

## REQ-08 Human-in-the-loop guard (behavioural)
Spans SYS-05, SYS-06, SYS-07 and the review UI. SYS-05's extractor is
regex-only with no network path; SYS-06's rule engine is pure Python with no
dependency on extractor confidence; SYS-07 lives downstream of outcome
assignment and cannot modify it. The Streamlit review UI redacts clinical
fields for roles without `can_view_clinical`. These invariants are asserted
by negative tests N-1..N-4 in EVALS.md.

## Rate-limit consistency
This is an offline batch pipeline. No external rate limit applies. The
`mvp/run.py` entry is single-threaded and deterministic; the FastAPI
`mvp/main.py` surface used by the review UI serves only local reads.
