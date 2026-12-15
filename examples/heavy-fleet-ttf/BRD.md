# Business Requirements Document (BRD)

## 1. Executive Summary & Problem Statement

Unplanned drivetrain and hydraulic failures across mining, agriculture, oil & gas, and construction fleets cost up to $45,000 per day in remote downtime, while off-the-shelf SaaS tools fail to model right-censored maintenance logs or intermittent field connectivity. This deployment delivers a unified Kaplan-Meier Time-to-Failure (TTF) engine driven by live vibration and oil temperature telemetry, integrated with governed ERP work-order dispatch. Success is defined by predicting component end-of-life at least 240 hours (10 days) early with zero duplicate ERP tickets.

## 2. Business Goals & Success Metrics (KPIs)

| Goal | Baseline | Target (MVP) | Measurement Method |
|------|----------|--------------|--------------------|
| Field failure advance warning | < 24 hrs reactive | >= 240 hrs (10 days) | Kaplan-Meier RUL at alert trigger |
| Censored service log utilization | 0% (discarded) | 100% right-censored runs used | Survival dataset audit |
| Duplicate ERP work orders on replay | 6-10 per outage | 0 duplicates | Idempotency & deduplication log |

## 3. User Roles & Personas

- **Field Telematics Gateway (OT Actor)**: Streams engine hours, vibration RMS (mm/s), oil temperature (C), and load factor (%).
- **Fleet Reliability Engineer (Engineering)**: Monitors Kaplan-Meier survival curves S(t) across STANDARD_DUTY and SEVERE_DUTY regimes.
- **Maintenance & Parts Planner (Ops Admin)**: Reviews queued ERP work orders, verifies depot spare-kit inventory, and closes completed repairs.
- **Enterprise ERP / CMMS (External System)**: Receives throttled, idempotent work orders (<= 12 req/min).

## 4. Scope Matrix

### In-Scope (MVP Phase 1)

- **REQ-01**: Zero-dependency Kaplan-Meier survival estimator trained on right-censored fleet run-hours stratified by STANDARD_DUTY vs. SEVERE_DUTY.
- **REQ-02**: Real-time telematics ingestion API filtering idle warmups (load_factor_pct < 15) and computing Remaining Useful Life (RUL) to median failure time (S(t) <= 0.50) from live vibration (mm/s) and oil temperature (C).
- **REQ-03**: Governed ERP decision gate verifying regional depot spare-part stock and enforcing idempotent deduplication when buffered telematics replay.
- **REQ-04**: Rate-limited ERP sync worker (<= 12 req/min) with loop-safe retry backoff and a Multi-Sector Fleet Reliability Dashboard.

### Out-of-Scope (Explicitly Deferred)

- Raw high-frequency accelerometer waveform FFT storage (Phase 2).
- Automated OEM CAN-bus engine derate commands (prohibited by field safety policy).
- Automated inter-depot spare-part transfer requisitions (Phase 2).

## 5. Assumptions & Operational Risks

- **Assumption**: Historical fleet logs include at least 12 intervals (failures + right-censored rebuilds/off-hires) per duty regime.
- **Risk & Mitigation**: Simultaneous satellite/cellular reconnects across remote sites could burst the ERP's 15 req/min quota; mitigated via a token-bucket queue capped at 12 req/min with a 3-retry circuit breaker.
