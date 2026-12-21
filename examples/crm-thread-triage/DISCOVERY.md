# Customer Discovery Brief: Email-Thread Triage with CRM Write-back

## 1. Customer Context & Why Off-the-Shelf Classifiers Failed

- **Organization**: Mid-size B2B software company. ~180 people in Sales and Customer Success. ACV range $12k-$320k, 25 active accounts spanning smb / mid-market / enterprise / strategic segments.
- **Channel reality**: Customer requests arrive almost exclusively as long email chains (`Re: Re: Fwd:`), with the real request buried 3-6 replies down and interleaved with internal shortcuts (CSAT, P0, QBR, SSO, SEV-1, NPS-red, ACV, MFA).
- **Why commercial email classifiers were rejected**:
  - Demos scored well on short, clean messages. On real multi-reply threads the main request was missed or routed to the wrong queue.
  - No handling for identical replays from retry logic or forwarded loops; duplicate CRM records appeared 6-10x per outage.
  - No governance for high-value accounts: automated writes touched accounts worth $200k+ with no human in the loop.
  - No week-over-week measurement surface, so drift was invisible until a customer escalated.
- **CRM reality (Salesforce-style)**: three record types in scope (`Case`, `Opportunity`, `Task`); five named owners (`sarah.chen`, `mike.torres`, `priya.nair`, `james.okonkwo`, plus unassigned); accounts carry annual value, segment, renewal month, and a health flag.

## 2. Primary Operational Bottleneck

Missed signals on accounts with `annual_value_usd >= 50000` (17 of 25 accounts, carrying ~$2.9M of the $3.4M portfolio ACV) translate directly to churn exposure and expansion leakage. The team has been burned twice by tools that looked clean in a demo and drifted silently in production, so acceptance is gated on six measurable **Outcome-Level Agreements (OLAs)** counted on their own 25-thread labeled sample (plus 3 exact replays). No OLA counts, no pilot.

## 3. Target Outcome (MVP)

A governed thread-triage service that reads the full chain, extracts the root request (`known_root_intent`), expands the team's jargon, suggests CRM record type and owner, suppresses exact replays via an idempotency key, holds any high-value account (`annual_value_usd >= 50000`) for human approval instead of writing, and emits a complete decision log entry per thread. A verification endpoint re-runs the entire sample on demand and reports OLA-1..OLA-5 counts in one JSON payload the Sales Ops lead can screenshot into their weekly review.
