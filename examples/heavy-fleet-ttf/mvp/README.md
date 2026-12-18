# Heavy Fleet PdM MVP

Runnable vertical slice for the Senior FDE showcase (Kaplan-Meier TTF + governed ERP).

## Requirements

- Python 3.11+

```bash
pip install -r requirements.txt
```

## Start

From `examples/heavy-fleet-ttf/`:

```bash
# macOS / Linux / Git Bash
PYTHONPATH=. uvicorn mvp.main:app --host 127.0.0.1 --port 8000 --reload

# Windows PowerShell
$env:PYTHONPATH="."; uvicorn mvp.main:app --host 127.0.0.1 --port 8000 --reload

# Windows cmd.exe
set PYTHONPATH=. && uvicorn mvp.main:app --host 127.0.0.1 --port 8000 --reload
```

Open http://127.0.0.1:8000/

## Acceptance checks

```bash
# Kaplan-Meier
python3 -c "from mvp.kaplan_meier import fit_kaplan_meier; print(fit_kaplan_meier([(2800,1),(3400,0),(4300,1)]))"

# DB seed
python3 -c "import mvp.db as db; db.init_db(); print('FLEET_DB_OK')"

# Live multi-step eval (server must be running)
python3 mvp/simulate_eval.py --write-report VERIFICATION.md
```
