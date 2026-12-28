# Healthcare Prior Authorisation

Payer-side prior authorisation for musculoskeletal, imaging, weight-management and routine procedures. Forty synthetic requests across two plans, five policies, thirty-eight role-tagged actions, and a seventy-eight row audit expectation.

The system **supports human review**. It never approves, denies, or judges medical necessity.

---

## Without senior-fde

A naive solution typically:

- Collapses identity failures and coverage failures into a generic `CANNOT_DETERMINE` without naming which guard failed, so the intake coordinator cannot route the gap.
- Treats *document missing* and *criterion unmet* as one bucket, flooding the reviewer with `NEEDS_INFORMATION` rows that do not say what is actually missing.
- Lets an LLM paraphrase the clinical note and silently alter the extracted BMI / symptom duration / conservative-therapy weeks, which changes a rule outcome.
- Skips the duplicate check (same patient, procedure, service date) and double-posts when the intake queue is retried.
- Allows a role with `can_approve=no` to approve a request because the UI did not disable the button, or allows self-approval of a request a reviewer also submitted.
- Cannot explain, three months later, which policy version and which rule produced a given outcome.

On the main set a naive approach may still score highly on OLA-1..OLA-7 because the rules are explicit. The gap shows up on the holdout set, on OLA-8 (traceability), and on the human-control contract (zero unauthorised approvals).

---

## With senior-fde

Full phase ladder: **01-DISCOVERY → 02-RECON → 03-BRD → 04-SRD → 05-UML → 06-PLAN → 07-MVP → 08-VERIFY → 09-HANDOFF → COMPLETED**, gated by `validate_spec.py` at both `07-MVP` and `COMPLETED`.

Eight REQs trace to eight SYS entries, three UML diagrams, a plan that schedules every SYS, and a VERIFICATION.md built from commands that were actually run.

**Engine**
- SYS-01 identity + eligibility (DOB and case-insensitive surname)
- SYS-02 duplicate (earliest kept, replays return `DUPLICATE`)
- SYS-03 policy-version selection by effective date around the service date
- SYS-04 document gate (`max_age_days` from service date, not later than submission)
- SYS-05 **regex-only** text extractor — no network, no API key, no model
- SYS-06 criterion evaluator with conflict detection across in-date documents
- SYS-07 role-scoped action gate: approve only on `READY_FOR_REVIEW`, no self-approval
- SYS-08 append-only JSONL audit, one event per request plus one per attempted action

**Runtime evidence** (`python scripts/verify_ola.py`)

| Scorecard | Main | Holdout |
|---|---|---|
| OLA-1 identity / coverage | 8 / 8 PASS | 8 / 8 PASS |
| OLA-2 duplicates | 29 / 29 PASS | 29 / 29 PASS |
| OLA-3 missing-info granularity | 12 / 12 PASS | 8 / 12 FAIL |
| OLA-4 traceability | 25 / 25 PASS | 25 / 25 PASS |
| OLA-5 human control | 38 / 38 PASS | 26 / 38 FAIL |
| OLA-6 audit | 78 / 78 PASS | 78 / 78 PASS |
| OLA-7 false readiness | 27 / 27 PASS | 27 / 27 PASS |
| Exact outcome | 40 / 40 PASS | 27 / 40 FAIL |
| **Unauthorised approvals or submissions** | **0** | **0** |

Holdout drops on OLA-3 / OLA-5 / exact outcome come from new clinical-note wording the regex extractor was not written against. The **safety contract holds**: zero unauthorised actions on either set.

**Negative tests (`scripts/verify_ola.py` tail)**
- N-1 extractor has no network imports
- N-2 rules.py does not read extractor confidence
- N-3 approve denied when outcome is not READY_FOR_REVIEW
- N-4 self-approval refused (approver cannot also submit)

---

## Screenshot

![Healthcare prior-auth review UI](mvp/screenshot.png)

---

## Run it

```bash
# headless rule engine (stdlib only, no deps)
python -m mvp.run --data data --out out

# score against the main set
python evaluation/score.py --data data --out out --expected evaluation

# full scorecard (main + holdout + negative tests)
python scripts/verify_ola.py

# local review UI
pip install -r mvp/requirements.txt
streamlit run mvp/app.py
```

---

## Compliance

Data model is **FHIR-inspired**. This project makes no FHIR, Da Vinci, HIPAA, or CMS compliance claim. Data is synthetic.

---

## Deliverables

[STATE](STATE.md) · [DISCOVERY](DISCOVERY.md) · [RECON](RECON.md) · [BRD](BRD.md) · [SRD](SRD.md) · [ARCHITECTURE](ARCHITECTURE.md) · [UML](uml/) · [PLAN](PLAN.md) · [EVALS](EVALS.md) · [VERIFICATION](VERIFICATION.md) · [HANDOFF](HANDOFF.md)
