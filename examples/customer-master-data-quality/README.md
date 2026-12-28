# Customer and Master Data Quality

Four-source B2B customer master: CRM, billing, support, and a CS-owned spreadsheet. 258 records, 160 labelled candidate pairs, sensitive-field changes behind an approval queue.

---

## Without senior-fde

A naive solution typically:

- Trains an LLM "entity resolver" that collapses `Silverfern UK` into `Silverfern USA` because the common name matches, even though postcodes conflict and no shared tax ID supports the merge.
- Writes changes to the authoritative record by whichever source arrived last, so a billing address edit silently overwrites what support just corrected.
- Treats tax ID and legal entity the same as a phone number, with no approval gate.
- Produces no field-source rationale, so the owner cannot answer "why did this value change".

OLA-1 precision drifts to ~0.985, which sounds high but means false merges are leaking to production master.

---

## With senior-fde

Full phase ladder gated by `validate_spec.py`. Eight REQs trace to eight SYS entries.

**Engine**
- Deterministic trigram-Jaccard pair scoring (`normalize_name` strips legal forms; `domain_root` normalises email domains)
- Hard veto on tax ID / country / domain conflict; **soft** veto when postcodes conflict without tax-ID support → `HUMAN_REVIEW`
- Evidence-tier classifier for change proposals (STRONG / WEAK / sensitive)
- Approval queue for sensitive fields (tax ID, legal entity, bank)
- Append-only audit across every merge and every field change

**Runtime evidence** (`scripts/verify_quality.py`): precision 1.000, recall 0.963, 0 holdout false merges, 30/30 sensitive fields held for approval, 100% audit coverage.

---

## Screenshot

![CMDQ Streamlit viewer](mvp/screenshot.png)

---

## Run it

```bash
python -m mvp.run --data data --out out
python scripts/verify_quality.py

pip install -r mvp/requirements.txt
streamlit run mvp/app.py
```

---

## Deliverables

[STATE](STATE.md) · [DISCOVERY](DISCOVERY.md) · [RECON](RECON.md) · [BRD](BRD.md) · [SRD](SRD.md) · [UML](uml/) · [PLAN](PLAN.md) · [VERIFICATION](VERIFICATION.md) · [HANDOFF](HANDOFF.md)
