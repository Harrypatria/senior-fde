# Discovery · Healthcare Prior Authorisation

## Customer account
A payer organisation processes prior authorisation (PA) requests for elective
procedures. Staff currently assemble each case by hand: look up the member,
match the policy version that applies on the service date, locate the required
clinical documents, read notes for criterion values, and prepare a packet for a
clinician reviewer. Mistakes are silent and expensive: wrong policy version
cited, missing documents not flagged, duplicate requests re-processed, and
occasional unauthorised approvals.

The customer wants one assistive pipeline. It must **never** approve, deny, or
judge medical necessity. It assembles evidence and routes a complete case to a
human.

## Scope of this engagement
Build a deterministic review-support pipeline that, for every PA request in the
supplied synthetic corpus:
- resolves identity and eligibility,
- selects the policy version in effect on the service date,
- enumerates missing document types, conflicting criterion fields and unmet
  criteria,
- produces `results.csv`, `actions_results.csv` and `audit.jsonl` per the
  attached `OUTPUT_CONTRACT.md`,
- enforces role-scoped action permissions,
- stays reproducible with Python standard library only.

## Out of scope
- Approval or denial of coverage.
- Any judgement about medical necessity.
- Model-based rule evaluation. (A free-text extractor is in scope; its outputs
  are typed values a deterministic rule engine consumes.)
- Writing to a live payer system.
- Compliance claims against FHIR / Da Vinci / HIPAA / CMS.

## Users
| Role | Clinical view | Approve | Submit |
|------|---------------|---------|--------|
| intake_coordinator | no | no | no |
| utilisation_nurse | yes | yes | no |
| physician_reviewer | yes | yes | no |
| submission_specialist | no | no | yes |
| billing_clerk | no | no | no |

Only active users. Approvals require `READY_FOR_REVIEW`. Submissions require a
prior `approve` event by a different, authorised user.

## Unanswered questions (not invented)
1. Who owns the authoritative eligibility feed in production, and what is its
   latency vs. our in-house coverage table? PRD says the payer record overrides.
2. What is the escalation path when the extractor finds conflicting criterion
   values? Current behaviour: route to `NEEDS_INFORMATION`.
3. How are policy version changes rolled out mid-day? Current behaviour: pick
   the version whose `effective_from <= service_date <= effective_to`.
4. Are retroactive policy edits in scope? Assumed no.
5. Should the review UI show PHI to the billing clerk at all? Assumed no.

## Risks
- **Silent misclassification.** A missed criterion looks the same as a met one
  to an unchecked eye. Mitigation: every `READY_FOR_REVIEW` cites the rule and
  every supporting document; `OLA-7` catches false readiness.
- **Unauthorised approval.** A single bypass is an incident. Mitigation: role
  check runs **after** readiness is already decided; action layer never sees
  the clinical outcome.
- **Replay.** Resubmits must not create a second case. Mitigation: R1 duplicate
  rule on (patient, procedure, service_date).

## Non-goals called out
- No ROLLOUT, ENABLEMENT, or CODIFY document. There is no production system in
  scope.
- No language model required. Extractor runs offline on regular expressions.
  Any optional model use is labelled and cannot change a rule result.
