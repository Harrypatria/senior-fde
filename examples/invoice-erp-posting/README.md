# Invoice Capture → ERP Posting

28 supplier invoices (including 3 exact replays), varying layouts, mixed currencies, line-item arithmetic, PO references, and a $10k approval threshold.

---

## Without senior-fde

A naive solution typically:

- Hands the PDF to an OCR model and posts whatever it returns, so a mis-parsed `3,200.00` as `32,000.00` lands in the ERP unblocked.
- Has no idempotency key, so every replayed invoice creates a second posting.
- Treats a $45k capital-equipment invoice the same as a $120 stationery order, auto-posting both.
- Writes no audit row, so the AP team cannot reconstruct which run posted which invoice.

OLA-1 extraction drifts to 70–80% and the three replays produce three duplicate ERP postings.

---

## With senior-fde

Full phase ladder gated by `validate_spec.py`. Seven REQs trace to seven SYS entries.

**Engine**
- SYS-01 confidence tiering (field-by-field)
- SYS-02 arithmetic check (tolerance 0.05) — mismatch → blocked
- SYS-03 PO match with normalised supplier + PO number
- SYS-04 review router: `>= $10k` OR low-conf OR mismatch OR missing PO
- SYS-05 idempotent ERP write keyed on `(supplier_id, invoice_number)`
- SYS-06 single-row audit per posting attempt
- SYS-07 scorecard reporter

**Runtime evidence** (`scripts/verify_pipeline.py`):
- OLA-1 extraction: 21/25 correct (threshold ≥ 18)
- OLA-2 arithmetic: 5 mismatches flagged, 0 leaked to ERP
- OLA-3 duplicates: 0 extra postings on 3 replays
- OLA-4 holds: 10 forced-review invoices, 0 auto-post leaks
- OLA-5 audit: 28/28 complete
- OLA-6 spec gate: `--target-phase COMPLETED` exits 0

---

## Screenshot

![Invoice ERP Streamlit viewer](mvp/screenshot.png)

---

## Run it

```bash
python -m mvp.run --data data --out out
python scripts/verify_pipeline.py

pip install -r mvp/requirements.txt
streamlit run mvp/app.py
```

---

## Deliverables

[STATE](STATE.md) · [DISCOVERY](DISCOVERY.md) · [RECON](RECON.md) · [BRD](BRD.md) · [SRD](SRD.md) · [UML](uml/) · [PLAN](PLAN.md) · [VERIFICATION](VERIFICATION.md) · [HANDOFF](HANDOFF.md)
