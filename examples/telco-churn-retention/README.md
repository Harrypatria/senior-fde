# Telco Churn Retention

Synthetic benchmark for a fictional mobile and broadband operator (anonymised
Asian-market setting; MYR illustrative). Prioritise a February 2026 retention
contact list under a fixed budget, with hard safety gates and network-driven
cases routed to service remediation. The system supports **human review only**
and never approves, denies, or sends a contact.

## Without senior-fde

A capable agent without the spec gate typically:

- Models churn with any convenient column, often including
  `final_account_status` or `contract_end_month_index` -> **post-decision
  leakage**; the quoted AUC lies.
- Floods 500-1,000 contacts chasing high baseline churn, ignoring treatment
  responsiveness and the 18,000 MYR budget.
- Discounts customers whose primary issue is a network outage, instead of
  routing them for service remediation.
- Produces a non-reproducible run; no replay key, no manifest, no byte-identical
  rerun.

## With senior-fde

The 09-HANDOFF gate forces every REQ to appear in `VERIFICATION.md` and rejects
any FAIL verdict. The result on the bundled data:

- **1,605 customers excluded** by policy (consent withdrawn, vulnerable, open
  complaint) - 0 leaked to the call list.
- **113 customers routed** to `service_action_queue.csv` as network-driven -
  0 discounted.
- Classifier AUC **0.570** on a time-held Oct-Nov 2025 split
  (`LogisticRegression`, chosen by `scripts/bakeoff.py` after beating five tree
  candidates; raw feature correlations top out near 0.08 by design, so a
  well-regularised linear model generalises best on this low-signal data).
- Per-segment uplift with 300-iter customer-level bootstrap 95% CIs;
  inconclusive cells withheld from selection.
- **0 contacts selected** on this budget: every (customer, offer) pair has
  `expected_net <= 0` once offer + contact cost are deducted. This is the
  correct, honest outcome under the brief's own guidance.
- Deterministic replay: `sha256(customer_id | scoring_date | offer_id)`; rerun
  is byte-identical.
- `run_manifest.json` records sklearn version, random seed, input and output
  sha256 hashes.

## Verification snapshot

```
REQ-01 / OLA-1  policy exclusions           PASS  1605/1605 excluded, 0 leaked
REQ-02 / OLA-2  network routing             PASS  113/113 routed, 0 discounted
REQ-03 / OLA-3  classifier AUC >= 0.55      PASS  AUC 0.570
REQ-04 / OLA-4  uplift with 95% CI          PASS  reported per (segment, offer)
REQ-05 / OLA-5  budget <= MYR 18,000        PASS  spent MYR 0 of 18,000
REQ-06 / OLA-6  deterministic replay        PASS  0 duplicate keys, byte-identical rerun
REQ-07 / OLA-7  run_manifest.json complete  PASS  4 input hashes, 5 output hashes
REQ-08 / OLA-8  usage unit reconciliation   PASS  GB and MB both detected and normalised
N-1  mvp/ has no references to evaluation/  PASS
N-2  feature allowlist excludes post-dec    PASS
```

## Run it

```bash
cd examples/telco-churn-retention
pip install -r mvp/requirements.txt

# writes all 6 deliverables to mvp/out/
python -m examples.telco-churn-retention.mvp.run

# run the OLA harness against hidden potential outcomes
python scripts/verify_ola.py

# read-only review UI
streamlit run mvp/app.py
```

## Review UI

![Telco churn retention review UI](mvp/screenshot.png)

Four tabs plus the OLA scorecard: Call List, Excluded (policy reasons),
Service Queue, Model Card. Read-only - never approves, denies, or sends a
contact.

## Honest caveats

- Synthetic data. No real operator, customer, or regulator represented. MYR is
  illustrative.
- Uplift CIs come from a 300-iter customer-level bootstrap. This is an
  uncertainty band, not a formal hypothesis test.
- 0 contacts is the honest outcome at this scoring month's economics. A real
  deployment would tune the confidence threshold, personalise uplift, or
  model margin horizon per segment - all noted as follow-ups in HANDOFF.md.
- The MVP never reads anything under `evaluation/`. Only
  `scripts/verify_ola.py` crosses that boundary.
