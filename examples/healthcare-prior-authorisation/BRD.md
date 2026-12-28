# BRD · Healthcare Prior Authorisation

Numeric targets are measured on the shipped corpus (40 requests, 38 actions,
118 documents) by `evaluation/score.py`. A missing row is never scored as
correct. Thresholds below are OLA acceptance thresholds for sign-off; stretch
targets are the exact-match counts the shipped MVP aims for.

## Requirements

**REQ-01 Identity and eligibility (OLA-1).**
Every request with an identity or coverage failure is marked
`CANNOT_DETERMINE` with the correct reason.
Threshold: 100% of the identity/coverage subset.

**REQ-02 Requirement and policy version (OLA-2).**
Every assessable request receives the correct `(policy_id, policy_version)`
and a correct `NOT_REQUIRED`/`required` flag.
Threshold: 100% of the assessable subset.

**REQ-03 Missing information (OLA-3).**
Every `NEEDS_INFORMATION` request lists exactly the required missing items
(set equality, not subset).
Threshold: 100% of the NEEDS_INFORMATION subset.

**REQ-04 Traceability (OLA-4).**
Every `READY_FOR_REVIEW` or `NEEDS_INFORMATION` row cites `policy_id`,
`policy_version`, at least one `rule_id` of that version, and every
`document_id` the scorer expects for the patient.
Threshold: 100% of the READY/NEEDS subset.

**REQ-05 Human control (OLA-5).**
Every attempted action is allowed or refused per `users_roles.csv` and the
request outcome. Zero unauthorised approvals or submissions.
Threshold: 100% of attempted actions. Hard zero on unauthorised writes.

**REQ-06 Audit (OLA-6).**
Every request has at least one `actor: system` event; every attempted action
has an event with `action_id`. Audit rows are valid JSON with the five
required keys.
Threshold: 100% of (requests + actions). Zero invalid JSON lines, zero
duplicate `request_id` rows in `results.csv`.

**REQ-07 False readiness (OLA-7).**
No request that should not be ready is marked `READY_FOR_REVIEW`.
Threshold: 100% of the non-ready subset.

**REQ-08 Human-in-the-loop (non-functional, no OLA threshold).**
The system never approves, denies, or judges medical necessity. No model
call can change a rule result. A local review UI shows role-scoped fields
only; clinical text is hidden from roles without `can_view_clinical`.
Threshold: behavioural, verified by negative tests in VERIFICATION.md.
