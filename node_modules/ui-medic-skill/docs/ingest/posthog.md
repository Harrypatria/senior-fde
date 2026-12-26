# PostHog → UI Medic normalised event

Maps a PostHog capture event (web `$autocapture` or custom) to the
shape required by `schemas/telemetry-event.schema.json`. The
normaliser is `scripts/ingest.py`.

## Field mapping

| UI Medic field | PostHog source | Notes |
| --- | --- | --- |
| `event_name` | derived from PostHog `event` | `$autocapture` + `elements[0].tag_name == "a"` or `button` → `ui.click`. `$pageview` → `ui.navigation`. `$exception` → `ui.js_error`. `$web_vitals` → `ui.web_vital`. Unmapped events are dropped, not coerced. |
| `timestamp` | `timestamp` | ISO-8601 UTC; PostHog already emits this. |
| `source` | constant `posthog` | — |
| `environment` | `properties.$environment` or caller argument | PostHog does not standardise this. |
| `route` | `properties.$pathname` or `properties.$current_url` path | Strip origin and query unless the engagement explicitly keeps them. |
| `component_id` | `elements[0].attr__data-testid` → `elements[0].attr__id` → `elements[0].text` | First non-null wins. Tag names are a last resort. |
| `session_id` | `properties.$session_id` | — |
| `user_id_pseudonymous` | `distinct_id` | PostHog distinct_id is already pseudonymous when the project is configured for it; otherwise redact before ingest. |
| `interaction_id` | `uuid` | PostHog event UUID. |
| `correlation_id` | `properties.correlation_id` | Convention: set by the SDK if the app uses trace propagation. |
| `duration_ms` | `properties.duration_ms` or null | PostHog clicks have none by default. |
| `outcome` | derived | `visible_state_transition` only when corroborating evidence exists. Default: null. |
| `properties` | selected `properties.*` | Allow-list in `scripts/ingest.py`. Do not pass the whole bag. |
| `privacy.consent_state` | caller argument | PostHog does not carry consent per event — the ingest caller supplies it from the owner's consent model. |
| `privacy.masked` | `true` unless explicitly set by caller | Default-safe. |
| `privacy.sampling_rate` | caller argument | PostHog returns captured events only — the denominator must come from project settings. |
| `vendor_properties.vendor` | constant `posthog` | — |
| `vendor_properties.distinct_id` | `distinct_id` | Preserved for join-back to PostHog UI. |
| `vendor_properties.event_id` | `uuid` | — |
| `vendor_properties.release` | `properties.$lib_version` or project release | — |
| `vendor_properties.extras` | subset of `properties.*` | Allow-listed: `$lib`, `$lib_version`, `$current_url`, `$pathname`, `$browser`, `$os`. Nothing else. |

## What the adapter does not do

- It does not look up the owning user in the PostHog Persons API.
- It does not pull session replay frames.
- It does not infer causality between events (`ui-telemetry-correlation`
  owns that; this adapter only normalises shape).

## Running

```bash
python scripts/ingest.py --vendor posthog --input event.json \
    --environment production --consent granted_analytics
```

Output is a single normalised event on stdout, or a stream of events
when the input is a JSONL file.
