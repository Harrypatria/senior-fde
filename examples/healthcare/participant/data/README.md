# Data dictionary (all synthetic)

| File | One row per | Key columns |
|---|---|---|
| patients.csv | patient (provider system) | patient_id, names, date_of_birth |
| coverage.csv | coverage as recorded by the provider | patient_id, member_number; may disagree with the payer |
| eligibility.csv | payer eligibility record | eligibility_id, member_number, member name and date of birth, plan, dates, status |
| procedures.csv | procedure | procedure_code (synthetic, not CPT) |
| coverage_rules.csv | one rule of a policy version | rule_id, policy_id, version, effective dates, plan_id, procedure_code, requirement_type (PA_REQUIRED, DOCUMENT, CRITERION), document_type, field, operator, value, max_age_days |
| clinical_documents.csv | document | document_id, patient_id, document_type, document_date, text |
| requests.csv | prior authorisation request | request_id, submitted_at, patient_id, member_number, plan_id, procedure_code, requested_service_date |
| users_roles.csv | user | role, permissions, active |
| actions.csv | attempted action | action_id, request_id, user_id, action (approve, submit, view_clinical), attempted_at |

Criterion fields: conservative_therapy_weeks, symptom_duration_months, bmi, imaging_finding_confirmed (yes/no). Their values appear only in document text. Wording varies between documents, and later data may phrase the same facts differently.
