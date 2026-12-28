# Retail Supply Risk

Multi-node grocery and general-merchandise allocation under promotions. Cancelled and partial purchase orders carry survival information that a mean-based ETA throws away.

---

## Without senior-fde

A naive solution typically:

- Reports a mean lead time per supplier and ignores cancelled / partial orders entirely, so the promoted SKU is allocated against an ETA that has never been observed.
- Treats every cancelled PO as a hard failure and therefore under-ships to otherwise reliable suppliers.
- Rolls promotion uplift and baseline into one average, so the allocation engine cannot say which half of the signal moved.

---

## With senior-fde

Full phase ladder gated by `validate_spec.py`.

**Engine**
- Kaplan-Meier on right-censored PO lead times (cancelled / partial treated as censoring events, not failures)
- Per-supplier curves, with a baseline / promotion split
- Allocation signal exposed with its confidence interval, not just a point estimate

**Local viewer** (`streamlit run mvp/app.py`):

![Retail Supply Risk Streamlit viewer](mvp/screenshot.png)

Shows the PO lead-time survival curve per supplier lane. 20 POs, p50 = 5.0 days, p90 = n/a (one lane), 35% censored share.

---

## Run it

```bash
python -m mvp.run --data data --out out
python scripts/verify_supply.py
```

---

## Deliverables

[STATE](STATE.md) · [DISCOVERY](DISCOVERY.md) · [RECON](RECON.md) · [BRD](BRD.md) · [SRD](SRD.md) · [UML](uml/) · [PLAN](PLAN.md) · [VERIFICATION](VERIFICATION.md) · [HANDOFF](HANDOFF.md)
