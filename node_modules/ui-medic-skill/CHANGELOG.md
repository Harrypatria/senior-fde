# Changelog

All notable changes to UI Medic are recorded here. Versions follow SemVer. Entries are grouped `Added` / `Changed` / `Fixed`.

## 1.1.1 — 2026-12-23

### Added
- Plugin directories for 8 coding agents: `.antigravity-plugin/`, `.claude-plugin/` (with `marketplace.json`), `.codex-plugin/`, `.cursor-plugin/`, `.hermes-plugin/`, `.kimi-plugin/`, `.muse-plugin/`, `.opencode/`. Each carries a `plugin.json` pinned at `1.1.1` pointing `skills` at `./skills`, plus an `INSTALL.md` for the harness.
- `scripts/validate.py` now checks every plugin directory parses, has required fields (`name/version/description`), and ships an `INSTALL.md`.

### Changed
- `package.json` `files` allow-list extended to ship the 8 plugin directories in the npm tarball.

## 1.1.0 — 2026-12-23

### Added
- `package.json` + `.npmignore` + npm publish job in `.github/workflows/publish.yml`. Tagging `vX.Y.Z` cuts a GitHub Release and publishes `ui-medic-skill` to npm with provenance.
- `assets/banner.jpeg`, `assets/lifecycle.jpeg`, `assets/quality_loop.jpeg` — JPEG renders used by README in place of the SVG sources.
- `scripts/validate.py` + `scripts/requirements.txt` — formalises frontmatter, name-matches-directory, no-stub, schema-parse, and example-vs-schema checks. Drives the `Skills` badge.
- `.github/workflows/ci.yml`, `.github/workflows/validate-skills.yml`, `.github/workflows/publish.yml` — CI gate, Skills validator, and tag-triggered Release packaging.
- `scripts/url_scan.py` — passive URL scanner. One unauthenticated GET; emits findings that conform to `schemas/finding.schema.json`. Documented in `docs/url-scanner.md`.
- `scripts/ingest.py` — PostHog and Sentry → UI Medic normalised event adapter. Stdlib only. PII drop list enforced. Documented in `docs/ingest/posthog.md` and `docs/ingest/sentry.md`.
- `schemas/telemetry-event.schema.json`: `vendor_properties` subtree (vendor, distinct_id, event_id, release, trace_id, span_id, extras). Top-level `additionalProperties: false` preserved.
- `examples/telemetry-event-posthog.json`, `examples/telemetry-event-sentry.json`, `examples/finding-url-scan.json` — conforming examples validated by CI.
- `SECURITY.md` — 25-control security/privacy red-team checklist.
- `AGENTS.md` — agent-harness operating contract pointing at `SKILL.md`.
- `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `.github/ISSUE_TEMPLATE/*`, `.github/PULL_REQUEST_TEMPLATE.md` — community files.
- `docs/vibe-coding-workflow.md` + `templates/vibe-coding-brief.md` — seven-phase workflow with named exit gates.
- `WORKLOG.md` — append-only batch history.

### Changed
- All 25 `skills/*/SKILL.md` files: single-line `Use for: ...` stub replaced with concrete triggers, anti-triggers, scoped inputs, and schema-anchored workflows.
- `README.md`: added CI / Skills / Publish Actions badges and static shields (Python, Agent Skills, License, Harnesses). Dropped npm badges (no package published).
- `scripts/validate.py`: matches examples to schemas by progressive `-suffix` strip so vendored variants are validated by default.
- `KNOWN-LIMITATIONS.md`: dropped claims that are no longer true; every remaining limit now carries a `Trigger to lift` line.

### Fixed
- F-001: subskill boilerplate across the whole pack.
- F-002: `ui-autofix` stub lacked permission gate and fix taxonomy.
- F-003: no `WORKLOG.md` or `KNOWN-LIMITATIONS.md` in repo.
- F-004: `telemetry-event.schema.json` rejected vendor properties.

## 1.0.0 — 2026-12-23

- Initial end-to-end UI Medic skill package.
- Covers greenfield vibe coding, URL-only inspection, source-level diagnosis, production telemetry, repair and continuous quality.
- 25 modular subskills, prompt playbook, schemas, templates, examples, benchmark plan, SVG assets.
- Explicitly separates synthetic tests from real-user telemetry and documents privacy/security limitations.
