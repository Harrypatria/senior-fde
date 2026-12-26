# Sentry → UI Medic normalised event

Maps a Sentry event (error, transaction, or breadcrumb) to the shape
required by `schemas/telemetry-event.schema.json`. The normaliser is
`scripts/ingest.py`.

## Field mapping

| UI Medic field | Sentry source | Notes |
| --- | --- | --- |
| `event_name` | derived | `type == "error"` → `ui.js_error`. `type == "transaction"` with op `navigation` → `ui.navigation`. Breadcrumb `category == "ui.click"` → `ui.click`. `measurements.*` present on a web vital transaction → `ui.web_vital`. Unmapped types are dropped. |
| `timestamp` | `timestamp` (ISO-8601) | Transactions use `start_timestamp`. |
| `source` | constant `sentry` | — |
| `environment` | `environment` | Sentry carries this per-event. |
| `route` | `request.url` path, or `contexts.trace.transaction` | Strip origin and query. |
| `component_id` | breadcrumb `message` or error frame component | Optional; frame-derived values are candidate-quality only. |
| `session_id` | `contexts.app.app_start_type` + `sdk.integrations["sessions"]` session id | Sentry user sessions are lossy; fall back to null. |
| `user_id_pseudonymous` | `user.id` or `user.username` | Strip email. Require that the project ID scrubber is on. |
| `interaction_id` | `event_id` | — |
| `correlation_id` | `contexts.trace.trace_id` | W3C traceparent compatible. |
| `duration_ms` | `(end_timestamp − start_timestamp) * 1000` | Transactions only. |
| `outcome` | derived | Errors → `error`. Transactions with `status != "ok"` → `error`. Otherwise null. |
| `properties` | selected `tags.*` | Allow-list in `scripts/ingest.py`. |
| `privacy.consent_state` | caller argument | Sentry events are typically treated as service telemetry, not user analytics; the ingest caller supplies the consent basis. |
| `privacy.masked` | `true` unless caller overrides | Sentry's PII scrubbing is a *project* setting; we do not rely on it. |
| `privacy.sampling_rate` | `contexts.trace.sample_rate` or project traces_sample_rate | — |
| `vendor_properties.vendor` | constant `sentry` | — |
| `vendor_properties.event_id` | `event_id` | — |
| `vendor_properties.release` | `release` | — |
| `vendor_properties.trace_id` | `contexts.trace.trace_id` | — |
| `vendor_properties.span_id` | `contexts.trace.span_id` | — |
| `vendor_properties.extras` | allow-listed subset | `sdk.name`, `sdk.version`, `platform`, `exception.values[0].type`. Stack frames are not copied here — they stay in Sentry. |

## What the adapter does not do

- It does not pull the full event payload (stack frames, breadcrumbs
  list, request body) into normalised events. Those stay in Sentry
  and are linked via `vendor_properties.event_id`.
- It does not deduplicate Sentry issue groups — grouping is Sentry's
  responsibility.
- It does not treat `user.email` or `user.ip_address` as valid inputs
  even when present: the adapter drops them.

## Running

```bash
python scripts/ingest.py --vendor sentry --input event.json \
    --environment production --consent service_telemetry
```
