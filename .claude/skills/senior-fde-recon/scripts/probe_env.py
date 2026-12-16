#!/usr/bin/env python3
# Probe local workspace for manifests, env var names, and file-type distribution.
from __future__ import annotations

import json
import os
from pathlib import Path

IGNORE_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    ".next",
    "dist",
    "build",
}
MANIFESTS = (
    "package.json",
    "requirements.txt",
    "pyproject.toml",
    "go.mod",
    "Cargo.toml",
    "openapi.json",
    "swagger.yaml",
)


def main() -> None:
    found_manifests: list[str] = []
    env_keys: list[str] = []
    file_counts: dict[str, int] = {}

    for dirpath, dirnames, filenames in os.walk(Path(".")):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for fname in filenames:
            fpath = Path(dirpath) / fname
            if fname in MANIFESTS:
                found_manifests.append(str(fpath))
            if fname.startswith(".env"):
                try:
                    text = fpath.read_text(encoding="utf-8", errors="ignore")
                except OSError:
                    continue
                for line in text.splitlines():
                    if "=" in line and not line.strip().startswith("#"):
                        env_keys.append(line.split("=", 1)[0].strip())
            ext = fpath.suffix.lower() or "no_ext"
            file_counts[ext] = file_counts.get(ext, 0) + 1

    print(
        json.dumps(
            {
                "manifests": sorted(found_manifests),
                "env_var_names": sorted(set(env_keys)),
                "top_extensions": dict(
                    sorted(file_counts.items(), key=lambda x: x[1], reverse=True)[:10]
                ),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
