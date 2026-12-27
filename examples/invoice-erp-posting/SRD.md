# System Requirements · Invoice Capture Pipeline

Numeric policy constants: `TOLERANCE = 0.05`, `HIGH_VALUE_THRESHOLD = 10_000.00`,
`ERP_RATE_LIMIT = 30 req / min` (external ceiling), `WORKER_RATE = 20 req / min`
(internal self-limit).
All monetary amounts are parsed with `decimal.Decimal` and stored and compared
as integer cents (`*_cents` columns), so `TOLERANCE` is applied as 5 cents and
`HIGH_VALUE_THRESHOLD` as 1,000,000 cents.

## Contracts

### SYS-01 Extraction service (satisfies REQ-01)
Input: an invoice record (invoice_id, supplier_id, invoice_number, invoice_date,
po_number, currency, subtotal, tax_amount, stated_total, layout_notes).
Output: a canonical `ExtractedInvoice` with the same fields plus a
confidence tier. Confidence rules:
- `low` if layout_notes contains `scanned low contrast` / `handwritten` or
  tax_amount is missing on the face;
- `medium` if layout_notes contains `shifted` / `multi-page` / `scanned`
  or po_number is absent;
- `high` otherwise.

### SYS-02 Arithmetic check (satisfies REQ-02)
`arith_ok = abs(sum(line_amount) + tax_amount - stated_total) <= TOLERANCE`.
When false the invoice is tagged `amount_mismatch` and routed to review.

### SYS-03 PO matcher (satisfies REQ-03)
Looks up `po_number` in the PO master. Produces one of:
`match_po`, `partial_po`, `no_po_found`. Compares PO.total_amount to
stated_total; a delta over tolerance tags `po_amount_variance`.

### SYS-04 Review router (satisfies REQ-04)
`needs_human_review = (stated_total >= HIGH_VALUE_THRESHOLD) OR
(confidence == "low") OR (not arith_ok) OR (po_match_status == "no_po_found")`.
Sets `approval_status = pending` and emits the controlling reason.

### SYS-05 Idempotent ERP write (satisfies REQ-05)
Primary key in the `erp_postings` table is `(supplier_id, invoice_number)`
with a UNIQUE constraint. The write function performs an `INSERT ... ON
CONFLICT DO NOTHING` style upsert and returns the existing `posting_id`
on conflict. External rate ceiling **30 req / min**, worker self-limit
**20 req / min**.

### SYS-06 Audit writer (satisfies REQ-06)
Appends exactly one row per processed invoice to `audit_log` with the
required fields. Writes are performed in the same transaction as the ERP
simulation call, so an audit row cannot exist without a terminal decision.

### SYS-07 Verification reporter (satisfies REQ-07)
In-process TestClient harness drives the same FastAPI routes, scores the
six OLAs from the resulting SQLite state, and writes `VERIFICATION.md`.

## Traceability
| REQ | SYS |
|-----|-----|
| REQ-01 | SYS-01 |
| REQ-02 | SYS-02 |
| REQ-03 | SYS-03 |
| REQ-04 | SYS-04 |
| REQ-05 | SYS-05 |
| REQ-06 | SYS-06 |
| REQ-07 | SYS-07 |

## Interfaces
- `POST /api/v1/ingest` — batch-load the four CSVs into SQLite.
- `POST /api/v1/extract` — run SYS-01 across all invoices.
- `POST /api/v1/validate` — run SYS-02, SYS-03, SYS-04 across all invoices.
- `POST /api/v1/post` — run SYS-05 (idempotent ERP write) and SYS-06 (audit).
- `POST /api/v1/approve/{invoice_id}` — human approves a held invoice.
- `GET  /api/v1/scorecard` — return the six OLA counts from DB state.

## Non-functional
- Deterministic across runs on the same inputs.
- Single-file SQLite; schema is created on startup; no migrations needed.
- Verification harness runs in-process (FastAPI TestClient); no sockets.
