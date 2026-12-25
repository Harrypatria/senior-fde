# Recon · Invoice Capture Ontology and Environment

## Domain vocabulary (OT/IT alignment)
| Term | Owner | Meaning in this system |
|------|-------|------------------------|
| invoice_id | AP intake | Local tracking id; one per submission (replays carry distinct ids). |
| invoice_number | Supplier | Supplier-authoritative key; ERP uniqueness is on this. |
| supplier_id / legal_name / common_name | Supplier master | legal_name matches contract; common_name matches invoice face. |
| po_number | Procurement | PO reference; may be missing on some invoices. |
| subtotal / tax_amount / stated_total | Finance | Accounting fields; invariant: lines_sum + tax ~ stated_total. |
| confidence | Pipeline | High / medium / low signal from extraction completeness. |
| needs_human_review | Policy | Boolean set when high-value OR low-confidence OR mismatch OR no-PO. |
| posting_status | ERP | pending / approved / posted / blocked / duplicate. |

## Invariants
- **I-1** `sum(line_amount) + tax_amount` must equal `stated_total` within tolerance 0.05.
- **I-2** `invoice_number` is unique per supplier within the ERP; a second
  attempt with the same `(supplier_id, invoice_number)` must not create a
  second posting.
- **I-3** `total >= high_value_threshold` forces human review regardless of
  extraction confidence.
- **I-4** `confidence == "low"` forces human review regardless of totals.
- **I-5** Missing `po_number` on an invoice downgrades confidence to at most
  "medium" and forces human review.
- **I-6** Every processed invoice must produce exactly one audit row.

## Policy constants
- `TOLERANCE = 0.05` (arithmetic check).
- `HIGH_VALUE_THRESHOLD = 10_000.00` (currency-neutral for sample; FX out of scope).
- `ERP_RATE_LIMIT = 30 req / min` (external ceiling, shared across clients).
- `WORKER_RATE = 20 req / min` (internal self-limit below the ceiling).

## Environment quirks
- ERP rejects duplicates by throwing an error; the client must not retry.
- PDFs vary: clean digital / scanned / multi-page / shifted table / missing tax.
- Currency on the sample is USD / EUR / GBP; no FX conversion attempted.
- The three `-REPLAY` ids are an intentional duplicate-handling test.

## Data quality observations
- INV-3006 is a known arithmetic mismatch (lines + tax != stated_total).
- INV-3024 has tax_amount = 0 on the face of the invoice — tax inconsistency.
- INV-3017 has no PO reference.
- INV-3012 is a low-contrast scan; INV-3009 carries a handwritten margin note.

## Out of scope reaffirmed
Live ERP credentials, multi-currency FX, supplier dispute automation, model
training, handwritten-only invoices.
