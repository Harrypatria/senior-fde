"""Validate UI Medic skill pack.

Checks:
  1. Every `skills/*/SKILL.md` has YAML frontmatter with `name` and `description`.
  2. Frontmatter `name` matches the directory name.
  3. No subskill carries the legacy `Use for: ...` single-line stub.
  4. Every JSON file in `schemas/` and `examples/` parses.
  5. Every example in `examples/` validates against the matching schema (by stem).
  6. Root `SKILL.md` has YAML frontmatter with `name` and `description`.

Exit code 0 on success, 1 on any failure. Prints a summary.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parent.parent
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---", re.DOTALL)


def load_frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = FRONTMATTER_RE.match(text)
    if not m:
        raise ValueError(f"{path}: missing YAML frontmatter")
    data = yaml.safe_load(m.group(1)) or {}
    if not isinstance(data, dict):
        raise ValueError(f"{path}: frontmatter is not a mapping")
    return data


def check_skill(path: Path, errors: list[str]) -> None:
    try:
        fm = load_frontmatter(path)
    except Exception as exc:
        errors.append(str(exc))
        return
    for key in ("name", "description"):
        if key not in fm:
            errors.append(f"{path}: frontmatter missing '{key}'")
    expected_name = path.parent.name
    if fm.get("name") != expected_name:
        errors.append(
            f"{path}: frontmatter name '{fm.get('name')}' != directory '{expected_name}'"
        )
    body = path.read_text(encoding="utf-8")
    if re.search(r"^Use for:\s*\S", body, re.MULTILINE):
        errors.append(f"{path}: legacy 'Use for: ...' stub present")


def check_root_skill(errors: list[str]) -> None:
    path = ROOT / "SKILL.md"
    try:
        fm = load_frontmatter(path)
    except Exception as exc:
        errors.append(str(exc))
        return
    for key in ("name", "description"):
        if key not in fm:
            errors.append(f"{path}: frontmatter missing '{key}'")


def check_json_files(errors: list[str]) -> None:
    for d in ("schemas", "examples"):
        for jf in sorted((ROOT / d).glob("*.json")):
            try:
                json.loads(jf.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append(f"{jf}: JSON parse failed: {exc}")


def _match_schema(stem: str, schemas: dict) -> Path | None:
    key = stem.removeprefix("sample-")
    while key:
        if key in schemas:
            return schemas[key]
        if "-" not in key:
            return None
        key = key.rsplit("-", 1)[0]
    return None


def check_example_conformance(errors: list[str]) -> None:
    schemas = {p.stem.replace(".schema", ""): p for p in (ROOT / "schemas").glob("*.schema.json")}
    for ex in sorted((ROOT / "examples").glob("*.json")):
        schema_path = _match_schema(ex.stem, schemas)
        if schema_path is None:
            errors.append(f"{ex}: no schema matches stem (tried progressive -suffix strip)")
            continue
        try:
            jsonschema.validate(
                json.loads(ex.read_text(encoding="utf-8")),
                json.loads(schema_path.read_text(encoding="utf-8")),
            )
        except jsonschema.ValidationError as exc:
            errors.append(
                f"{ex} does not conform to {schema_path.name}: {exc.message} at {list(exc.absolute_path)}"
            )


PLUGIN_DIRS = [
    ".antigravity-plugin",
    ".claude-plugin",
    ".codex-plugin",
    ".cursor-plugin",
    ".hermes-plugin",
    ".kimi-plugin",
    ".muse-plugin",
    ".opencode",
]


def check_plugins(errors: list[str]) -> int:
    checked = 0
    for name in PLUGIN_DIRS:
        d = ROOT / name
        if not d.is_dir():
            errors.append(f"missing plugin directory: {name}")
            continue
        install = d / "INSTALL.md"
        if not install.is_file():
            errors.append(f"{name}: missing INSTALL.md")
        plugin_json = d / "plugin.json"
        if plugin_json.is_file():
            try:
                data = json.loads(plugin_json.read_text(encoding="utf-8"))
                for field in ("name", "version", "description"):
                    if field not in data:
                        errors.append(f"{plugin_json}: missing '{field}'")
            except json.JSONDecodeError as exc:
                errors.append(f"{plugin_json}: invalid JSON: {exc}")
        elif name != ".opencode":
            errors.append(f"{name}: missing plugin.json")
        marketplace = d / "marketplace.json"
        if marketplace.is_file():
            try:
                json.loads(marketplace.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                errors.append(f"{marketplace}: invalid JSON: {exc}")
        checked += 1
    return checked


def main() -> int:
    errors: list[str] = []
    check_root_skill(errors)
    subskills = sorted((ROOT / "skills").glob("*/SKILL.md"))
    if not subskills:
        errors.append("no subskills found under skills/")
    for s in subskills:
        check_skill(s, errors)
    check_json_files(errors)
    check_example_conformance(errors)
    plugins_checked = check_plugins(errors)

    print(f"subskills checked: {len(subskills)}")
    print(f"plugins checked:   {plugins_checked}")
    if errors:
        print(f"errors: {len(errors)}")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
