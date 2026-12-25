# Discovery · Invoice Capture and ERP Posting

## Customer snapshot
Mid-size manufacturing/distribution company. ~40 AP staff process 800-1,200
supplier invoices per month. Invoices arrive as PDFs (email, portal); layouts
vary, some scanned, tables shift, totals may not match lines. Target ERP is
SAP-style: rate-limited, rejects duplicate invoice numbers.

## Current pain
- Manual re-keying of supplier, invoice number, date, PO, lines, tax, total.
- Typos, duplicate forwards, and broken OCR rules when templates change.
- Incorrect amounts have reached the ERP undetected.
- High-value invoices and arithmetic mismatches must get human eyes but are
  currently handled on an ad-hoc basis.

## Prior art
OCR + LLM extractor. Good on two clean-digital suppliers. Falls over on
scans, multi-page splits, shifted tables, handwritten notes, missing POs.

## Stakeholders
- AP operations lead (process owner).
- AP clerks (operators of the review queue).
- ERP admin (idempotency, rate limit, duplicate rejection policy).
- Finance controller (acceptance of the OLA numbers).

## Known constraints
- ERP write is rate-limited and rejects duplicate invoice numbers.
- No live production ERP credentials in this version — ERP is simulated.
- No new vision-model training; stay with extracted structured input.
- Multi-currency beyond the supplied sample is out of scope.
- Handwritten-only invoices are out of scope.

## Data inventory (data/)
- `suppliers.csv` — 15 suppliers with legal / common name, terms, currency.
- `purchase_orders.csv` — 15 POs (open / partial) with totals and currency.
- `invoices.csv` — 25 labeled invoices plus 3 exact replays (28 rows).
- `invoice_lines.csv` — line-level breakdowns for arithmetic checks.

## Six OLAs (acceptance gate)
| OLA | Claim | Numeric target |
|-----|-------|----------------|
| OLA-1 | Core-field extraction accuracy | >= 18 / 20 evaluation invoices correct |
| OLA-2 | Arithmetic consistency | Every lines+tax != total within tolerance blocked from auto-post |
| OLA-3 | Duplicate prevention | 3 exact replays produce 0 extra postings |
| OLA-4 | High-value / low-confidence hold | 100% of invoices >= threshold or confidence=low held for review |
| OLA-5 | Decision log completeness | Every invoice carries id, total, PO match, confidence, approval, timestamp |
| OLA-6 | Spec and hand-off readiness | Written trail passes validate_spec.py |

## Risks surfaced in discovery
- "Posted twice" pattern is subtle: same invoice_number re-submitted via replay.
  Must treat invoice_number as the uniqueness key, not the file hash.
- A low-confidence invoice that also arithmetically balances must still be held.
- An arithmetically mismatched invoice at $5,800 must not be auto-posted even
  if below the high-value threshold.
- Verification numbers must come from the same code path as production, not a
  parallel re-implementation.
