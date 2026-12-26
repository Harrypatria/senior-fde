# UI Medic Telemetry Integration Contract

## Principles
- Read-only access for third-party analytics by default.
- Minimal event collection; no full replay by default.
- Consent-aware, privacy-preserving capture.
- No secrets, keystrokes, form values or sensitive DOM content.
- Clear distinction between synthetic tests and real production events.

## Normalised events
- `ui.click`
- `ui.dead_click_candidate`
- `ui.repeated_click_candidate`
- `ui.form_submit`
- `ui.form_error`
- `ui.navigation`
- `ui.js_error`
- `ui.network_error`
- `ui.state_change`
- `ui.web_vital`
- `ui.task_outcome`

## Required contextual properties
`route`, `component_id` where available, `timestamp`, `environment`, `source`, `interaction_id`, optional pseudonymous `session_id`, optional correlation ID, outcome, duration and privacy metadata.

## Identity rules
Do not collect identity if session-level analysis is sufficient. Do not equate sessions with users. User-level reporting requires a reliable source-defined identity model and privacy review.

## Event quality
Document event schema version, source, sampling, consent state, dropped events, deduplication, bot filtering, clock skew and retention.

## Example
See `examples/telemetry-event.json`.
