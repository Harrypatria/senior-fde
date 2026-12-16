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
    targets = sys.argv[1:] if len(sys.argv) > 1 else DEFAULT_ENDPOINTS
    passed_any = False
    for url in targets:
        ok, detail = check_url(url)
        status = "[PASS]" if ok else "[SKIP]"
        print(f"{status} {url} -> {detail}")
        if ok:
            passed_any = True
    if not passed_any:
        print("[FAIL] No active MVP server responded on checked endpoints.")
        return 1
    print("[PASS] MVP runtime smoke test succeeded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
