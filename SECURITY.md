# Security Policy

## Threat model in short

senior-fde ships three kinds of artifact, each with a different trust boundary:

1. **Agent Skills** (`skills/*/SKILL.md` + `scripts/`) — loaded into an AI coding agent's context. A malicious skill description could trick an agent into running attacker-chosen commands.
2. **The npx installer** (`cli/index.mjs`) — runs on a contributor's machine during `npx github:Harrypatria/senior-fde`. A compromised installer could write outside the project directory or exfiltrate files.
3. **The showcase MVP** (`examples/heavy-fleet-ttf/mvp/`) — a FastAPI demo. Not intended for production; a vulnerability here matters only if someone forks it into production.

## Supported versions

Only the `main` branch receives security fixes. Pin to a tag or commit SHA if you need a stable surface.

## Reporting a vulnerability

**Do not open a public issue.** Instead, email **hpatria85@gmail.com** with:

- A description of the issue and the artifact affected (skill, installer, or showcase).
- Steps to reproduce, or a minimal proof-of-concept.
- The commit SHA you reproduced it on.
- Your name/handle if you want credit in the fix.

You should get an acknowledgement within **72 hours**. If you don't, please resend — mail filters are imperfect.

## Disclosure timeline

- **Day 0** — report received and acknowledged.
- **Day ≤ 7** — triage complete; severity assigned; a private branch with the fix starts.
- **Day ≤ 30** — fix merged to `main`, release cut, advisory published via GitHub Security Advisories, reporter credited (unless they ask otherwise).
- Longer timelines apply only if the fix requires coordinating with a downstream agent harness.

## Out of scope

- Reports that depend on a user running untrusted skill content on purpose (the whole point of an Agent Skill is to be loaded into agent context — treat skills from unknown authors the same way you'd treat a `curl | bash` script).
- The showcase SQLite DB and seed CSVs — they're synthetic.
- Rate-limit bypasses against the in-process `/mock-erp/work-orders` endpoint — it is explicitly a mock.

## Hardening checklist for operators

If you fork senior-fde and run its showcase anywhere beyond localhost, see the **Phase-2 Enterprise Hardening** table in [`examples/heavy-fleet-ttf/HANDOFF.md`](examples/heavy-fleet-ttf/HANDOFF.md) — it names the gates (VPC isolation, SSO/RBAC, managed Postgres, OpenTelemetry, KMS secrets, …) you have to put in place before the MVP is production-safe.
