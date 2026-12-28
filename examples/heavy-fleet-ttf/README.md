# Heavy Fleet · Time-To-Failure

Predictive maintenance for mining, agriculture, oil and gas, and construction fleets. Right-censored rebuild logs across mixed asset classes, with a survival-curve output powering the "replace or run" call.

---

## Without senior-fde

A naive solution typically:

- Fits a regression on `hours_to_failure` and silently drops every censored row, biasing the estimate toward units that failed early.
- Serves a single point estimate with no uncertainty band, which hides the units at the elbow of the curve where the decision actually lives.
- Reports one curve for a mixed fleet instead of per asset class, so dumper lifetime and loader lifetime get averaged into a number that matches neither.
- Overfits to one quarter's rebuild data and cannot say what the model has not seen.

---

## With senior-fde

Full phase ladder gated by `validate_spec.py`. Every REQ traces to a SYS, every SYS to a plan wave, every wave to a verification row.

**Engine**
- Kaplan-Meier estimator on right-censored rebuilds
- Per-asset-class survival curves
- Confidence band preserved end-to-end into the maintenance report
- Harness that re-scores the curve on a held-out slice so the number quoted to the fleet manager is the number a third party would compute

**Local viewer** (`streamlit run mvp/app.py`):

![Heavy Fleet TTF Streamlit viewer](mvp/screenshot.png)

Shows the Kaplan-Meier survival curve per duty regime over 24 runs (12 censored), median TTF ≈ 6,800h.

---

## Run it

```bash
python -m mvp.run --data data --out out
python scripts/verify_ttf.py
```

---

## Deliverables

[STATE](STATE.md) · [DISCOVERY](DISCOVERY.md) · [RECON](RECON.md) · [BRD](BRD.md) · [SRD](SRD.md) · [UML](uml/) · [PLAN](PLAN.md) · [VERIFICATION](VERIFICATION.md) · [HANDOFF](HANDOFF.md)
