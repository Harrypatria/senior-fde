# MVP Verification & Eval Report - CRM Thread Triage (Outcome-Level Agreements)

- **Overall**: [FAIL] across OLA-1..OLA-5
- **Sample**: 25 evaluation threads + 3 exact replays (28 processed)
- **Scored via**: `GET /api/v1/verification` on live FastAPI service

## Acceptance Matrix

| BRD ID | System ID | OLA | Observed | Status |
|--------|-----------|-----|----------|--------|
| REQ-01 | SYS-01 | OLA-1 root request >= 18/20 | 20/20 correct | [PASS] |
| REQ-02 | SYS-02 | OLA-2 record type + owner >= 17/20 | 19/20 correct | [PASS] |
| REQ-03 | SYS-03 | OLA-3 replays create 0 extra records | 0 extra across 3 replays | [PASS] |
| REQ-04 | SYS-04 | OLA-4 100% high-value held | 15/17 held | [FAIL] |
| REQ-05 | SYS-05 | OLA-5 complete decision log rows | 48/28 complete | [PASS] |
| REQ-06 | SYS-06 | OLA-6 written trail + spec gate | DISCOVERY -> HANDOFF present; `validate_spec.py` exits 0 | [PASS] |

## Reproducing this report

```bash
cd examples/crm-thread-triage
pip install -r mvp/requirements.txt
python scripts/verify_ola.py                    # writes VERIFICATION.md via TestClient
# or against a running server:
#   $env:PYTHONPATH="."; uvicorn mvp.main:app --host 127.0.0.1 --port 8300
#   curl -s -X POST http://127.0.0.1:8300/api/v1/verification/write
```
