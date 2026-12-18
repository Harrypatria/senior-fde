# Heavy Fleet PdM — Seed Datasets

These CSVs are the authoritative seed data for the MVP. `mvp/db.py` loads them on `init_db()`.

| File | Purpose |
|------|---------|
| `assets.csv` | Four cross-sector heavy assets + depot spare stock |
| `component_history.csv` | Right-censored run-hours by duty regime (`event_observed`: 1=failure, 0=censored) |
| `telemetry_samples.csv` | Demo / eval telemetry packets (healthy, severe, idle) |

Regenerate the SQLite store:

```bash
cd examples/heavy-fleet-ttf
PYTHONPATH=. python3 -c "import mvp.db as db; db.init_db(); print('FLEET_DB_OK')"
# Windows PowerShell:  $env:PYTHONPATH="."; python -c "import mvp.db as db; db.init_db(); print('FLEET_DB_OK')"
# Windows cmd.exe:     set PYTHONPATH=. && python -c "import mvp.db as db; db.init_db(); print('FLEET_DB_OK')"
```
