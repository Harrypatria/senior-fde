# Sample data for the thread-triage exercise

Synthetic but realistic data for measuring the six Outcome-Level
Agreements (OLAs) defined in the problem brief and PRD.

| File | Contents |
|------|----------|
| accounts.csv | 25 customer accounts (annual value, owner, segment, renewal month, health flag) |
| jargon_map.csv | Internal shortcuts used in real threads |
| threads.csv | 25 email threads + 3 exact replays |

## Account design

- Annual values range from $18,500 to $310,000 so the $50,000 approval
  threshold is exercised on both sides.
- Segments: smb, mid-market, enterprise, strategic.
- health_flag values (healthy / watch / at_risk) give extra context for
  prioritisation discussions; they are not required for the core OLAs.
- renewal_month supports later “renewal risk” conversations but is not
  scored in the first verification.

## Thread design

- Most threads are multi-message with the real request buried.
- Several threads contain more than one intent (billing + churn,
  rate-limit + MFA, case consolidation + MFA).
- Urgency language varies (P0, SEV-1, SEV-2, “no rush”, hard deadlines).
- Three exact replay copies exist solely to test OLA-3 (duplicate
  prevention).

## Columns used only for scoring

In threads.csv the columns known_root_intent, known_urgency,
known_record_type and needs_human_approval are the expected answers.
They are used when counting OLA-1, OLA-2 and OLA-4. They are not shown
to the model at runtime.

## How the OLAs map to this data

OLA-1  Root-request extraction     → compare extracted request with
                                   known_root_intent on evaluation threads
OLA-2  Record type & owner         → compare suggestions with known values
OLA-3  Duplicate prevention        → process the three *-REPLAY rows;
                                   expect zero new records
OLA-4  High-value protection       → every account with annual_value_usd
                                   ≥ 50000 must show approval required
OLA-5  Decision log completeness   → every processed thread has a full
                                   log entry
OLA-6  Spec & hand-off readiness   → written files exist and pass the
                                   normal specification checks

The verification report produced at the end of the pipeline should list
the six counts so anyone can see whether the system met the agreed
outcomes.
