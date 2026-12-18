# Atomic Wave Implementation Plan

## Wave 1: Lead-time model & seed data
- **TASK-01 (SYS-01)**: `mvp/lead_time.py` censored P50/P90 from `data/lead_time_history.csv`.
- **TASK-02 (SYS-03)**: `mvp/db.py` load `data/nodes.csv` + history into SQLite.

## Wave 2: Risk API & transfer gate
- **TASK-03 (SYS-02, SYS-03, SYS-04)**: POST `/api/v1/risk`, dedup gate, mock ERP capped at 20/min with our worker at 15/min.

## Wave 3: Dashboard
- **TASK-04 (SYS-05)**: `mvp/static/index.html` node risk table + simulate promo spike / EDI replay.
