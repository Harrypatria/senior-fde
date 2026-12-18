# ENABLEMENT.md reference template

```markdown
# ENABLEMENT.md

## Operator track
- Audience: merchandising planners (named attendees).
- Curriculum: decision UI tour (20 min); override workflow (20 min); refresh request (10 min).
- Lab: triage three live cases.
- Competency check: operator narrates each decision referencing DOS, cover, P50. [PASS/FAIL]

## Analyst track
- Audience: data owners (named attendees).
- Curriculum: lane schema (15 min); Kaplan-Meier intuition and censoring (30 min); EVALS.md workflow (30 min).
- Lab: add LANE-PRODUCE-D with 10 records (4 censored); regenerate EVALS.md.
- Competency check: analyst's EVALS.md row passes the gate unsupervised. [PASS/FAIL]

## Engineer track
- Audience: platform engineers (named attendees).
- Curriculum: repo tour (20 min); worker + breaker (30 min); rollback drill (30 min).
- Lab: POST /mock-erp/force-429, observe breaker, roll back from canary.
- Competency check: engineer completes full roll-back in under 10 minutes. [PASS/FAIL]

## Schedule
- Operator: 2026-W02, Weds. Attendees: ...
- Analyst: 2026-W02, Fri.  Attendees: ...
- Engineer: 2026-W03, Weds. Attendees: ...
```

Source: Palantir Echo (Forward Deployed Engineering enablement model).
