# Customer Handoff Package — Customer & Master Data Quality Resolution

Scope: four-source B2B customer master (CRM, BILLING, SUPPORT, CS_SPREADSHEET), 258 source records, 160 labeled candidate pairs, 60 evidence-tagged change requests. Model: deterministic record linkage (trigram Jaccard + hard-ID signals + soft/hard veto gate) and evidence-driven change control with a sensitive-field approval queue.

## Quickstart

```
cd examples/customer-master-data-quality
python -m venv .venv
.venv\Scripts\activate         # PowerShell: .venv\Scripts\Activate.ps1
pip install -r mvp/requirements.txt
```

Boot the server:

```
# macOS/Linux
PYTHONPATH=. uvicorn mvp.main:app --host 127.0.0.1 --port 8400

# PowerShell
$env:PYTHONPATH="."; uvicorn mvp.main:app --host 127.0.0.1 --port 8400

# cmd.exe
set PYTHONPATH=. && uvicorn mvp.main:app --host 127.0.0.1 --port 8400
```

Open `http://127.0.0.1:8400/`. Click **Run OLA Verification** — the UI runs linkage, the change resolver, and writes a fresh `VERIFICATION.md`.

Alternative: single-page Streamlit viewer (same engine modules, no API server needed):

```
streamlit run mvp/app.py
```

Four tabs — OLA Scorecard, Linkage Decisions, Change Requests, Data Quality — every number produced by the same `mvp/linkage.py` and `mvp/changes.py` modules the API uses.

Reproducible, headless (no server required):

```
python scripts/verify_quality.py
```

Exits `0` iff all eight OLAs PASS; writes `VERIFICATION.md` to the example root.

## 3-minute demo script

1. **Open the dashboard.** The KPI row shows 258 source records, zero pair/change decisions, zero audit rows. Point out that the engine starts cold — no cached state, no pre-seeded decisions.
2. **Click Run Linkage.** 160 candidate pairs are scored. Counts update to roughly 129 AUTO_MERGE / 10 HUMAN_REVIEW / 21 NO_MATCH. Scroll the pair table — show how `veto_flags` turns a high-scoring pair into HUMAN_REVIEW when postcodes conflict without a tax-ID positive match (the "UK vs US subsidiary at the same brand domain" case).
3. **Click Run Change Resolver.** 60 changes resolve to 30 HOLD_FOR_APPROVAL, 18 ELIGIBLE_FOR_CONTROLLED_UPDATE, 12 HUMAN_REVIEW. Filter the table to legal_name / country / tax_identifier / annual_value_usd — all of them land in HOLD_FOR_APPROVAL, enforcing OLA-05.
4. **Click Run Linkage again.** Audit log grows by 160 rows tagged `SUPPRESSED_DUPLICATE`; zero new decisions. Idempotency key = SHA-1 of `pair_id | record_a_id | record_b_id`.
5. **Click Run OLA Verification.** Scorecard turns all-green: OLA-01 precision = 1.000 (129/129), recall reported at 0.963; OLA-02 zero holdout false merges on six different-entity holdout pairs; OLA-03 all uncertain name-band pairs routed to review; OLA-04 every change decision carries current + proposed + preferred source + evidence + rationale; OLA-05 all 30 sensitive changes held; OLA-06 every pair + change has an audit row; OLA-07 DQ report emitted for all four source systems; OLA-08 written trail intact.

## Deliverable manifest

- `DISCOVERY.md`, `RECON.md` — customer context, OT/IT ontology, data quirks.
- `BRD.md` — REQ-01..REQ-08 with explicit numeric OLA thresholds.
- `SRD.md` — SYS-01..SYS-08 with REQ -> SYS trace table, API contract, governance rules.
- `uml/use-case.mmd`, `uml/data-model.mmd`, `uml/activity-flow.mmd`.
- `PLAN.md` — four atomic waves.
- `mvp/` — FastAPI vertical slice (`main.py`, `linkage.py`, `changes.py`, `db.py`, `static/index.html`).
- `scripts/verify_quality.py` — in-process TestClient harness producing runtime [PASS] rows.
- `VERIFICATION.md` — regenerated on every harness run with the eight-OLA scorecard.
- `STATE.md` — ledger ticked through 09-HANDOFF, final `validate_spec.py --target-phase COMPLETED` returns `[PASS]`.

## Governance guarantees

- **Evaluation isolation**: `mvp/*` never reads `evaluation/*.csv`. The scoring endpoints (`/api/v1/verification*`) load gold labels for scoring only and never feed them back into the engine. Development pairs are used for the same precision/recall math as holdout pairs — the gate explicitly includes a holdout-only false-merge check (OLA-02) to prove the policy generalises.
- **Idempotency**: pair idempotency = SHA-1(`pair_id|record_a_id|record_b_id`); change idempotency = SHA-1(`change_request_id|field|current_value|proposed_value`). Replay creates `SUPPRESSED_DUPLICATE` audit rows, never new decisions.
- **Sensitive-field policy**: `legal_name`, `country`, `tax_identifier`, `annual_value_usd` can never auto-apply, regardless of evidence strength. Approval requires a POST to `/api/v1/change/approve` by a steward; approval is itself audited.
- **Hard vetoes**: tax-ID conflict, country conflict, or website-domain conflict forces NO_MATCH regardless of name similarity. Postcode conflict without positive tax-ID support routes to HUMAN_REVIEW (not AUTO_MERGE) — the specific pattern that catches a UK and US subsidiary sharing a brand domain.

## Known limits

- Linkage is deterministic; it does not model soft-probabilistic entity resolution. If future data introduces heavy abbreviation ("Intl." vs "International") the trigram similarity holds up, but phonetic variants (e.g. "Shoen" vs "Schoen") are not covered — add Metaphone or a learned embedding if the customer sees that pattern.
- `evaluation/*.csv` is synthetic. A synthetic gold label is not legal proof of customer identity — the customer must re-validate against their own system of record before any production cutover.
- The engine ships with a single approval role (`data.steward@example.test`). Role-based approval routing is deferred to a follow-on engagement.

## Where to go next

- Replace trigram Jaccard with sparse character-ngram TF-IDF if scale grows past ~10k pairs. The hard-ID vetoes stay unchanged.
- Add a `/api/v1/apply` path that writes approved change decisions back to the source system via governed ERP writeback (same pattern as `examples/retail-supply-risk`).
- Promote the DQ visibility endpoint into a nightly cron and publish source-x-field gaps to Slack for proactive remediation.
