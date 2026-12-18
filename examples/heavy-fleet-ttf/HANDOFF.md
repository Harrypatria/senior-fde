# Customer Handoff Package — Multi-Sector Heavy Fleet PdM

Scope: Mining, Agriculture, Oil & Gas, Construction. Model: Kaplan-Meier TTF with right-censored overhaul logs. Governance: idempotent ERP writeback with 15 req/min token bucket and 3-attempt circuit breaker.

## Preflight (one terminal)

```bash
cd examples/heavy-fleet-ttf
pip install -r mvp/requirements.txt
PYTHONPATH=. uvicorn mvp.main:app --host 127.0.0.1 --port 8000       # macOS / Linux / Git Bash
# Windows PowerShell:  $env:PYTHONPATH="."; uvicorn mvp.main:app --host 127.0.0.1 --port 8000
# Windows cmd.exe:     set PYTHONPATH=. && uvicorn mvp.main:app --host 127.0.0.1 --port 8000
```

## 3-Minute Live Demo Script

**0:00 – 0:20 — Dashboard load**
Open `http://127.0.0.1:8000/`. Four sector cards render (MIN-HT-01, AGR-HV-02, OG-PMP-03, CON-EX-04) with live RUL and S(t). Inline SVG shows the two Kaplan-Meier step curves (STANDARD_DUTY green ≈ T50 6900h, SEVERE_DUTY rose ≈ T50 4300h).

**0:20 – 0:45 — Sector filter**
Click **MINING** in the filter bar. Only MIN-HT-01 remains. Point to its `spare_qty=2` and the fact that SEVERE curve drops ~35% faster than STANDARD — this is the right-censored survival math driving RUL.

**0:45 – 1:30 — Severe-duty perturbation**
Click **Simulate Severe Duty Spike** on MIN-HT-01. Dashboard flips its regime badge to `SEVERE_DUTY`, RUL falls below 240h, and a new `QUEUED` work order appears in the audit tail with priority `PRIORITY_1_EXPEDITE_PARTS`.

Equivalent curl:
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/telemetry \
  -H 'Content-Type: application/json' \
  -d '{"asset_id":"MIN-HT-01","engine_hours":4120,"vibration_rms_mms":5.2,"oil_temp_c":85.0,"load_factor_pct":90}'
# → {"decision":"WORK_ORDER_QUEUED","priority":"PRIORITY_1_EXPEDITE_PARTS","regime":"SEVERE_DUTY","rul_hours":180.0,...}
```

**1:30 – 2:15 — Idempotency under replay burst**
Click **Simulate Replay Burst**. Eight identical packets fire; audit shows exactly one `WORK_ORDER_QUEUED` plus seven `SUPPRESSED_DUPLICATE`. This proves the governance gate (REQ-03 / SYS-03) suppresses duplicate CMMS tickets.

Equivalent curl (run 8× in a loop):
```bash
for i in 1 2 3 4 5 6 7 8; do
  curl -s -X POST http://127.0.0.1:8000/api/v1/telemetry \
    -H 'Content-Type: application/json' \
    -d '{"asset_id":"OG-PMP-03","engine_hours":4600,"vibration_rms_mms":5.3,"oil_temp_c":86,"load_factor_pct":92}' | jq -r .decision
done
# → WORK_ORDER_QUEUED, then SUPPRESSED_DUPLICATE ×7
```

**2:15 – 2:45 — Governed ERP back-pressure**
Hammer the mock ERP past 15 req/min to show 429 back-pressure:
```bash
for i in $(seq 1 25); do
  curl -s -o /dev/null -w "%{http_code}\n" -X POST \
    http://127.0.0.1:8000/mock-erp/work-orders \
    -H 'Content-Type: application/json' \
    -d '{"work_order_id":"WO-DEMO","asset_id":"MIN-HT-01","priority":"P1"}'
done
# → 15× 201, then 429 until the bucket refills.
```
Then call `POST /api/v1/dispatch-once` repeatedly against a drained bucket: the queued WO advances through `RATE_LIMITED → RATE_LIMITED → CIRCUIT_OPEN` at `attempts == 3`, with no infinite retry.

**2:45 – 3:00 — Close with proof**
```bash
python3 mvp/run_simulation.py   # writes VERIFICATION.md end-to-end from live HTTP
```

## Customer Deliverables Index

| Artifact | Path |
|----------|------|
| Discovery | [DISCOVERY.md](DISCOVERY.md) |
| Recon | [RECON.md](RECON.md) |
| Business Requirements (REQ-01..REQ-04) | [BRD.md](BRD.md) |
| Software Requirements (SYS-01..SYS-04) | [SRD.md](SRD.md) |
| UML — Use Case | [uml/use-case.mmd](uml/use-case.mmd) |
| UML — Data Model | [uml/data-model.mmd](uml/data-model.mmd) |
| UML — Activity Flow | [uml/activity-flow.mmd](uml/activity-flow.mmd) |
| Wave Plan | [PLAN.md](PLAN.md) |
| Architecture | [ARCHITECTURE.md](ARCHITECTURE.md) |
| Runtime Verification | [VERIFICATION.md](VERIFICATION.md) |
| Runnable vertical slice | [mvp/](mvp/) |
| State | [STATE.md](STATE.md) |

## Phase-2 Enterprise Hardening Checklist

| Area | MVP (today) | Phase-2 action | Owner gate |
|------|-------------|----------------|------------|
| Network isolation | Localhost uvicorn, open port 8000 | Terraform-managed VPC + private subnets; ALB/NLB fronting FastAPI; Helm chart for k8s rollout; security groups least-privilege | SecOps review |
| Identity & authz | Open dashboard, no auth | Enterprise IdP (OIDC/SAML) via SSO; RBAC roles (`fleet-ops`, `maintenance`, `admin`); API scopes on write endpoints | IAM owner sign-off |
| Data store | SQLite file (`heavy_fleet_pdm.db`) | Managed Postgres (RDS/Cloud SQL) with PITR, encrypted-at-rest backups, read replica for dashboard queries; migrate schema via Alembic | DBA review |
| Secrets | Env vars / none | KMS-backed secret manager (AWS SM, GCP SM, Vault); rotation policy on ERP keys and DB creds | SecOps review |
| Observability | `print()` + `audit_log` table | OpenTelemetry traces across telemetry→gate→ERP; metrics (RED on `/api/v1/telemetry`, bucket depth, breaker state) to Prometheus; dashboards + SLO alerts | SRE review |
| ERP bridge | In-process mock (15 req/min) | Real CMMS adapter (SAP PM / Maximo / Fiix); signed idempotency keys; DLQ for CIRCUIT_OPEN WOs with manual replay console | Integrations lead |
| Rate-limit & circuit breaker | In-memory token bucket + `max_attempts=3` | Shared Redis-backed bucket; per-tenant quota; configurable breaker thresholds surfaced in admin UI | Platform lead |
| Model governance | Static right-censored KM fit from CSV | Scheduled refit job on fresh overhaul data; champion/challenger shadow eval; drift monitor on T50 per regime | Data science lead |
| Deployment | Manual uvicorn | CI/CD (GitHub Actions) with the eval suite as a required check; blue/green release; automated rollback on verification regressions | Release manager |
| Compliance | None | Audit-log retention policy, SOC2-grade immutability (append-only), DPA with customer | Legal/Compliance |

## Exit gate

Mark `Phase: 09-HANDOFF → COMPLETED` in [STATE.md](STATE.md) once the demo above has been walked through live and the Phase-2 checklist is accepted by the named owners.
