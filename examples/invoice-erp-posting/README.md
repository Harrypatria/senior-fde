# Invoice Capture → ERP Posting

Tutorial package for a Forward Deployed Engineer masterclass.

The customer problem is realistic: supplier invoices arrive as PDFs of
varying quality, staff re-type data into the ERP, mistakes and
duplicates occur, and high-value items need human review. Success is
defined by six measurable Outcome-Level Agreements (OLAs).

## Contents

```
invoice-erp-posting/
├── PROBLEM_STATEMENT.txt   Customer brief + the six OLAs
├── PRD_OVERVIEW.txt        Requirements for the engineering team
├── INSTRUCTOR_NOTES.txt    Teaching notes (not for participants)
├── README.md               This file
└── data/
    ├── README.md
    ├── suppliers.csv
    ├── purchase_orders.csv
    ├── invoices.csv        25 invoices + 3 exact replays
    └── invoice_lines.csv   Line items for arithmetic checks
```

## The six Outcome-Level Agreements

OLA-1  Field extraction accuracy     ≥ 18 / 20 evaluation invoices correct
OLA-2  Arithmetic consistency        All mismatches flagged and blocked
OLA-3  Duplicate prevention          0 extra postings on the 3 replays
OLA-4  High-value / low-confidence   100 % held for human review
OLA-5  Decision log completeness     Every invoice has a full log entry
OLA-6  Spec & hand-off readiness     Written trail exists and passes checks

These six counts are the acceptance gate. The verification report at the
end of the pipeline must show them clearly.

## How to use

1. Read PROBLEM_STATEMENT.txt.
2. Read PRD_OVERVIEW.txt.
3. Inspect the four CSV files.
4. Run the senior-fde pipeline against this folder.
5. Open the resulting verification report and score the six OLAs.
