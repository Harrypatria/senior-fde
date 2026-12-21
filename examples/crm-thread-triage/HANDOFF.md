# Customer Handoff Package - CRM Thread Triage with OLA Acceptance Gate

Scope: governed email-thread triage over a 25-account book of business with six **Outcome-Level Agreements (OLAs)** counted on the customer's own 25-thread labeled sample + 3 exact replays. The customer brief uses "OLA = Outcome-Level Agreement"; the term is used interchangeably with the operational-level framing from the engagement prompt. Either way the six numeric thresholds in `BRD.md` section 2 are the acceptance gate.

## OLA scorecard at handoff

| OLA | Target | Observed | Status |
|-----|--------|----------|--------|
| OLA-1 | root-request extraction >= 18/20 | 20/20 correct | PASS |
| OLA-2 | record type + owner >= 17/20 | 19/20 correct | PASS |
| OLA-3 | 3 exact replays create 0 extra records | 0 extras | PASS |
| OLA-4 | 100% of accounts >= $50k held for approval | 17/17 held | PASS |
| OLA-5 | every processed thread has complete decision-log row | 28/28 + approvals | PASS |
| OLA-6 | written trail + spec gate | DISCOVERY -> HANDOFF present; `validate_spec.py --target-phase COMPLETED` exits 0 | PASS |

All six OLAs reproducible in one command (see below). Live counts also render on the dashboard at `/`.

## Preflight (one terminal)

```bash
cd examples/crm-thread-triage
pip install -r mvp/requirements.txt
PYTHONPATH=. uvicorn mvp.main:app --host 127.0.0.1 --port 8300          # macOS / Linux / Git Bash
# Windows PowerShell:  $env:PYTHONPATH="."; uvicorn mvp.main:app --host 127.0.0.1 --port 8300
# Windows cmd.exe:     set PYTHONPATH=. && uvicorn mvp.main:app --host 127.0.0.1 --port 8300
```

## 3-Minute Live Demo Script

**0:00 - 0:20 - Dashboard load**
Open `http://127.0.0.1:8300/`. Top row shows the six OLA KPIs. HOLD queue and decision-log tail are empty until the sample runs.

**0:20 - 1:10 - Re-run full sample**
Click **Re-run full sample**. The service resets processing state, replays all 28 threads, and refreshes the scorecard:

- OLA-1: 20/20 root-request extractions correct
- OLA-2: 19/20 record-type + owner suggestions correct
- OLA-3: 0 extra CRM records across the 3 exact replays
- OLA-4: 17/17 high-value accounts held for approval
- OLA-5: all 28 decision-log rows carry every OLA-5 field

Equivalent curl:
```bash
curl -s http://127.0.0.1:8300/api/v1/verification | python -m json.tool
```

**1:10 - 2:00 - Governance gate on a $125k account**
Point to any row in the HOLD queue (e.g. `T-001` on `ACC-1001` Meridian Logistics, $125k ACV). Click **Approve**. A new `crm_record` appears; a second decision-log row logs `APPROVED_AND_WRITTEN`. No high-value account is written automatically.

Equivalent curl:
```bash
curl -s -X POST http://127.0.0.1:8300/api/v1/approve \
  -H 'Content-Type: application/json' \
  -d '{"thread_id":"T-001"}'
```

**2:00 - 2:30 - Idempotency under exact replay**
`T-001-REPLAY` is a byte-identical replay of `T-001`. Its decision in the log is `SUPPRESSED_DUPLICATE`; zero extra CRM records. The idempotency key is `sha1(account_id + normalized_root_snippet)`, so even a resent `thread_id` with the same body suppresses.

**2:30 - 3:00 - Persisted VERIFICATION.md**
```bash
curl -s -X POST http://127.0.0.1:8300/api/v1/verification/write
# -> VERIFICATION.md rewritten on disk with the current OLA rows
```

## One-shot scorecard (no live server)

```bash
cd examples/crm-thread-triage
python scripts/verify_ola.py
# -> writes VERIFICATION.md via in-process TestClient, exits 0 when all five OLAs pass
```

## Spec gate

```bash
python skills/senior-fde-mvp/scripts/validate_spec.py \
  --docs-dir examples/crm-thread-triage --target-phase COMPLETED
# [PASS] Spec Gate verified: 6 BRD requirements traced to SRD, PLAN.md present, and 3 UML diagrams validated.
```

## What ships

- `DISCOVERY.md`, `RECON.md`, `BRD.md` (REQ-01..REQ-06), `SRD.md` (SYS-01..SYS-06), `PLAN.md`, `STATE.md`
- `uml/use-case.mmd`, `uml/data-model.mmd`, `uml/activity-flow.mmd`
- `mvp/main.py` (FastAPI, SQLite, dashboard, verification endpoint), `mvp/extractor.py` (SYS-01+SYS-02 deterministic classifier), `mvp/db.py` (seed + persistence), `mvp/static/index.html` (OLA scorecard UI)
- `scripts/verify_ola.py` (TestClient-based reproducible OLA harness)
- `VERIFICATION.md` (runtime `[PASS]` rows produced by the harness above)

## Out of scope at this gate (explicitly deferred to Phase 2)

- Live Salesforce (or other production CRM) credentials and real write path.
- Non-English threads, attachments, voice notes.
- Automatic ticket closure or reply-back to the customer.
- Model-trained classifier; the extractor is rule + jargon-driven on purpose so the decision is auditable row-by-row and OLA-1/OLA-2 are reproducible on every re-run.

## What to watch after pilot

1. **OLA-1 / OLA-2 drift** per week once real inbound traffic replaces the labeled sample. The verification endpoint is the weekly scorecard surface.
2. **HOLD queue depth** - if the triage operator can't keep up, the account-value threshold or routing SLAs need revisiting, not the triage logic.
3. **Idempotency false positives** - two genuinely different asks on the same account within the same normalized snippet window would both be suppressed. Monitor `SUPPRESSED_DUPLICATE` rows for intents that differ from their original.
