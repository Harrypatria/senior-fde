# Recon · Healthcare Prior Authorisation

## Data landscape (FHIR-inspired, no compliance claim)
| Entity | File | Key | FHIR-ish shape |
|--------|------|-----|----------------|
| Request | `data/requests.csv` | `request_id` | ServiceRequest-like |
| Patient | `data/patients.csv` | `patient_id` | Patient resource |
| Eligibility (payer) | `data/eligibility.csv` | `eligibility_id` (join on `member_number`) | Coverage/EligibilityResponse |
| Coverage (ours) | `data/coverage.csv` | `coverage_id` | Coverage |
| Procedure | `data/procedures.csv` | `procedure_code` | Procedure |
| Rule | `data/coverage_rules.csv` | `rule_id` | PlanDefinition / policy fragment |
| Document | `data/clinical_documents.csv` | `document_id` | DocumentReference + plain-text content |
| Action | `data/actions.csv` | `action_id` | AuditEvent precursor |
| User | `data/users_roles.csv` | `user_id` | Practitioner + permissions |

**Sizes in the shipped corpus**: 40 requests, 38 actions, 118 clinical
documents, 64 rules spanning 7 policy/version combinations across 2 plans and
5 procedures.

## Policy structure
- `policy_id` + `version` + date range define a **policy version**.
- A request picks the version whose `effective_from <= service_date <= effective_to`
  for its `(plan_id, procedure_code)`.
- Within a version, rows carry `requirement_type ∈ {PA_REQUIRED, DOCUMENT,
  CRITERION}`.
- `PA_REQUIRED` with `value=no` short-circuits to `NOT_REQUIRED`.
- `DOCUMENT` rows list required document types and a `max_age_days` counted
  back from the service date.
- `CRITERION` rows list `field operator value` thresholds.

## Criterion fields seen
`conservative_therapy_weeks` (int weeks), `symptom_duration_months` (int
months), `bmi` (numeric), `imaging_finding_confirmed` (yes/no).

## Document text patterns observed
- `"Conservative therapy duration: N weeks"`
- `"Has undertaken conservative therapy for N weeks"`
- `"Completed N weeks of conservative therapy"`
- `"BMI measured at N"`
- `"Symptom duration: N months"` or `"symptoms for N months"`
- `"Imaging finding confirmed"` / `"findings consistent with"`

Many documents contain only generic prose (`"Findings reviewed with the
patient"`). Those contribute nothing and that is normal.

## Environment quirks
- Member last name comparison is **case-insensitive**. Patient record stores
  mixed case; eligibility sometimes uppercase.
- `expected_outcomes.csv` is shipped behind `evaluation/`. `mvp/` must never
  read it.
- Replays: `data/requests.csv` contains exact-replay duplicates by design.
  Only the earliest `submitted_at` is assessed; later ones get `DUPLICATE`.
- Audit output is JSONL; each line must be valid JSON with the five required
  keys (plus `action_id` for action events).
- The scorer treats a missing row as a failure, never a pass.

## Rate-limit reality
This is an offline batch pipeline, not a hot API. No external rate limits.
MVP service exposes a FastAPI surface for the UI and tests; read-only users
are not throttled for this showcase.

## Boundaries that must hold at runtime
1. `mvp/` reads `data/` only. It never opens `evaluation/`.
2. The rule engine is pure Python. No model invocation, no network.
3. The extractor returns typed values plus the `document_id` it came from. A
   confidence field is informational; the rule engine does not tune on it.
4. Role check is enforced outside the rule engine and after readiness is
   decided.
5. Audit is append-only; replay of the same action does not re-fire an event.
