# Data dictionary and profiling notes

All records are synthetic. No real customer or contact details are used.

## Row counts (recheck before quoting)
- source_records.csv: 258
- candidate_pairs.csv: 160
- change_requests.csv: 60
- field_source_rules.csv: 8

## source_records.csv
One row per source-system customer record. Key fields:
- `source_record_id`: stable exercise ID.
- `source_system`: CRM, BILLING, SUPPORT or CS_SPREADSHEET.
- `source_customer_id`: identifier assigned by that source.
- `customer_name`, `trading_name`: names as recorded.
- `website_domain`, `contact_email`, `phone`: contact/identity clues; may be missing.
- `address_line_1`, `city`, `postcode`, `country`: address fields.
- `tax_identifier`: synthetic ID; may be missing.
- `annual_value_usd`: illustrative value, may be missing.
- `account_status`, `record_owner`, `created_at`, `updated_at`, `source_notes`.

## candidate_pairs.csv
Candidate record pairs for review. Contains IDs and candidate reason, not expected relationship.

## change_requests.csv
A proposed change to one field. Includes current/proposed value and evidence type/reference. The evidence may be strong, informal or insufficient.

## field_source_rules.csv
Initial field-source guidance. These are assumptions for discovery, not approved customer policy.

## Evaluation labels
See `../evaluation/README.md`. Never expose gold labels to the runtime matching or correction logic.

## Deliberate data conditions
Name variants; missing fields; cross-system records; distinct but similar names; address variation; inconsistent source coverage; and mixed-quality evidence for changes.

## Cautions
- A similar name or shared domain is not proof of identity.
- Different addresses may be multiple sites.
- Missing identifiers are not evidence either way.
- Conflicting tax identifiers require review.
- Do not use annual value as an identity feature.
- Preserve original values and source lineage.
- Profile the data and challenge labels before scoring.
