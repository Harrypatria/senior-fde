# Atomic Wave Implementation Plan

## Wave 1: Pure-Python Kaplan-Meier Estimator & Multi-Sector Fleet Seed Data

- **TASK-01 (SYS-01)**: Implement zero-dependency Kaplan-Meier survival estimator (`mvp/kaplan_meier.py`) supporting right-censored maintenance runs (`event_observed=0`) and median TTF (`S(t) <= 0.50`) calculation.
  - Acceptance Command: `python3 -c "from mvp.kaplan_meier import fit_kaplan_meier; print(fit_kaplan_meier([(2800,1),(3400,0),(4300,1)]))"`
- **TASK-02 (SYS-03)**: Initialize SQLite store (`mvp/db.py`) and seed 4 representative assets across Mining (MIN-HT-01), Agriculture (AGR-HV-02), Oil & Gas (OG-PMP-03), and Construction (CON-EX-04) with depot spare-kit inventory and 24 historical component runs.
  - Acceptance Command: `python3 -c "import mvp.db as db; db.init_db(); print('FLEET_DB_OK')"`

## Wave 2: Telematics RUL Scorer, Replay Deduplication Gate & Rate-Limited ERP Worker

- **TASK-03 (SYS-02, SYS-03, SYS-04)**: Implement POST `/api/v1/telemetry` with cold-idle filtering, vibration/oil-temp regime shift logic, replay ticket suppression, mock ERP endpoint (15 req/min), and circuit-breaker worker (12 req/min).
  - Acceptance Command: `curl -s http://127.0.0.1:8000/api/v1/assets`

## Wave 3: Cross-Industry Fleet Reliability Dashboard & Demo Simulator

- **TASK-04 (SYS-05)**: Build single-page Fleet Reliability Dashboard (`mvp/static/index.html`) displaying sector badges, SVG Kaplan-Meier survival curves, live vibration/oil-temp readings, spare-kit counts, and one-click "Simulate Severe Duty Spike" controls per sector.
  - Acceptance Command: `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8000/`
