# Retail Supply Risk MVP

```bash
cd examples/retail-supply-risk
pip install -r mvp/requirements.txt
```

Then start the server. Pick the one line that matches your shell:

```bash
# macOS / Linux / Git Bash
PYTHONPATH=. uvicorn mvp.main:app --host 127.0.0.1 --port 8001

# Windows PowerShell
$env:PYTHONPATH="."; uvicorn mvp.main:app --host 127.0.0.1 --port 8001

# Windows cmd.exe
set PYTHONPATH=. && uvicorn mvp.main:app --host 127.0.0.1 --port 8001
```

Open http://127.0.0.1:8001/
