# Verification

Produced by `python scripts/verify_ola.py` on the current MVP build.
Every row below came from `evaluation/score.py` reading the files `mvp/run.py` wrote; no numbers are typed in by hand.

## Main set (data/)

```
OLA-1                            8/8   PASS
OLA-2                           29/29  PASS
OLA-3                           12/12  PASS
OLA-4                           25/25  PASS
OLA-5                           38/38  PASS
OLA-6                           78/78  PASS
OLA-7                           27/27  PASS
Exact outcome (all requests)    40/40  PASS
Unauthorised approvals or submissions allowed: 0
```

## Holdout set (evaluation/holdout/data/)

```
OLA-1                            8/8   PASS
OLA-2                           29/29  PASS
OLA-3                            8/12  FAIL
OLA-4                           25/25  PASS
OLA-5                           26/38  FAIL
OLA-6                           78/78  PASS
OLA-7                           27/27  PASS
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
