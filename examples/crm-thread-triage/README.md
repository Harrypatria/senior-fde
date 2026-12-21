# Thread Triage for Sales & Customer Success

Tutorial package for a Forward Deployed Engineer masterclass.

The customer problem is realistic: long email chains, internal shortcuts,
repeated messages, and high-value accounts that need extra care. Success
is defined by six measurable Outcome-Level Agreements (OLAs) that can be
checked on the supplied sample after the system runs.

## Contents

```
crm-thread-triage/
├── PROBLEM_STATEMENT.txt   Customer brief + the six OLAs
├── PRD_OVERVIEW.txt        Requirements written for the engineering team
├── INSTRUCTOR_NOTES.txt    Teaching notes (not for participants)
├── README.md               This file
└── data/
    ├── README.md           Data dictionary and OLA mapping
    ├── accounts.csv        25 accounts
    ├── jargon_map.csv      Internal shortcuts
    └── threads.csv         25 threads + 3 exact replays
```

## The six Outcome-Level Agreements

OLA-1  Root-request extraction     ≥ 18 / 20 evaluation threads correct
OLA-2  Record type & owner         ≥ 17 / 20 judged useful
OLA-3  Duplicate prevention        0 extra records on the 3 replays
OLA-4  High-value protection       100 % of accounts ≥ $50k held for approval
OLA-5  Decision log completeness   every thread has a full log entry
OLA-6  Spec & hand-off readiness   written trail exists and passes checks

These six counts are the acceptance gate. The verification report at the
end of the pipeline must show them clearly.

## How to use

1. Read PROBLEM_STATEMENT.txt (customer language + OLAs).
2. Read PRD_OVERVIEW.txt (same problem turned into requirements).
3. Inspect the three CSV files.
4. Run the senior-fde pipeline against this folder.
5. Open the resulting verification report and score the six OLAs.
