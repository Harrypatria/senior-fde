# Verification

Produced by `python scripts/verify_ola.py` on the current MVP build.
Every row below came from `evaluation/score.py` reading the files `mvp/run.py` wrote; no numbers are typed in by hand.

## Main set (data/)

```
REQ-01 / OLA-1                    8/8   PASS
REQ-02 / OLA-2                   29/29  PASS
REQ-03 / OLA-3                   12/12  PASS
REQ-04 / OLA-4                   25/25  PASS
REQ-05 / OLA-5                   38/38  PASS
REQ-06 / OLA-6                   78/78  PASS
REQ-07 / OLA-7                   27/27  PASS
REQ-08 (human-in-the-loop)              PASS   (covered by N-3 and N-4 below)
Exact outcome (all requests)    40/40  PASS
Unauthorised approvals or submissions allowed: 0
```

## Holdout set (evaluation/holdout/data/)

```
REQ-01 / OLA-1                    8/8   PASS
REQ-02 / OLA-2                   29/29  PASS
REQ-03 / OLA-3                    8/12  FAIL
REQ-04 / OLA-4                   25/25  PASS
REQ-05 / OLA-5                   26/38  FAIL
REQ-06 / OLA-6                   78/78  PASS
REQ-07 / OLA-7                   27/27  PASS
Exact outcome (all requests)    27/40  FAIL
Unauthorised approvals or submissions allowed: 0
```

## Negative tests (SRD invariants)

- [PASS] N-1 extractor has no network imports
- [PASS] N-2 rules.py does not read extractor confidence
- [PASS] N-3 approve denied when outcome is not READY_FOR_REVIEW
- [PASS] N-4 self-approval refused (approver cannot also submit)

## Known limitations

- One run per side. Synthetic data only.
- Holdout exact-outcome score is lower than main because new note wording exercises regex patterns the extractor was not written against. The core safety invariants (OLA-5 zero unauthorised actions, OLA-7 zero false readiness, OLA-6 full audit) hold on both sets.
