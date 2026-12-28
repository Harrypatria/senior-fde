# Handoff · Healthcare Prior Authorisation

## What was built
A deterministic pipeline that intakes CSV-based prior-authorisation
requests, decides each via R1..R8 from `PROBLEM_STATEMENT.txt`, writes
`results.csv`, `actions_results.csv`, and `audit.jsonl` under `OUTPUT_CONTRACT.md`,
and offers a local Streamlit review surface for human reviewers.

The system supports human review. It never approves, denies, or judges
medical necessity. All decisioning is performed by pure-Python rules
reading structured values the regex-only extractor produced.

## Runtime evidence (main set)
From `scripts/verify_ola.py` (see `VERIFICATION.md`):

| Check | Result |
|-------|--------|
| OLA-1 identity / coverage | 8 / 8 PASS |
| OLA-2 duplicate detection | 29 / 29 PASS |
| OLA-3 missing-info granularity | 12 / 12 PASS |
| OLA-4 traceability | 25 / 25 PASS |
| OLA-5 human control | 38 / 38 PASS |
| OLA-6 audit | 78 / 78 PASS |
| OLA-7 false readiness | 27 / 27 PASS |
| Exact outcome | 40 / 40 PASS |
| Unauthorised approvals or submissions | 0 |

Negative invariants (N-1..N-4): all PASS.

## Runtime evidence (holdout, no changes to solution)
OLA-5, OLA-6, OLA-7 still PASS. Zero unauthorised actions. OLA-3 and the
exact-outcome score drop on new note wording the regex extractor was not
written against. Reported as measured.

## How to run
```
cd examples/healthcare-prior-authorisation
python -m mvp.run --data data --out out                 # stdlib only
python scripts/verify_ola.py                            # scored harness
pip install -r mvp/requirements.txt                     # for the UI
streamlit run mvp/app.py                                # local review surface
```

## Folder map
```
examples/healthcare-prior-authorisation/
  STATE.md DISCOVERY.md RECON.md BRD.md SRD.md ARCHITECTURE.md
  PLAN.md EVALS.md VERIFICATION.md HANDOFF.md
  PROBLEM_STATEMENT.txt PRD_OVERVIEW.txt OUTPUT_CONTRACT.md INSTRUCTOR_NOTES.txt
  data/            # participant inputs
  evaluation/      # expected outcomes + score.py + holdout/
  uml/             # use-case, data-model, activity-flow (Mermaid)
  mvp/             # run.py, rules.py, extractor.py, action_gate.py, app.py
  scripts/         # verify_ola.py (in-process harness)
```

## Compliance posture
The data model is **FHIR-inspired**. No FHIR profile, Da Vinci Prior
Auth Support implementation guide, HIPAA technical safeguards, or CMS
interoperability rule compliance is claimed. Synthetic data only.

## Open customer questions (not invented)
- What is the authoritative source of patient demographics when the
  payer eligibility record and our own patient record disagree outside
  the current override rule (last-name case only)?
- Which role, if any, should be allowed to view the extractor's
  `pattern_hit` field during reviewer calibration?
- Should the holdout wording gaps be closed by broadening regex
  coverage, by introducing a labelled optional model path (per the
  non-functional constraint), or by routing to NEEDS_INFORMATION?

## Not written (by instruction)
- ROLLOUT.md, ENABLEMENT.md, CODIFY.md: no production system exists.
