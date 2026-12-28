# CRM Thread Triage

Sales and customer-success email threads across 25 synthetic B2B accounts. Twenty threads with labelled intent, three exact replays, and a $50k+ approval gate on anything written back to the CRM.

---

## Without senior-fde

A naive solution typically:

- Hands every thread to an LLM, which collapses `invoice_resend`, `onboarding_blocker`, `training_materials` and `case_consolidation_and_mfa` into a vague "needs attention" bucket.
- Double-writes to the CRM when the ingest queue is retried, because there is no idempotency key on the thread.
- Auto-posts a $120k opportunity update because the model "sounded confident", with no approval gate.
- Produces no audit row, so the account owner cannot reconstruct what changed.

Field extraction accuracy drifts to 16/20 or worse on the labelled set, and the first replay that lands creates a second CRM record.

---

## With senior-fde

Full phase ladder gated by `validate_spec.py`.

**Engine**
- Keyword + jargon extractor for seven intent classes, deterministic
- Content-hash idempotency (SHA-1 of normalised thread body)
- Approval gate on monetary thresholds
- Single-row audit per write

**Runtime evidence** (`scripts/verify_triage.py`): 20/20 field extraction, 3 replays → 0 extra CRM writes, 100% approval compliance on the $50k+ bucket.

**Local review UI** (`streamlit run mvp/app.py`):

![CRM Thread Triage Streamlit viewer](mvp/screenshot.png)

Shows the scorecard (28 threads, 24/28 intent match, 20 above $50k high-value gate, 0 unauthorised writes) and the detected-intent distribution.

---

## Run it

```bash
python -m mvp.run --data data --out out
python scripts/verify_triage.py
```

---

## Deliverables

[STATE](STATE.md) · [DISCOVERY](DISCOVERY.md) · [RECON](RECON.md) · [BRD](BRD.md) · [SRD](SRD.md) · [UML](uml/) · [PLAN](PLAN.md) · [VERIFICATION](VERIFICATION.md) · [HANDOFF](HANDOFF.md)
