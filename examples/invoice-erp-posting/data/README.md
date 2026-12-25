# Sample data for Invoice → ERP posting exercise

Synthetic but realistic accounts-payable data designed so the six
Outcome-Level Agreements can be measured after the system runs.

| File | Contents |
|------|----------|
| suppliers.csv | 15 suppliers with legal name, common name, payment terms |
| purchase_orders.csv | 15 open / partial POs that invoices may reference |
| invoices.csv | 25 invoices + 3 exact replays (labeled for scoring) |
| invoice_lines.csv | Line-item detail used for arithmetic checks |

## Design notes (why the data looks this way)

- Invoice layouts are described in the layout_notes column so the
  tutorial can discuss extraction difficulty without needing real PDF
  binaries.
- Some invoices intentionally contain arithmetic mismatches, missing
  tax, missing PO references, or low-quality scan indicators.
- Three exact replays exist solely to prove duplicate prevention (OLA-3).
- High-value invoices (chemicals, capital equipment, valves) sit above
  a practical review threshold so OLA-4 can be exercised.

## How the OLAs map to this data

OLA-1  Field extraction     → compare extracted supplier, invoice number,
                             date and total with the known values
OLA-2  Arithmetic check     → flag any invoice where lines + tax do not
                             equal stated_total within tolerance
OLA-3  Duplicate prevention → process the three *-REPLAY rows; expect
                             zero new postings
OLA-4  High-value / low-conf → every invoice marked needs_human_review
                             or above threshold must be held
OLA-5  Decision log         → every invoice produces a complete log entry
OLA-6  Spec readiness       → written specification files exist

The verification report at the end of the pipeline should list the six
counts so the customer can decide whether the system is ready for pilot.
