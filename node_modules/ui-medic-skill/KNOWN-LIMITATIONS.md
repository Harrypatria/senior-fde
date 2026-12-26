---
name: ui-medic-known-limitations
description: What UI Medic cannot do today, and the trigger that would lift each limit.
---

# UI Medic — Known limitations

Grouped by capability area. Each item states the limit and the trigger that would lift it.

## Observation and evidence

- **No live production telemetry by default.** `scripts/url_scan.py` is a one-shot synthetic fetch; `scripts/ingest.py` normalises PostHog or Sentry payloads but does not stream them. No pipeline from a live source is shipped. **Trigger to lift:** a vendor connector that pulls or receives events against `schemas/telemetry-event.schema.json`.
- **Field performance is CrUX-only until OpenTelemetry is wired.** CrUX gives aggregated field performance for eligible origins; it is not per-session.
- **No video session replay.** `ui-session-analyser` and `ui-session-intelligence` read event streams, not replay frames. **Trigger to lift:** PostHog session replay export, consumed as events.

## Scanner coverage

- **`scripts/url_scan.py` is passive by design.** One unauthenticated GET; no JavaScript execution, no form submission, no cookie planting. It is not a Lighthouse or axe-core replacement.
- **No visual, responsive, or accessibility screenshot pipeline.** `ui-visual-audit`, `ui-responsive-audit`, `ui-accessibility-audit` describe the checks but rely on an external driver (Playwright, Lighthouse, axe-core) that is not bundled.
- **Authentication-gated routes require a synthetic account.** Not configured by default.

## Fix generation

- **`ui-autofix` defaults to `RECOMMEND`, never `REPAIR`.** Write access, target branch and acceptance tests must be supplied explicitly.
- **No deploy or merge.** Both require approval even after approval to write code.

## Schemas and data shape

- **`quality-report.schema.json` dimensions are numeric or null.** No unit is enforced; weights must be disclosed per report.
- **`vendor_properties` is bounded.** PostHog/Sentry/OTel fields have a documented slot, but unknown vendors are rejected by the enum. **Trigger to lift:** extend the `vendor` enum in `schemas/telemetry-event.schema.json` and add a mapping doc under `docs/ingest/`.

## Workflow integration

- **No connectors to Jira, Linear, or Slack.** Findings are emitted as JSON only. **Trigger to lift:** a thin mapper script per destination that reads `schemas/finding.schema.json`.
- **`publish.yml` builds a GitHub Release archive, nothing else.** No npm package, no Docker image, no skill marketplace push. **Trigger to lift:** choose a distribution target and add a job.

## Accuracy and benchmarks

- **No published benchmark suite.** `tests/benchmark-plan.md` is a plan; the fixture apps and expected findings are not yet shipped. **Trigger to lift:** stage 10 — build a labelled defect/clean-control corpus and measure precision/recall.

## What is NOT a limitation any more

- URL scanner exists (`scripts/url_scan.py`, stage 06).
- Telemetry schema accepts vendor fields via `vendor_properties` (stage 08).
- PostHog and Sentry ingest adapters exist (`scripts/ingest.py`).
- All 25 subskills carry concrete triggers and workflows — no boilerplate stub.
- CI gate is wired (`.github/workflows/ci.yml`, `.github/workflows/validate-skills.yml`).
