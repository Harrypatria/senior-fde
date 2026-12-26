# URL scanner (stage 06)

`scripts/url_scan.py` is UI Medic's passive URL scanner. It performs
one read-only HTTP GET against a URL and emits findings that conform
to `schemas/finding.schema.json`. It is the narrowest sufficient
implementation of the `BROWNFIELD_URL` entry mode described in the
root `SKILL.md`.

## Scope

- One unauthenticated GET.
- No form submission, no cookies planted, no auth probing.
- No JavaScript evaluation — the scanner reads the server-rendered
  HTML only.
- No field-data claims. Findings explicitly say "one synthetic fetch"
  and `scope: "Observed on the fetched URL only"`.

## What it checks

| Check | Severity | Finding id |
| --- | --- | --- |
| Status 5xx | P1 | `UI-URL-5XX-<status>` |
| Status 4xx | P2 | `UI-URL-4XX-<status>` |
| Missing `Content-Security-Policy` | P2 | `UI-URL-NO_CSP` |
| Missing `Strict-Transport-Security` | P2 | `UI-URL-NO_HSTS` |
| Missing `X-Content-Type-Options` | P3 | `UI-URL-NO_XCTO` |
| Missing `Referrer-Policy` | P3 | `UI-URL-NO_REFERRER_POLICY` |
| HTML without `<title>` | P2 | `UI-URL-NO-TITLE` |
| HTML without viewport meta | P3 | `UI-URL-NO-VIEWPORT` |
| `<html>` without `lang` | P3 | `UI-URL-NO-LANG` |
| >20% of `<a>` elements missing `href` (and ≥10 anchors) | P2 (candidate) | `UI-URL-A-NO-HREF` |
| Network error / timeout | P1 (INCONCLUSIVE) | `UI-URL-NET-001` |

Passes emit nothing. The anchor check is marked candidate — many
sites wire anchors via JavaScript.

## Boundaries

The scanner **does not** claim:
- that a header's presence makes the site secure (only that the
  signal was observed);
- any real-user frequency, LCP/INP/CLS, or session-level behaviour —
  that is `ui-performance-audit` + authorised telemetry, not this;
- that an anchor with no `href` is definitely a dead click — it is
  a candidate and routes through `ui-dead-click-detection` for
  corroboration.

## Usage

```bash
python scripts/url_scan.py https://example.com/
python scripts/url_scan.py https://example.com/ --out report.json
```

Stdlib only; no extra dependencies.

The output `findings[]` can be fed directly to `ui-severity-engine`,
`ui-root-cause`, and `ui-autofix` (with permission) without
transformation.

## Sample output

`examples/finding-url-scan.json` contains one real finding produced
by running the scanner against `https://example.com/`. CI validates
it against `schemas/finding.schema.json` on every push.

## What this scanner is not

- Not a replacement for Lighthouse, axe-core, or a real SAST tool.
- Not authorised to run against targets without the engagement's
  `T-001` authorisation (see `SECURITY.md`).
- Not a model of the application — it has no DOM, no state machine,
  and no route graph beyond the one URL it was given.
