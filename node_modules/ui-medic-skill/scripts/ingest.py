"""Normalise PostHog and Sentry events into UI Medic telemetry events.

Reads one JSON object (or JSONL stream) and emits events that conform
to `schemas/telemetry-event.schema.json`. Mapping is documented in
`docs/ingest/posthog.md` and `docs/ingest/sentry.md`.

Usage:
  python scripts/ingest.py --vendor posthog --input event.json \
      --environment production --consent granted_analytics

  cat events.jsonl | python scripts/ingest.py --vendor sentry --stdin \
      --environment staging --consent service_telemetry

Unmapped vendor events are dropped (not coerced). The script never
copies free-text PII fields (email, ip_address, user.username unless
scrubbed) even when present in the input.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable
from urllib.parse import urlparse

POSTHOG_PROPERTY_ALLOWLIST = {
    "task", "step", "experiment", "variant", "feature_flag",
}
POSTHOG_EXTRAS_ALLOWLIST = {
    "$lib", "$lib_version", "$current_url", "$pathname", "$browser", "$os",
}
SENTRY_TAG_ALLOWLIST = {
    "task", "step", "experiment", "variant", "feature_flag",
    "release.stage", "runtime",
}
SENTRY_EXTRAS_ALLOWLIST = {
    "sdk.name", "sdk.version", "platform", "exception.type",
}

POSTHOG_EVENT_MAP = {
    "$pageview": "ui.navigation",
    "$pageleave": None,
    "$exception": "ui.js_error",
    "$web_vitals": "ui.web_vital",
    "$autocapture": "ui.click",
}


def _iso(ts) -> str | None:
    if ts is None:
        return None
    if isinstance(ts, (int, float)):
        return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    s = str(ts)
    # Accept already-ISO strings; trust the vendor's format.
    return s


def _route(url: str | None) -> str | None:
    if not url:
        return None
    try:
        parsed = urlparse(url)
        if parsed.scheme:
            return parsed.path or "/"
        return url.split("?", 1)[0]
    except Exception:
        return None


def _first(*values):
    for v in values:
        if v is not None and v != "":
            return v
    return None


def normalise_posthog(raw: dict, *, environment: str, consent: str) -> dict | None:
    event = raw.get("event")
    if event is None:
        return None
    event_name = POSTHOG_EVENT_MAP.get(event)
    if event_name is None:
        # Autocapture-style subkind: button vs link
        if event == "$autocapture":
            event_name = "ui.click"
        else:
            return None

    props = raw.get("properties", {}) or {}
    elements = raw.get("elements") or props.get("$elements") or []
    first_el = elements[0] if elements else {}

    extras = {k: v for k, v in props.items() if k in POSTHOG_EXTRAS_ALLOWLIST}
    properties = {k: v for k, v in props.items() if k in POSTHOG_PROPERTY_ALLOWLIST}

    route = _route(props.get("$pathname") or props.get("$current_url"))

    out = {
        "event_name": event_name,
        "timestamp": _iso(raw.get("timestamp")) or _iso(datetime.now(tz=timezone.utc).isoformat()),
        "source": "posthog",
        "environment": environment,
        "route": route,
        "component_id": _first(
            first_el.get("attr__data-testid"),
            first_el.get("attr__id"),
            first_el.get("text"),
        ),
        "session_id": props.get("$session_id"),
        "user_id_pseudonymous": raw.get("distinct_id"),
        "interaction_id": raw.get("uuid"),
        "correlation_id": props.get("correlation_id"),
        "duration_ms": props.get("duration_ms"),
        "outcome": None,
        "properties": properties,
        "privacy": {
            "consent_state": consent,
            "masked": True,
            "sampling_rate": None,
        },
        "vendor_properties": {
            "vendor": "posthog",
            "distinct_id": raw.get("distinct_id"),
            "event_id": raw.get("uuid"),
            "release": props.get("$lib_version"),
            "extras": extras,
        },
    }
    return out


def normalise_sentry(raw: dict, *, environment: str, consent: str) -> dict | None:
    etype = raw.get("type")
    event_name: str | None = None
    if etype == "transaction":
        op = (raw.get("contexts", {}).get("trace", {}) or {}).get("op", "")
        if op == "navigation":
            event_name = "ui.navigation"
        elif raw.get("measurements"):
            event_name = "ui.web_vital"
        else:
            event_name = None
    elif etype in (None, "error"):
        event_name = "ui.js_error"
    if event_name is None:
        return None

    contexts = raw.get("contexts", {}) or {}
    trace = contexts.get("trace", {}) or {}

    start = raw.get("start_timestamp")
    end = raw.get("timestamp") or raw.get("end_timestamp")
    duration_ms: float | None = None
    if isinstance(start, (int, float)) and isinstance(end, (int, float)):
        duration_ms = max(0.0, (end - start) * 1000)

    user = raw.get("user", {}) or {}
    pseudonymous = user.get("id")  # strip email/username/ip
    tags = raw.get("tags", {}) or {}
    properties = {k: v for k, v in tags.items() if k in SENTRY_TAG_ALLOWLIST}

    extras_src = {
        "sdk.name": (raw.get("sdk") or {}).get("name"),
        "sdk.version": (raw.get("sdk") or {}).get("version"),
        "platform": raw.get("platform"),
        "exception.type": (
            ((raw.get("exception") or {}).get("values") or [{}])[0].get("type")
        ),
    }
    extras = {k: v for k, v in extras_src.items() if k in SENTRY_EXTRAS_ALLOWLIST and v}

    outcome = None
    if etype == "error" or (etype is None and raw.get("exception")):
        outcome = "error"
    elif etype == "transaction" and trace.get("status") not in (None, "ok"):
        outcome = "error"

    request = raw.get("request", {}) or {}
    route = _route(request.get("url") or trace.get("transaction"))

    out = {
        "event_name": event_name,
        "timestamp": _iso(end) or _iso(raw.get("timestamp")),
        "source": "sentry",
        "environment": environment,
        "route": route,
        "component_id": None,
        "session_id": None,
        "user_id_pseudonymous": pseudonymous,
        "interaction_id": raw.get("event_id"),
        "correlation_id": trace.get("trace_id"),
        "duration_ms": duration_ms,
        "outcome": outcome,
        "properties": properties,
        "privacy": {
            "consent_state": consent,
            "masked": True,
            "sampling_rate": trace.get("sample_rate"),
        },
        "vendor_properties": {
            "vendor": "sentry",
            "event_id": raw.get("event_id"),
            "release": raw.get("release"),
            "trace_id": trace.get("trace_id"),
            "span_id": trace.get("span_id"),
            "extras": extras,
        },
    }
    return out


NORMALISERS = {"posthog": normalise_posthog, "sentry": normalise_sentry}


def _iter_inputs(path: Path | None, use_stdin: bool) -> Iterable[dict]:
    if use_stdin:
        buf = sys.stdin.read()
    else:
        assert path is not None
        buf = path.read_text(encoding="utf-8")
    buf = buf.strip()
    if not buf:
        return []
    # JSONL if first char is '{' and later has '\n{'
    if buf.startswith("[") or buf.startswith("{") and "\n{" not in buf:
        try:
            data = json.loads(buf)
        except json.JSONDecodeError:
            return _iter_jsonl(buf)
        return data if isinstance(data, list) else [data]
    return _iter_jsonl(buf)


def _iter_jsonl(buf: str) -> list[dict]:
    return [json.loads(line) for line in buf.splitlines() if line.strip()]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vendor", required=True, choices=sorted(NORMALISERS))
    parser.add_argument("--input", type=Path)
    parser.add_argument("--stdin", action="store_true")
    parser.add_argument("--environment", required=True)
    parser.add_argument("--consent", required=True)
    args = parser.parse_args()
    if not args.stdin and not args.input:
        parser.error("either --input PATH or --stdin is required")

    fn = NORMALISERS[args.vendor]
    out: list[dict] = []
    for raw in _iter_inputs(args.input, args.stdin):
        normalised = fn(raw, environment=args.environment, consent=args.consent)
        if normalised is not None:
            out.append(normalised)
    print(json.dumps(out if len(out) != 1 else out[0], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
