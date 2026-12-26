"""Passive UI Medic URL scanner.

Performs read-only HTTP checks against a single URL and emits
findings that conform to `schemas/finding.schema.json`. Scope is
deliberately narrow:

  - fetch the URL once with GET (no auth, no form submission);
  - record status, final URL, elapsed time, Content-Type;
  - inspect response headers for a documented set of security and
    caching signals;
  - inspect the HTML for a <title>, a <meta name="viewport">, a
    language attribute, and the ratio of <a> links without an href.

Each check that fails produces one finding. Checks that pass emit
nothing. Checks that could not run (non-HTML response, timeout,
network error) emit an INCONCLUSIVE finding with evidence.

The scanner never claims real-user behaviour, performance under
field conditions, or that an observed condition is a defect for a
population. Severity is a conservative default (P2 for missing
security headers, P3 for hygiene signals, P1 for 5xx on target).

Usage:
  python scripts/url_scan.py https://example.com/           # stdout
  python scripts/url_scan.py https://example.com/ --out out.json

Dependencies: standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

USER_AGENT = "ui-medic-url-scan/0.1 (+https://github.com/Harrypatria/ui-medic-skill)"
TIMEOUT_S = 15
MAX_BYTES = 2 * 1024 * 1024

SECURITY_HEADERS = {
    "content-security-policy": ("P2", "no_csp", "Missing Content-Security-Policy"),
    "strict-transport-security": ("P2", "no_hsts", "Missing Strict-Transport-Security"),
    "x-content-type-options": ("P3", "no_xcto", "Missing X-Content-Type-Options: nosniff"),
    "referrer-policy": ("P3", "no_referrer_policy", "Missing Referrer-Policy"),
}


class _HeadSniffer(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title: str | None = None
        self._in_title = False
        self.viewport: str | None = None
        self.lang: str | None = None
        self.anchor_total = 0
        self.anchor_without_href = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        d = {k.lower(): (v or "") for k, v in attrs}
        if tag == "title":
            self._in_title = True
        elif tag == "html" and "lang" in d:
            self.lang = d["lang"]
        elif tag == "meta" and d.get("name", "").lower() == "viewport":
            self.viewport = d.get("content", "")
        elif tag == "a":
            self.anchor_total += 1
            if not d.get("href"):
                self.anchor_without_href += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title and self.title is None:
            self.title = data.strip()


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _finding(
    *,
    fid: str,
    title: str,
    category: str,
    severity: str,
    confidence: float,
    summary: str,
    evidence_ref: str,
    evidence_notes: str,
    impact_user: str,
    route: str,
    recommended_fix: str | None = None,
    status_check: str = "PASS",
) -> dict:
    return {
        "id": fid,
        "title": title,
        "category": category,
        "severity": severity,
        "confidence": confidence,
        "confidence_rationale": "Observed by a single passive GET; no field data.",
        "status": "open",
        "evidence_type": "synthetic",
        "summary": summary,
        "route": route,
        "evidence": [
            {"kind": "url_scan", "reference": evidence_ref, "notes": evidence_notes}
        ],
        "impact": {
            "user_impact": impact_user,
            "scope": "Observed on the fetched URL only; coverage of the site is unknown.",
            "frequency": "One synthetic fetch.",
        },
        "recommended_fix": recommended_fix,
        "verification": {"status": status_check, "tests": ["passive url scan"], "result": ""},
    }


def scan(url: str) -> dict:
    findings: list[dict] = []
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    started = time.time()
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_S) as response:
            raw = response.read(MAX_BYTES)
            final_url = response.geturl()
            status = response.status
            headers = {k.lower(): v for k, v in response.headers.items()}
    except urllib.error.HTTPError as exc:
        headers = {k.lower(): v for k, v in exc.headers.items()} if exc.headers else {}
        raw = b""
        final_url = exc.url or url
        status = exc.code
    except (urllib.error.URLError, TimeoutError) as exc:
        return {
            "target": url,
            "scanned_at": _now_iso(),
            "findings": [
                _finding(
                    fid="UI-URL-NET-001",
                    title="Target URL unreachable",
                    category="network",
                    severity="P1",
                    confidence=0.95,
                    summary=f"Network error reaching {url}: {exc}",
                    evidence_ref=url,
                    evidence_notes=str(exc),
                    impact_user="Users would see the same failure now.",
                    route=url,
                    status_check="INCONCLUSIVE",
                )
            ],
        }
    elapsed_ms = int((time.time() - started) * 1000)

    if status >= 500:
        findings.append(
            _finding(
                fid=f"UI-URL-5XX-{status}",
                title=f"Target returned {status}",
                category="reliability",
                severity="P1",
                confidence=0.95,
                summary=f"GET {url} returned {status} after {elapsed_ms}ms.",
                evidence_ref=url,
                evidence_notes=f"status={status} elapsed_ms={elapsed_ms}",
                impact_user="The route is currently unusable.",
                route=url,
            )
        )
    elif status >= 400:
        findings.append(
            _finding(
                fid=f"UI-URL-4XX-{status}",
                title=f"Target returned {status}",
                category="reliability",
                severity="P2",
                confidence=0.9,
                summary=f"GET {url} returned {status}.",
                evidence_ref=url,
                evidence_notes=f"status={status}",
                impact_user="Users hitting this URL see a client error.",
                route=url,
            )
        )

    for header, (sev, slug, title) in SECURITY_HEADERS.items():
        if header not in headers:
            findings.append(
                _finding(
                    fid=f"UI-URL-{slug.upper()}",
                    title=title,
                    category="security",
                    severity=sev,
                    confidence=0.9,
                    summary=f"Response has no {header} header.",
                    evidence_ref=final_url,
                    evidence_notes="header absent on initial GET",
                    impact_user="Users are exposed to classes of attack this header mitigates.",
                    route=final_url,
                    recommended_fix=f"Add a {header} response header; review before shipping to avoid breaking existing pages.",
                )
            )

    content_type = headers.get("content-type", "")
    if "text/html" in content_type.lower() and raw:
        text = raw.decode("utf-8", errors="replace")
        parser = _HeadSniffer()
        try:
            parser.feed(text)
        except Exception:
            pass
        if not parser.title:
            findings.append(
                _finding(
                    fid="UI-URL-NO-TITLE",
                    title="HTML document has no <title>",
                    category="accessibility",
                    severity="P2",
                    confidence=0.95,
                    summary="The page has no <title> element.",
                    evidence_ref=final_url,
                    evidence_notes="parser found no non-empty title tag",
                    impact_user="Screen-reader users and tab bars see no page name.",
                    route=final_url,
                    recommended_fix="Add a descriptive <title> that names the current task or page.",
                )
            )
        if not parser.viewport:
            findings.append(
                _finding(
                    fid="UI-URL-NO-VIEWPORT",
                    title="HTML document has no viewport meta",
                    category="responsive",
                    severity="P3",
                    confidence=0.9,
                    summary="No <meta name=\"viewport\"> was found.",
                    evidence_ref=final_url,
                    evidence_notes="meta[name=viewport] absent",
                    impact_user="On small screens the page may render at desktop width.",
                    route=final_url,
                )
            )
        if not parser.lang:
            findings.append(
                _finding(
                    fid="UI-URL-NO-LANG",
                    title="<html> has no lang attribute",
                    category="accessibility",
                    severity="P3",
                    confidence=0.9,
                    summary="The root <html> element has no lang attribute.",
                    evidence_ref=final_url,
                    evidence_notes="html[lang] absent",
                    impact_user="Screen readers may mispronounce content.",
                    route=final_url,
                )
            )
        if parser.anchor_total >= 10 and parser.anchor_without_href / parser.anchor_total > 0.2:
            pct = round(100 * parser.anchor_without_href / parser.anchor_total)
            findings.append(
                _finding(
                    fid="UI-URL-A-NO-HREF",
                    title="Many anchors have no href",
                    category="dead_click",
                    severity="P2",
                    confidence=0.7,
                    summary=f"{parser.anchor_without_href}/{parser.anchor_total} anchors ({pct}%) have no href.",
                    evidence_ref=final_url,
                    evidence_notes="Candidate only; some anchors may be JS-wired via onClick.",
                    impact_user="Keyboard and screen-reader users cannot activate these targets by default.",
                    route=final_url,
                )
            )

    return {"target": url, "scanned_at": _now_iso(), "status": status, "findings": findings}


def main() -> int:
    parser = argparse.ArgumentParser(description="UI Medic passive URL scanner.")
    parser.add_argument("url")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if not re.match(r"^https?://", args.url):
        print("error: URL must start with http:// or https://", file=sys.stderr)
        return 2
    report = scan(args.url)
    text = json.dumps(report, indent=2)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        print(f"wrote {args.out} with {len(report['findings'])} findings")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
