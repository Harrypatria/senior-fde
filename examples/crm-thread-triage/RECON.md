# Thread & CRM Semantic Ontology Reconnaissance

## 1. Message / CRM Semantic Hierarchy

- **Unified hierarchy**: Segment (smb | mid-market | enterprise | strategic) -> Account (ACC-XXXX, `annual_value_usd`, `owner_email`, `health_flag`) -> Thread (`thread_id`, nested replies + forwards) -> RootRequest (intent, urgency, suggested record type, suggested owner) -> CRMRecord (`Case` | `Opportunity` | `Task`).
- **Thread quirks**:
  - Real request sits 3-6 replies down; forwarded headers (`---------- Forwarded message ---------`) and quoted `>` lines must not outweigh the newest unquoted block.
  - Intent evidence: `billing`, `invoice`, `renewal`, `expansion`, `SEV-1`/`SEV-2`, `P0`/`P1`, `SSO`/`MFA`, `CSAT`/`NPS-red`, `churn`, `audit`, `rate limit`, `license`, `training`, `offline`, `data residency`.
  - Multi-intent threads exist (e.g. `T-025` carries rate-limit and MFA together) and must still route to a single record with the dominant intent.

## 2. Jargon & Shortcut Map

- Expanded from `data/jargon_map.csv` (25 entries). Load at startup; extraction scoring treats a jargon hit (`CSAT drop`, `NPS-red`, `SEV-1`, `P0`, `QBR`, `SSO`, `MFA`, `ACV`, `ARR`, `churn`) as a strong intent signal regardless of position in the thread.
- "`Renewal`" + "`QBR`" together implies `Opportunity`, not `Case`.
- "`SEV-1`" / "`P0`" / "`login failures`" force `Case` with urgency=`critical` regardless of other signals.

## 3. Governance & Idempotency Quirks

- **High-value threshold**: `annual_value_usd >= 50000`. 17 of 25 accounts qualify. Any thread for one of these accounts must be held (`decision=HOLD_FOR_APPROVAL`) and must not create a CRM record until an operator approves.
- **Replay dedup**: three exact-copy threads (`T-001-REPLAY`, `T-002-REPLAY`, `T-012-REPLAY`) are already present in the sample. Idempotency key must be deterministic from thread content (not from `thread_id` suffix) so these three are suppressed as duplicates of their originals.
- **Decision log completeness (OLA-5)**: every processed thread, including replays and holds, must emit one log row with `thread_id, extracted_request, suggested_record_type, suggested_owner, approval_status, timestamp`.

## 4. Verification Surface

- The 25 non-replay threads carry ground-truth columns (`known_root_intent`, `known_urgency`, `known_record_type`, `needs_human_approval`). OLA-1 and OLA-2 are scored on the first 20 of those for a stable denominator; OLA-3 is scored on the 3 replays; OLA-4 on all 25; OLA-5 on all 28 processed threads.
