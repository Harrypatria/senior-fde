#!/usr/bin/env python3
from __future__ import annotations

import sys
import urllib.error
import urllib.request

DEFAULT_ENDPOINTS = [
    "http://127.0.0.1:8000/",
    "http://127.0.0.1:8000/api/v1/assets",
    "http://127.0.0.1:8000/api/v1/survival-curves",
    "http://127.0.0.1:8000/health",
]


def check_url(url: str) -> tuple[bool, str]:
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=3) as resp:
            return (200 <= resp.status < 400, f"HTTP {resp.status}")
    except urllib.error.HTTPError as exc:
        return (False, f"HTTP {exc.code}")
    except Exception as exc:  # noqa: BLE001
        return (False, str(exc))


def main() -> int:
    explicit = sys.argv[1:]
    targets = explicit or DEFAULT_ENDPOINTS
    passed = failed = 0
    for url in targets:
        ok, detail = check_url(url)
        if ok:
            status = "[PASS]"
            passed += 1
        elif not explicit and detail == "HTTP 404":
            # The defaults are heavy-fleet routes; other MVPs may not have them.
            status = "[SKIP]"
        else:
            status = "[FAIL]"
            failed += 1
        print(f"{status} {url} -> {detail}")
    if not passed:
        print("[FAIL] No active MVP server responded on checked endpoints.")
        return 1
    if failed:
        print(f"[FAIL] {failed} of {len(targets)} checked endpoints failed.")
        return 1
    print("[PASS] MVP runtime smoke test succeeded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
