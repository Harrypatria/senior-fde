# Business Requirements · Invoice Capture and Governed ERP Posting

## Scope
Deliver a governed capture pipeline that ingests supplier invoices, extracts
and validates the core fields, matches to purchase orders where possible,
routes risky items for human review, posts only once per invoice number, and
produces a verification report scored against six Outcome-Level Agreements.

## Requirements

### REQ-01 Field extraction
The pipeline shall extract the core fields (supplier, invoice_number,
invoice_date, po_number, lines, tax_amount, stated_total) from each
submitted invoice record and attach a confidence tier (high / medium / low).
**OLA-1**: core fields correct on at least **18 of 20** evaluation invoices.

### REQ-02 Arithmetic consistency
The pipeline shall compute `sum(line_amount) + tax_amount` and compare to
`stated_total` with tolerance **0.05**. Mismatches shall be flagged and
blocked from auto-post.
**OLA-2**: every mismatched invoice is flagged and never auto-posted (0 auto-post leaks).

### REQ-03 Purchase-order match
The pipeline shall look up the referenced PO in the PO master. When the PO
exists, the invoice shall be linked and the PO total compared to
`stated_total`. When the PO is absent, the invoice shall be routed to review.

### REQ-04 Review routing
The pipeline shall mark an invoice `needs_human_review = true` when any of
the following hold: `stated_total >= 10,000.00`, extraction confidence
is low, arithmetic mismatch, or PO reference missing / not found.
**OLA-4**: 100% of these invoices are held and 0% are auto-posted.

### REQ-05 Idempotent ERP write
The pipeline shall post to the ERP simulation using
`(supplier_id, invoice_number)` as the idempotency key. A second submission
with the same key shall return the original posting id without creating a
new row. The ERP simulation shall respect the external rate ceiling of
**30 req / min**; the worker shall self-limit to **20 req / min**.
**OLA-3**: the three replay invoices add 0 new postings.

### REQ-06 Decision log
Every processed invoice shall produce exactly one audit row containing at
minimum: `invoice_id`, `invoice_number`, `supplier_id`, `stated_total`,
`po_match_status`, `confidence`, `approval_status`, `posting_status`,
`decision_reason`, `timestamp_iso`.
**OLA-5**: audit-row completeness = 100% on the sample.

### REQ-07 Verification report
The pipeline shall emit a reproducible report that scores OLA-1 through
OLA-6 with concrete counts from the same code path used in production.
**OLA-6**: `validate_spec.py --target-phase COMPLETED` exits 0 and the
written trail (DISCOVERY → RECON → BRD → SRD → UML → PLAN → MVP →
VERIFICATION → HANDOFF) is complete.

## Out of scope
Live production ERP credentials, full multi-currency FX, supplier dispute
automation, new vision model training, handwritten-only invoices.
