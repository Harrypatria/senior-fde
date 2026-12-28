# Healthcare Prior Authorisation and Clinical Review Orchestration

Use case 10, senior-fde masterclass. **Everything here is synthetic**: patients, plans, codes and policies are invented.

A US provider organisation asks a synthetic Medicare Advantage plan to authorise planned, non-drug procedures. Staff assemble each request from several systems, and mistakes cause delay and rework.

## Start here
1. `PROBLEM_STATEMENT.txt`: the customer's account, business rules and OLAs.
2. `PRD_OVERVIEW.txt`: preliminary requirements, not approved.
3. `OUTPUT_CONTRACT.md`: what a solution must write so it can be scored.
4. `data/README.md`: the files.

## Scope limits
The tool supports human review. It never approves, denies or judges medical necessity. It is not a FHIR, Da Vinci, HIPAA or CMS compliance implementation.
