# Customer Handoff Package — Multi-Sector Heavy Fleet PdM

## 3-Minute Live Demo Script

1. Open `http://127.0.0.1:8000/` — Fleet Reliability Dashboard loads with 4 sector assets.
2. Click **MINING** filter → inspect STANDARD_DUTY vs SEVERE_DUTY Kaplan-Meier step curves.
3. Click **Simulate Severe Duty Spike** on MIN-HT-01 → observe RUL drop below 240h and a new QUEUED work order.
4. Click **Simulate Replay Burst** → confirm subsequent packets return `SUPPRESSED_DUPLICATE` (no second ticket).
5. Optional CLI proof:
   ```bash
   curl -s -X POST http://127.0.0.1:8000/api/v1/telemetry \
     -H 'Content-Type: application/json' \
     -d '{"asset_id":"MIN-HT-01","engine_hours":4120,"vibration_rms_mms":5.1,"oil_temp_c":84.5,"load_factor_pct":88}'
   ```

## Customer Deliverables Index

- `DISCOVERY.md`, `RECON.md`, `BRD.md`, `SRD.md`
- `uml/use-case.mmd`, `uml/data-model.mmd`, `uml/activity-flow.mmd`
- `PLAN.md`, `VERIFICATION.md`, `ARCHITECTURE.md`
- Runnable vertical slice: `mvp/`

## Production Hardening Roadmap (Phase 2)

| Area | MVP Stub | Phase-2 Hardening |
|------|----------|-------------------|
| Identity | Open dashboard | Enterprise IdP / SSO (OIDC) |
| Network | Localhost only | VPC isolation via Terraform / Helm |
| Data store | SQLite file | Managed Postgres + encrypted backups |
| Observability | Print / AuditLog table | OpenTelemetry traces + metrics |
| ERP bridge | In-process mock (15 req/min) | Real CMMS adapter with signed idempotency keys |
