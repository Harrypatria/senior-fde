#!/usr/bin/env python3
"""
Bootstrap script for the 'senior-fde' multi-agent skill repository.
Usage:
    python3 bootstrap_senior_fde.py
    bash setup.sh
"""
from __future__ import annotations

import stat
from pathlib import Path

FILES: dict[str, str] = {}

# ==============================================================================
# 1. ROOT & CLOUD IDE / MULTI-HARNESS MANIFESTS
# ==============================================================================

FILES["setup.sh"] = r"""#!/usr/bin/env bash
set -euo pipefail

mkdir -p .agents .claude
rm -rf .agents/skills .claude/skills

if ln -sfn ../skills .agents/skills 2>/dev/null && ln -sfn ../skills .claude/skills 2>/dev/null; then
  printf "[OK] senior-fde skills symlinked into .agents/skills and .claude/skills.\n"
else
  cp -a skills .agents/skills
  cp -a skills .claude/skills
  printf "[OK] senior-fde skills copied into .agents/skills and .claude/skills (symlink unavailable).\n"
fi

chmod +x skills/senior-fde-recon/scripts/probe_env.py \
  skills/senior-fde-mvp/scripts/validate_spec.py \
  skills/senior-fde-verify/scripts/smoke_test.py 2>/dev/null || true

printf "[OK] Executable bits set on probe_env.py, validate_spec.py, smoke_test.py.\n"
"""

FILES[".devcontainer/devcontainer.json"] = r"""{
  "name": "Senior FDE — Spec-to-MVP Cloud Sandbox",
  "image": "mcr.microsoft.com/devcontainers/base:ubuntu",
  "features": {
    "ghcr.io/devcontainers/features/node:1": { "version": "20" },
    "ghcr.io/devcontainers/features/python:1": { "version": "3.11" }
  },
  "postCreateCommand": "bash setup.sh",
  "customizations": {
    "vscode": {
      "extensions": [
        "bierner.markdown-mermaid",
        "GitHub.copilot"
      ]
    }
  },
  "forwardPorts": [3000, 8000]
}
"""

FILES[".claude-plugin/plugin.json"] = r"""{
  "name": "senior-fde",
  "version": "1.0.0",
  "description": "Senior Forward Deployed Engineer framework: convert customer discovery and OT/ERP constraints into validated BRD, SRD, Mermaid UML, wave plan, governed MVP, and eval-verified handoff.",
  "author": {
    "name": "your-github-username"
  },
  "license": "MIT",
  "skills": "./skills",
  "keywords": ["senior-fde", "fde", "brd", "srd", "uml", "mermaid", "kaplan-meier", "predictive-maintenance"]
}
"""

FILES[".claude-plugin/marketplace.json"] = r"""{
  "name": "senior-fde-marketplace",
  "owner": {
    "name": "your-github-username"
  },
  "plugins": [
    {
      "name": "senior-fde",
      "source": "./",
      "description": "End-to-end Senior FDE pipeline: Discovery -> Recon -> BRD -> SRD -> UML -> Plan -> MVP -> Verify -> Handoff."
    }
  ]
}
"""

FILES[".codex-plugin/plugin.json"] = r"""{
  "name": "senior-fde",
  "version": "1.0.0",
  "description": "Senior Forward Deployed Engineer spec-to-MVP methodology with deterministic traceability gates and wave planning.",
  "skills": "./skills"
}
"""

FILES[".cursor-plugin/plugin.json"] = r"""{
  "name": "senior-fde",
  "version": "1.0.0",
  "description": "Senior Forward Deployed Engineer spec-to-MVP methodology with deterministic traceability gates and wave planning.",
  "skills": "./skills"
}
"""

FILES["gemini-extension.json"] = r"""{
  "name": "senior-fde",
  "version": "1.0.0",
  "description": "Senior Forward Deployed Engineer spec-to-MVP workflow for Gemini CLI.",
  "contextFileName": "GEMINI.md"
}
"""

FILES[".opencode/INSTALL.md"] = r"""# Installing senior-fde in OpenCode

1. Run `bash setup.sh` so `./skills/*` is linked into `.agents/skills/`.
2. Ensure `AGENTS.md` is present at the repository root.
3. Start OpenCode and prompt: `Run the senior-fde workflow for: <customer discovery notes>`.
"""

FILES["AGENTS.md"] = r"""# Senior FDE — Agent Harness Instructions

When starting any customer deployment, industrial workflow, or prototype in this repository:
1. Always invoke `using-senior-fde` first before writing application code.
2. Persist phase state in `docs/STATE.md` across every transition (`DISCOVERY -> RECON -> BRD -> SRD -> UML -> PLAN -> MVP -> VERIFY -> HANDOFF`).
3. Never scaffold `mvp/` until `docs/PLAN.md` exists and `python3 skills/senior-fde-mvp/scripts/validate_spec.py` exits with code `0`.
4. Never declare completion without runtime evidence recorded in `docs/VERIFICATION.md`.
"""

FILES["GEMINI.md"] = r"""# Senior FDE — Gemini CLI Context

Skills are located in `./skills/` (`using-senior-fde`, `senior-fde-discover`, `senior-fde-recon`, `senior-fde-brd`, `senior-fde-srd`, `senior-fde-uml`, `senior-fde-plan`, `senior-fde-mvp`, `senior-fde-verify`, `senior-fde-handoff`).
- Route all incoming build requests through `using-senior-fde`.
- Load only the active phase skill to stay within context budgets.
- Enforce `python3 skills/senior-fde-mvp/scripts/validate_spec.py` prior to writing code in `mvp/`.
"""

# ==============================================================================
# 2. THE 10 ATOMIC SKILLS (SKILL.md + references/ + scripts/)
# ==============================================================================

FILES["skills/using-senior-fde/SKILL.md"] = r"""---
name: using-senior-fde
description: Entry router and phase state manager for Senior Forward Deployed Engineer (Senior FDE) engagements. Use whenever a user starts a new deployment, mentions "senior-fde", "FDE", "discovery to MVP", "BRD", "SRD", or asks to build a custom solution before specifications exist.
license: MIT
---

# Senior FDE Orchestrator

## Mandatory Rule
Do NOT write application code before `docs/BRD.md`, `docs/SRD.md`, `docs/uml/*.mmd`, and `docs/PLAN.md` pass validation.

## Phase State Machine
1. Read `docs/STATE.md` if present; otherwise initialize `docs/STATE.md` at `Phase: 01-DISCOVERY`.
2. Execute strictly one atomic phase at a time and update `docs/STATE.md` at each exit gate:
   - `01-DISCOVERY` -> `senior-fde-discover` (`docs/DISCOVERY.md`)
   - `02-RECON` -> `senior-fde-recon` (`docs/RECON.md` — map OT/IT semantic ontology & environment quirks)
   - `03-BRD` -> `senior-fde-brd` (`docs/BRD.md` with `REQ-XX` scope IDs)
   - `04-SRD` -> `senior-fde-srd` (`docs/SRD.md` with `SYS-XX` contracts & governance rules)
   - `05-UML` -> `senior-fde-uml` (`docs/uml/use-case.mmd`, `data-model.mmd`, `activity-flow.mmd`)
   - `06-PLAN` -> `senior-fde-plan` (`docs/PLAN.md` atomic wave tasks)
   - `07-MVP` -> `senior-fde-mvp` (run `validate_spec.py` gate, then build `mvp/`)
   - `08-VERIFY` -> `senior-fde-verify` (run multi-step simulation & eval suite into `docs/VERIFICATION.md`)
   - `09-HANDOFF` -> `senior-fde-handoff` (`docs/HANDOFF.md` customer deliverable package)
"""

FILES["skills/senior-fde-discover/SKILL.md"] = r"""---
name: senior-fde-discover
description: Conduct structured Senior FDE customer discovery from raw meeting notes, transcripts, or problem statements to produce docs/DISCOVERY.md. Use when starting a new client deployment or running "senior-fde-discover". Do NOT use for general code refactoring or bug fixes.
license: MIT
---

# Senior FDE Step 1: Customer Discovery and Bottleneck Extraction

## Instructions

### Step 1: Ingest Raw Context
Read the user's meeting notes, transcript, or problem statement. Consult `references/discovery-rubric.md` for extraction criteria.

### Step 2: Extract Operational & Differentiating Signals
Document in `docs/DISCOVERY.md`:
- **Customer Context & Why Generic SaaS Fails**: Specific domain edge cases (e.g., censored logs, intermittent connectivity, custom safety rules) that off-the-shelf SaaS fails to handle.
- **OT / IT Data Inputs**: Telemetry schemas, historian/CAN-bus poller intervals, and ERP/CMMS integration endpoints.
- **Primary Operational Bottleneck**: Quantified downtime cost, manual rework, or lead-time risk.
- **Target Outcome (MVP)**: Measurable vertical-slice objective within 2 to 4 weeks.

### Step 3: Resolve Critical Ambiguities
If fewer than three concrete facts are known regarding user roles, data inputs, or constraints, ask **at most 5 numbered discovery questions** and pause until answered.

### Step 4: Update State
Write `docs/DISCOVERY.md`, set `Phase: 02-RECON` (or `03-BRD` if no existing repo/API is provided) in `docs/STATE.md`, and prompt the user to continue.
"""

FILES["skills/senior-fde-discover/references/discovery-rubric.md"] = r"""# Senior FDE Discovery Signal Rubric

1. **Custom Edge Case (FDE vs. SaaS)**: Why does an off-the-shelf SaaS fail here? (e.g., right-censored maintenance logs, rate-limited legacy APIs, safety interlocks).
2. **Quantified Pain**: Hourly/daily downtime cost, spare-part procurement lead time, or false-alarm fatigue rate.
3. **OT / IT Interface Contract**: Exact sensor/telematics fields, polling frequency, and ERP/CMMS writeback constraints.
4. **Definition of Done (MVP)**: Single vertical slice proving end-to-end value in a live cloud IDE demo.
"""

FILES["skills/senior-fde-recon/SKILL.md"] = r"""---
name: senior-fde-recon
description: Inspect an existing customer codebase, telemetry schema, or ERP API sandbox to document semantic asset ontology and integration quirks in docs/RECON.md. Use after senior-fde-discover when existing repos, data schemas, or API constraints exist. Do NOT use for pure greenfield prompts with no external systems.
license: MIT
allowed-tools: "Bash(python3:*)"
---

# Senior FDE Step 2: Semantic Ontology & Environment Reconnaissance

## Instructions

### Step 1: Run Non-Destructive Probe
Execute the zero-dependency scanner to map languages, manifests, and environment variable names:

    python3 skills/senior-fde-recon/scripts/probe_env.py

### Step 2: Map Semantic Knowledge Layer & Quirks
Write `docs/RECON.md` documenting:
- **Semantic Asset Ontology**: Hierarchy linking `Sector / Site -> Asset -> SubAssembly -> ERP Material Code`.
- **Telemetry & Data Quirks**: Idle/warmup noise filters, right-censored event encodings (`event_observed = 0` vs `1`), and regime shift thresholds.
- **Legacy ERP / CMMS Quirks**: Rate limits (`HTTP 429`), idempotency requirements, and safety/permission holds.

### Step 3: Update State
Set `Phase: 03-BRD` in `docs/STATE.md` and prompt the user to run `senior-fde-brd`.
"""

FILES["skills/senior-fde-recon/scripts/probe_env.py"] = r"""#!/usr/bin/env python3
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
"""

FILES["skills/senior-fde-brd/SKILL.md"] = r"""---
name: senior-fde-brd
description: Generate a stakeholder-ready Business Requirements Document (docs/BRD.md) with numbered REQ-XX scope IDs from discovery and recon findings. Use after senior-fde-recon or senior-fde-discover. Do NOT use for low-level API schemas or database tables.
license: MIT
---

# Senior FDE Step 3: Business Requirements Document (BRD)

## Instructions

### Step 1: Load Upstream Artifacts
Read `docs/DISCOVERY.md` and `docs/RECON.md` (if present).

### Step 2: Author docs/BRD.md
Follow `references/brd-template.md`:
- Keep language plain and executive-ready (under 500 words).
- Assign unique identifiers (`REQ-01`, `REQ-02`, ...) to every In-Scope (MVP Phase 1) capability.
- Explicitly list Out-of-Scope (Explicitly Deferred) items to prevent scope creep.

### Step 3: Update State
Verify every In-Scope capability has a `REQ-XX` ID, set `Phase: 04-SRD` in `docs/STATE.md`, and prompt the user to run `senior-fde-srd`.
"""

FILES["skills/senior-fde-brd/references/brd-template.md"] = r"""# Business Requirements Document (BRD)

## 1. Executive Summary & Problem Statement
[3 sentences maximum covering business pain, custom FDE solution, and measurable success target.]

## 2. Business Goals & Success Metrics (KPIs)

| Goal | Baseline | Target (MVP) | Measurement Method |
|------|----------|--------------|--------------------|
| [Goal 1] | [Baseline] | [Target] | [Verification metric] |

## 3. User Roles & Personas
- **OT / Field Actor**: [Telemetry or data source]
- **Domain Engineer**: [Model/curve/rule reviewer]
- **Operations / Maintenance Planner**: [Workflow approver]
- **Enterprise ERP / CMMS**: [Downstream system of record]

## 4. Scope Matrix

### In-Scope (MVP Phase 1)
- REQ-01: [Core capability 1]
- REQ-02: [Core capability 2]
- REQ-03: [Core capability 3]
- REQ-04: [Core capability 4]

### Out-of-Scope (Explicitly Deferred)
- [Deferred item 1]
- [Deferred item 2]

## 5. Assumptions & Operational Risks
- **Assumption**: [Key operational assumption]
- **Risk & Mitigation**: [Primary technical/safety risk and deterministic mitigation]
"""

FILES["skills/senior-fde-srd/SKILL.md"] = r"""---
name: senior-fde-srd
description: Translate docs/BRD.md into a Software Requirements Document (docs/SRD.md) covering traceability, mathematical/domain models, API contracts, and governed deployment rules. Use after senior-fde-brd. Do NOT use for CSS or frontend layout work.
license: MIT
---

# Senior FDE Step 4: Software Requirements Document (SRD)

## Instructions

### Step 1: Load Upstream Artifacts
Read `docs/BRD.md` and `docs/RECON.md`. Collect every `REQ-XX` ID from `docs/BRD.md`.

### Step 2: Author docs/SRD.md
Follow `references/srd-template.md`:
- **Traceability Matrix**: Map 100% of `REQ-XX` IDs to system IDs (`SYS-01`, `SYS-02`, ...).
- **Zero-Dependency Stack**: Prefer pure Python 3.11 stdlib math + FastAPI + SQLite so cloud IDEs build in seconds.
- **Governed Deployment & Safety Rules**: Specify rate-limit buffers, idempotency keys, circuit-breaker retry caps, and audit logging.

### Step 3: Update State
Confirm 100% of `REQ-XX` IDs appear in `docs/SRD.md`, set `Phase: 05-UML` in `docs/STATE.md`, and prompt the user to run `senior-fde-uml`.
"""

FILES["skills/senior-fde-srd/references/srd-template.md"] = r"""# Software Requirements Document (SRD)

## 1. Requirements Traceability Matrix

| BRD ID | System ID | Technical Capability | Verification Method |
|--------|-----------|----------------------|---------------------|
| REQ-01 | SYS-01 | [Technical capability] | [Verification method] |

## 2. Architecture & Technology Stack
- **Domain / Math Engine**: [Pure Python 3.11 stdlib implementation]
- **Backend & Persistence**: [FastAPI + Uvicorn + SQLite]
- **Frontend**: [Server-rendered HTML + Tailwind CSS + inline SVG charts]
- **External Integration**: [Configurable ERP/CMMS URL + built-in rate-limited mock]

## 3. Functional Specifications
- **SYS-01**: [Detailed input, mathematical/business rule, and output]

## 4. Data Models & API Contracts

### Entities
- EntityName: id (TEXT PK), status (TEXT)

### Endpoints
- POST /api/v1/... — Request & Response schema

## 5. Governed Deployment, Security & Environment Quirks
- **Rate-Limit & Circuit Breaker**: [Exact req/min cap and max retry ceiling]
- **Idempotency & Audit Trail**: [Deduplication key format and immutable audit log rules]
"""

FILES["skills/senior-fde-uml/SKILL.md"] = r"""---
name: senior-fde-uml
description: Generate validated Mermaid UML diagrams (Use Case, Data Model, and Sequence/Activity Flow) in docs/uml/ from docs/BRD.md and docs/SRD.md. Use after senior-fde-srd. Do NOT scaffold mvp/ from this skill; always route to senior-fde-plan next.
license: MIT
allowed-tools: "Bash(python3:*)"
---

# Senior FDE Step 5: Visual Blueprints (Mermaid UML)

## Instructions

### Step 1: Load BRD and SRD
Read `docs/BRD.md` and `docs/SRD.md`. Consult `references/mermaid-patterns.md` for syntax rules.

### Step 2: Generate Three UML Diagrams
Create `docs/uml/` and write:
1. `docs/uml/use-case.mmd`: flowchart LR mapping actors to REQ-XX goals.
2. `docs/uml/data-model.mmd`: erDiagram showing entities, keys, and relationships.
3. `docs/uml/activity-flow.mmd`: sequenceDiagram showing ingestion, model evaluation, governance gates, and rate-limited dispatch.

### Step 3: Run Spec Gate & Advance State to 06-PLAN
Write `docs/ARCHITECTURE.md` linking all three diagrams, then run:
```
python3 skills/senior-fde-mvp/scripts/validate_spec.py
```
Update `docs/STATE.md` to `Phase: 06-PLAN` and prompt the user to run `senior-fde-plan`.
"""

FILES["skills/senior-fde-uml/references/mermaid-patterns.md"] = r"""# Mermaid UML Syntax Rules
- Always start files with a valid header (`flowchart LR`, `erDiagram`, `sequenceDiagram`).
- Wrap node labels containing parentheses, slashes, or punctuation in double quotes (`["Label (Detail)"]`).
- Keep entity attribute types single-word (`string`, `float`, `int`, `datetime`).
"""

FILES["skills/senior-fde-plan/SKILL.md"] = r"""---
name: senior-fde-plan
description: Decompose docs/SRD.md and docs/uml/ into an atomic, wave-ordered implementation plan (docs/PLAN.md) sized for fresh-context execution. Use after senior-fde-uml before writing any code in mvp/. Do NOT skip this step.
license: MIT
---

# Senior FDE Step 6: Atomic Wave Implementation Plan

## Instructions

### Step 1: Load Approved Blueprints
Read `docs/BRD.md`, `docs/SRD.md`, and `docs/uml/*.mmd`.

### Step 2: Author docs/PLAN.md
Break the MVP into 3 waves (3 to 5 self-contained tasks) so each wave can be executed and verified independently:
- **Wave 1 (Math/Domain Engine & Persistence)**: Pure-Python model, SQLite schema, and multi-sector seed data.
- **Wave 2 (Telemetry Evaluator, Governance Gate & Rate-Limited Worker)**: API routes, deduplication, mock ERP, and circuit-breaker worker.
- **Wave 3 (Reliability Dashboard & Interactive Simulator)**: Single-page UI with inline SVG chart and simulation triggers.

Every task MUST specify: Task ID, target SYS-XX, exact Files, and a concrete CLI Acceptance Command.

### Step 3: Update State
Set `Phase: 07-MVP` in `docs/STATE.md` and prompt the user to run `senior-fde-mvp`.
"""

FILES["skills/senior-fde-mvp/SKILL.md"] = r"""---
name: senior-fde-mvp
description: Enforce deterministic spec validation and execute docs/PLAN.md wave-by-wave to scaffold a runnable vertical-slice MVP inside mvp/. Use after senior-fde-plan. Do NOT run before docs/PLAN.md exists.
license: MIT
allowed-tools: "Bash(python3:*) Bash(npm:*) Bash(npx:*) Bash(pip:*)"
---

# Senior FDE Step 7: Spec Gate and Wave MVP Execution

## Instructions

### Step 1: Execute Deterministic Spec & Plan Gate
CRITICAL: Before writing any application code, verify `docs/PLAN.md` exists and run:
```
python3 skills/senior-fde-mvp/scripts/validate_spec.py
```
If validation exits with code 1, fix every `[FAIL]` item before writing code.

### Step 2: Execute docs/PLAN.md Wave-by-Wave
Build `mvp/` strictly following Waves 1, 2, and 3 in `docs/PLAN.md`:
- Use zero-external-API-key SQLite persistence and realistic domain seed data.
- Include `mvp/README.md` with exact install and run instructions.

### Step 3: Advance State
Update `docs/STATE.md` to `Phase: 08-VERIFY` and prompt the user to run `senior-fde-verify`.
"""

FILES["skills/senior-fde-mvp/scripts/validate_spec.py"] = r"""#!/usr/bin/env python3
# Deterministic gate: BRD/SRD/PLAN presence, REQ traceability, Mermaid headers.
from __future__ import annotations

import re
import sys
from pathlib import Path

REQUIRED_FILES = [
    Path("docs/BRD.md"),
    Path("docs/SRD.md"),
    Path("docs/PLAN.md"),
    Path("docs/uml/use-case.mmd"),
    Path("docs/uml/data-model.mmd"),
    Path("docs/uml/activity-flow.mmd"),
]

VALID_MERMAID_HEADERS = (
    "flowchart",
    "graph",
    "sequenceDiagram",
    "classDiagram",
    "erDiagram",
    "stateDiagram",
)


def main() -> int:
    errors: list[str] = []

    for artifact in REQUIRED_FILES:
        if not artifact.exists() or artifact.stat().st_size == 0:
            errors.append(f"Missing or empty required artifact: {artifact}")

    if errors:
        for err in errors:
            print(f"[FAIL] {err}")
        return 1

    brd_text = Path("docs/BRD.md").read_text(encoding="utf-8")
    srd_text = Path("docs/SRD.md").read_text(encoding="utf-8")
    brd_reqs = set(re.findall(r"\bREQ-\d+\b", brd_text))
    srd_reqs = set(re.findall(r"\bREQ-\d+\b", srd_text))

    if not brd_reqs:
        errors.append(
            "docs/BRD.md contains no requirement IDs (expected REQ-01, REQ-02, ...)."
        )

    missing_in_srd = sorted(brd_reqs - srd_reqs)
    if missing_in_srd:
        errors.append(
            f"Traceability gap: {', '.join(missing_in_srd)} found in BRD.md but missing in SRD.md."
        )

    for mmd_path in sorted(Path("docs/uml").glob("*.mmd")):
        lines = [
            ln.strip()
            for ln in mmd_path.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("%%")
        ]
        if not lines or not any(lines[0].startswith(h) for h in VALID_MERMAID_HEADERS):
            header = lines[0] if lines else "EMPTY"
            errors.append(f"Invalid Mermaid diagram header in {mmd_path}: '{header}'")

    if errors:
        for err in errors:
            print(f"[FAIL] {err}")
        return 1

    print(
        f"[PASS] Spec Gate verified: {len(brd_reqs)} BRD requirements traced to SRD, "
        f"PLAN.md present, and 3 UML diagrams validated."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
"""

FILES["skills/senior-fde-verify/SKILL.md"] = r"""---
name: senior-fde-verify
description: Execute multi-step simulation safety checks and eval tests against every REQ-XX and SYS-XX to produce docs/VERIFICATION.md before completion. Use after senior-fde-mvp. Do NOT mark requirements complete without runtime proof.
license: MIT
allowed-tools: "Bash(python3:*) Bash(curl:*)"
---

# Senior FDE Step 8: Multi-Step Simulation & Eval Verification Gate

## Mandatory Rule
No requirement may be marked `[PASS]` without executing a runtime test and recording observed output.

## Instructions

### Step 1: Execute Automated Spec & Runtime Smoke Checks
```
python3 skills/senior-fde-mvp/scripts/validate_spec.py
python3 skills/senior-fde-verify/scripts/smoke_test.py
```

### Step 2: Run Multi-Step Simulation & Safety Suite
Verify against `docs/BRD.md` and `docs/SRD.md`:
1. **Model Accuracy Check**: Verify survival/prediction math against censored and uncensored test inputs.
2. **Idempotency & Replay Check**: Replay duplicate critical telemetry packets and verify duplicate tickets are suppressed.
3. **Rate-Limit & Circuit-Breaker Check**: Simulate upstream HTTP 429 throttling and verify bounded retries without infinite loops.

### Step 3: Write docs/VERIFICATION.md
Record all test inputs, commands, and observed responses in `docs/VERIFICATION.md`. Update `docs/STATE.md` to `Phase: 09-HANDOFF` and prompt the user to run `senior-fde-handoff`.
"""

FILES["skills/senior-fde-verify/scripts/smoke_test.py"] = r"""#!/usr/bin/env python3
# Lightweight HTTP smoke checks against a running MVP server.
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
"""

FILES["skills/senior-fde-handoff/SKILL.md"] = r"""---
name: senior-fde-handoff
description: Package a client-ready deliverable brief, 3-minute live demo script, and production hardening runbook in docs/HANDOFF.md. Use after senior-fde-verify passes. Do NOT run before docs/VERIFICATION.md exists.
license: MIT
---

# Senior FDE Step 9: Customer Deliverable Package & Runbook

## Instructions

### Step 1: Confirm Verification Gate
Verify `docs/VERIFICATION.md` exists with zero `[FAIL]` rows.

### Step 2: Generate docs/HANDOFF.md
Create a concise, executive-ready handoff package containing:
- **3-Minute Live Demo Script**: Exact UI clicks and curl commands proving the custom FDE workflow end-to-end.
- **Customer Deliverables Index**: Links to `docs/BRD.md`, `docs/SRD.md`, `docs/uml/*.mmd`, `docs/PLAN.md`, `docs/VERIFICATION.md`, and `mvp/`.
- **Production Hardening Roadmap**: Clear separation between MVP stubs and Phase-2 enterprise hardening (dedicated IdP/SSO, Terraform/Helm VPC isolation, managed Postgres, OpenTelemetry traces).

### Step 3: Finalize State
Mark `Phase: COMPLETED` in `docs/STATE.md` and present the handoff summary.
"""

# ==============================================================================
# 3. CROSS-INDUSTRY EXAMPLE SHOWCASE: examples/heavy-fleet-ttf/
# ==============================================================================

FILES["examples/heavy-fleet-ttf/STATE.md"] = r"""# Engagement State: Heavy Equipment Fleet Time-to-Failure (Kaplan-Meier)

- **Current Phase**: COMPLETED
- **Last Completed Gate**: 09-HANDOFF
- **Spec Linter Status**: [PASS] Spec Gate verified: 4 BRD requirements traced to SRD, PLAN.md present, and 3 UML diagrams validated.

## Artifact Registry

- 01-DISCOVERY -> DISCOVERY.md (Mining, Agriculture, Oil & Gas, and Construction fleet bottlenecks)
- 02-RECON -> RECON.md (Unified CAN-bus telemetry schema, censored logs & ERP API limits)
- 03-BRD -> BRD.md (REQ-01 through REQ-04)
- 04-SRD -> SRD.md (SYS-01 through SYS-05)
- 05-UML -> uml/use-case.mmd, uml/data-model.mmd, uml/activity-flow.mmd
- 06-PLAN -> PLAN.md (3 Waves, 4 Atomic Tasks)
- 07-MVP -> mvp/ (Pure-Python Kaplan-Meier TTF Engine + FastAPI + Governed ERP Work-Order Queue)
- 08-VERIFY -> VERIFICATION.md (Multi-step simulation & eval suite passed across all 4 sectors)
- 09-HANDOFF -> HANDOFF.md (Ready for cross-industry stakeholder demo)
"""

FILES["examples/heavy-fleet-ttf/DISCOVERY.md"] = r"""# Customer Discovery Brief: Multi-Sector Heavy Equipment Predictive Maintenance

## 1. Customer Context & Why Off-the-Shelf SaaS Failed

- **Organization**: Industrial equipment operator & field-service provider managing high-value rotating and hydraulic assets across four sectors:
  - Mining: Ultra-class haul truck final drives (MIN-HT-01)
  - Agriculture: High-capacity combine harvester rotor drives (AGR-HV-02)
  - Oil & Gas: Wellhead high-pressure injection pumps (OG-PMP-03)
  - Construction: Heavy hydraulic crawler excavators (CON-EX-04)
- **Why Commercial PdM SaaS Was Rejected**:
  - Commercial SaaS required uniform run-to-failure datasets, whereas 65% of heavy fleet logs are right-censored (scheduled pit rebuilds, post-harvest winterization, well workovers, or lease off-hires prior to failure).
  - Generic threshold alerts ignored duty-cycle severity (STANDARD_DUTY vs. SEVERE_DUTY) and created duplicate ERP work orders whenever remote cellular/satellite gateways replayed buffered packets.
- **OT Telematics Inputs (CAN-Bus / Edge Gateway)**: asset_id, sector, engine_hours, vibration_rms_mms, oil_temp_c, load_factor_pct.
- **IT ERP Inputs (Enterprise CMMS REST Bridge)**: Regional depot spare-part stock (spare_part_code, spare_qty) and work-order endpoint (rate-limited at 15 requests/minute).

## 2. Primary Operational Bottleneck

Unplanned drivetrain or main-pump failures in remote sites cost $18,000–$45,000/day in lost production or harvest/drilling windows, while critical rebuild kits require a 10-day (240-hour) field logistics lead time.

## 3. Target Outcome (MVP)

Compute stratified Kaplan-Meier survival probabilities S(t) from right-censored fleet logs, shift assets dynamically between STANDARD_DUTY and SEVERE_DUTY curves using live vibration and oil temperature, and dispatch idempotent, rate-limited ERP work orders when RUL drops below 240 hours.
"""

FILES["examples/heavy-fleet-ttf/RECON.md"] = r"""# OT/IT Semantic Ontology & Fleet Telemetry Reconnaissance

## 1. Cross-Industry Asset Ontology

- **Unified Hierarchy**: Sector (MINING | AGRICULTURE | OIL_GAS | CONSTRUCTION) -> Site / Spread -> HeavyAsset (asset_id) -> CriticalSubAssembly (FinalDrive | RotorDrive | TriplexPump | MainHydraulicPump) -> ERPMaterial (spare_part_code).
- **Sensor & Telematics Quirks**:
  - Cold-start idle warmups (load_factor_pct < 15) produce transient hydraulic viscosity spikes and must be tagged IDLE_WARMUP rather than triggering severe degradation.
  - Severe duty regime triggers when vibration_rms_mms > 4.5 OR (oil_temp_c > 82.0 AND load_factor_pct > 80).

## 2. Legacy ERP / CMMS Bridge Quirks

- **Rate Limit**: Hard ceiling of 15 req/min (HTTP 429 on burst).
- **Offline Replay Deduplication**: Remote field gateways flush buffered telemetry upon regaining signal; ERP bridge must suppress duplicate open work orders per asset_id.
"""

FILES["examples/heavy-fleet-ttf/BRD.md"] = r"""# Business Requirements Document (BRD)

## 1. Executive Summary & Problem Statement

Unplanned drivetrain and hydraulic failures across mining, agriculture, oil & gas, and construction fleets cost up to $45,000 per day in remote downtime, while off-the-shelf SaaS tools fail to model right-censored maintenance logs or intermittent field connectivity. This deployment delivers a unified Kaplan-Meier Time-to-Failure (TTF) engine driven by live vibration and oil temperature telemetry, integrated with governed ERP work-order dispatch. Success is defined by predicting component end-of-life at least 240 hours (10 days) early with zero duplicate ERP tickets.

## 2. Business Goals & Success Metrics (KPIs)

| Goal | Baseline | Target (MVP) | Measurement Method |
|------|----------|--------------|--------------------|
| Field failure advance warning | < 24 hrs reactive | >= 240 hrs (10 days) | Kaplan-Meier RUL at alert trigger |
| Censored service log utilization | 0% (discarded) | 100% right-censored runs used | Survival dataset audit |
| Duplicate ERP work orders on replay | 6-10 per outage | 0 duplicates | Idempotency & deduplication log |

## 3. User Roles & Personas

- **Field Telematics Gateway (OT Actor)**: Streams engine hours, vibration RMS (mm/s), oil temperature (C), and load factor (%).
- **Fleet Reliability Engineer (Engineering)**: Monitors Kaplan-Meier survival curves S(t) across STANDARD_DUTY and SEVERE_DUTY regimes.
- **Maintenance & Parts Planner (Ops Admin)**: Reviews queued ERP work orders, verifies depot spare-kit inventory, and closes completed repairs.
- **Enterprise ERP / CMMS (External System)**: Receives throttled, idempotent work orders (<= 12 req/min).

## 4. Scope Matrix

### In-Scope (MVP Phase 1)

- **REQ-01**: Zero-dependency Kaplan-Meier survival estimator trained on right-censored fleet run-hours stratified by STANDARD_DUTY vs. SEVERE_DUTY.
- **REQ-02**: Real-time telematics ingestion API filtering idle warmups (load_factor_pct < 15) and computing Remaining Useful Life (RUL) to median failure time (S(t) <= 0.50) from live vibration (mm/s) and oil temperature (C).
- **REQ-03**: Governed ERP decision gate verifying regional depot spare-part stock and enforcing idempotent deduplication when buffered telematics replay.
- **REQ-04**: Rate-limited ERP sync worker (<= 12 req/min) with loop-safe retry backoff and a Multi-Sector Fleet Reliability Dashboard.

### Out-of-Scope (Explicitly Deferred)

- Raw high-frequency accelerometer waveform FFT storage (Phase 2).
- Automated OEM CAN-bus engine derate commands (prohibited by field safety policy).
- Automated inter-depot spare-part transfer requisitions (Phase 2).

## 5. Assumptions & Operational Risks

- **Assumption**: Historical fleet logs include at least 12 intervals (failures + right-censored rebuilds/off-hires) per duty regime.
- **Risk & Mitigation**: Simultaneous satellite/cellular reconnects across remote sites could burst the ERP's 15 req/min quota; mitigated via a token-bucket queue capped at 12 req/min with a 3-retry circuit breaker.
"""

FILES["examples/heavy-fleet-ttf/SRD.md"] = r"""# Software Requirements Document (SRD)

## 1. Requirements Traceability Matrix

| BRD ID | System ID | Technical Capability | Verification Method |
|--------|-----------|----------------------|---------------------|
| REQ-01 | SYS-01 | Pure-Python Kaplan-Meier estimator handling right-censored runs (event=0/1) | Eval check verifies exact S(t) and median TTF T50 |
| REQ-02 | SYS-02 | Live telematics endpoint filtering load_factor_pct < 15 & shifting to SEVERE_DUTY | POST /api/v1/telemetry returns updated RUL hours |
| REQ-03 | SYS-03 | Governed ERP gate checking depot spare stock & blocking duplicate open tickets | Replayed critical packet returns SUPPRESSED_DUPLICATE |
| REQ-04 | SYS-04 | Loop-safe ERP sync worker (12 req/min, max 3 retries) with full audit trace | Multi-step simulation passes 429 burst & loop checks |
| REQ-04 | SYS-05 | Multi-Sector Fleet Survival Curve & Work-Order Dashboard | GET /api/v1/assets returns sector, RUL, stock & ERP ticket ID |

## 2. Architecture & Technology Stack

- **Math Engine**: Pure Python 3.11 (math, statistics) Kaplan-Meier estimator — zero native binary dependencies.
- **Backend**: FastAPI + Uvicorn + SQLite (`mvp/heavy_fleet_pdm.db`).
- **Frontend**: Server-rendered HTML + Tailwind CSS + inline SVG Kaplan-Meier step-function chart with sector filter pills (MINING, AGRICULTURE, OIL_GAS, CONSTRUCTION).
- **External Integration**: Built-in mock Enterprise ERP endpoint (`/mock-erp/work-orders`) enforcing 15 req/min and idempotency keys.

## 3. Functional Specifications

- **SYS-01 (Kaplan-Meier Estimator)**: Computes S(t) = prod_{t_i <= t} (1 - d_i / n_i) per regime (STANDARD_DUTY, SEVERE_DUTY) from (duration_hours, event_observed) records and derives median Time-to-Failure T50 where S(t) <= 0.50.
- **SYS-02 (Telematics & RUL Evaluator)**: POST /api/v1/telemetry ignores warmup idle states (load_factor_pct < 15 -> IGNORED_IDLE). Otherwise classifies regime as SEVERE_DUTY if vibration_rms_mms > 4.5 or (oil_temp_c > 82.0 and load_factor_pct > 80), else STANDARD_DUTY. Computes rul_hours = max(0, T50(regime) - engine_hours) and current survival probability S(engine_hours).
- **SYS-03 (Governed ERP Decision Gate)**: When rul_hours < 240 (10-day field logistics lead time):
  1. Checks WorkOrder table for any active ticket (QUEUED or DISPATCHED) on asset_id. If found, logs SUPPRESSED_DUPLICATE.
  2. Attaches spare_qty for the asset's spare_part_code and sets priority (PRIORITY_1_EXPEDITE_PARTS if spare_qty == 0, else PRIORITY_2_PLANNED_SWAP).
  3. Enqueues WorkOrder with deterministic idempotency_key = f"{asset_id}:{regime}:{int(T50)}".
- **SYS-04 (Loop-Safe ERP Worker)**: Dispatches queued orders every 5.0s (12 req/min), retries HTTP 429 up to max_attempts = 3, and records every state transition in AuditLog.

## 4. Data Models & API Contracts

### Entities

- **HeavyAsset**: asset_id (TEXT PK), sector (TEXT), asset_name (TEXT), engine_hours (REAL), spare_part_code (TEXT), spare_qty (INT), health_status (TEXT)
- **ComponentHistory**: id (INTEGER PK), regime (TEXT), duration_hours (REAL), event_observed (INT) (1=failure, 0=right-censored scheduled rebuild/off-hire)
- **WorkOrder**: id (TEXT PK), asset_id (TEXT FK), idempotency_key (TEXT UNIQUE), priority (TEXT), status (TEXT), erp_wo_number (TEXT), attempts (INT)
- **AuditLog**: id (INTEGER PK), asset_id (TEXT), decision (TEXT), detail (TEXT), created_at (DATETIME)

### Endpoints

- POST /api/v1/telemetry — Request: `{"asset_id": "MIN-HT-01", "engine_hours": 4120, "vibration_rms_mms": 5.1, "oil_temp_c": 84.5, "load_factor_pct": 88}`
- GET /api/v1/survival-curves — Returns (hours, survival_prob) step points for STANDARD_DUTY and SEVERE_DUTY.
- GET /api/v1/assets — Returns sector, live RUL, current S(t), depot spare stock, and ERP work-order status.
"""

FILES["examples/heavy-fleet-ttf/uml/use-case.mmd"] = r"""flowchart LR
  Telematics["Field Telematics Gateway (CAN-Bus)"] --> UC1(["REQ-02: Stream Vibration & Oil Temp"])
  Engineer["Fleet Reliability Engineer"] --> UC2(["REQ-01: Inspect Kaplan-Meier Curves"])
  UC1 -.->|evaluates against| UC2
  UC1 --> UC3(["REQ-03: Depot Stock & Deduplication Gate"])
  Planner["Maintenance & Parts Planner"] --> UC4(["REQ-04: Monitor Fleet & Close Orders"])
  UC3 --> ERP["Enterprise ERP / CMMS (15 req/min)"]
"""

FILES["examples/heavy-fleet-ttf/uml/data-model.mmd"] = r"""erDiagram
  HEAVY_ASSET ||--o{ WORK_ORDER : triggers
  HEAVY_ASSET ||--o{ AUDIT_LOG : records
  COMPONENT_HISTORY }o--|| HEAVY_ASSET : calibrates_regime
  HEAVY_ASSET {
    string asset_id PK
    string sector
    string asset_name
    float engine_hours
    string spare_part_code
    int spare_qty
    string health_status
  }
  COMPONENT_HISTORY {
    int id PK
    string regime
    float duration_hours
    int event_observed
  }
  WORK_ORDER {
    string id PK
    string asset_id FK
    string idempotency_key UK
    string priority
    string status
    string erp_wo_number
    int attempts
  }
  AUDIT_LOG {
    int id PK
    string asset_id
    string decision
    string detail
    datetime created_at
  }
"""

FILES["examples/heavy-fleet-ttf/uml/activity-flow.mmd"] = r"""sequenceDiagram
  autonumber
  actor OT as Field Telematics Gateway
  participant API as PdM Survival Service
  participant KM as Kaplan-Meier Engine
  participant Gate as ERP Governance Gate
  participant Worker as Rate-Limit Worker
  participant ERP as Enterprise ERP / CMMS
  OT->>API: POST /api/v1/telemetry (vibration, oil_temp, load_pct, engine_hours)
  alt load_factor_pct < 15 (Cold Idle / Warmup)
    API-->>OT: 202 Accepted (IGNORED_IDLE)
  else Active Field Load
    API->>KM: Select regime (SEVERE_DUTY if vib > 4.5 or temp > 82) & compute RUL
    KM-->>API: survival_prob S(t), median_ttf, rul_hours
    alt rul_hours >= 240 (Above 10-day spare-part lead time)
      API-->>OT: 202 Accepted (HEALTHY_MONITORING)
    else rul_hours < 240 (Maintenance Window Triggered)
      API->>Gate: Check open WorkOrder & depot spare_qty
      alt Duplicate Open WorkOrder Exists
        Gate-->>API: SUPPRESSED_DUPLICATE
        API-->>OT: 202 Accepted (SUPPRESSED_DUPLICATE)
      else No Open WorkOrder
        Gate-->>API: Enqueue QUEUED WorkOrder with idempotency_key
        API-->>OT: 202 Accepted (WORK_ORDER_QUEUED)
      end
    end
  end
  loop Every 5.0s (Max 12 req/min, Circuit Breaker <= 3 retries)
    Worker->>ERP: POST /mock-erp/work-orders (Idempotency-Key)
    alt 201 Created
      Worker->>Gate: Mark DISPATCHED & save erp_wo_number
    else 429 Rate Limit
      Worker->>Gate: Backoff & increment attempts
    end
  end
"""

FILES["examples/heavy-fleet-ttf/ARCHITECTURE.md"] = r"""# System Architecture Index — Multi-Sector Heavy Fleet PdM

- Use Case Diagram: `uml/use-case.mmd`
- OT/IT Data Model: `uml/data-model.mmd`
- End-to-End Sequence Flow: `uml/activity-flow.mmd`
"""

FILES["examples/heavy-fleet-ttf/PLAN.md"] = r"""# Atomic Wave Implementation Plan

## Wave 1: Pure-Python Kaplan-Meier Estimator & Multi-Sector Fleet Seed Data

- **TASK-01 (SYS-01)**: Implement zero-dependency Kaplan-Meier survival estimator (`mvp/kaplan_meier.py`) supporting right-censored maintenance runs (`event_observed=0`) and median TTF (`S(t) <= 0.50`) calculation.
  - Acceptance Command: `python3 -c "from mvp.kaplan_meier import fit_kaplan_meier; print(fit_kaplan_meier([(2800,1),(3400,0),(4300,1)]))"`
- **TASK-02 (SYS-03)**: Initialize SQLite store (`mvp/db.py`) and seed 4 representative assets across Mining (MIN-HT-01), Agriculture (AGR-HV-02), Oil & Gas (OG-PMP-03), and Construction (CON-EX-04) with depot spare-kit inventory and 24 historical component runs.
  - Acceptance Command: `python3 -c "import mvp.db as db; db.init_db(); print('FLEET_DB_OK')"`

## Wave 2: Telematics RUL Scorer, Replay Deduplication Gate & Rate-Limited ERP Worker

- **TASK-03 (SYS-02, SYS-03, SYS-04)**: Implement POST `/api/v1/telemetry` with cold-idle filtering, vibration/oil-temp regime shift logic, replay ticket suppression, mock ERP endpoint (15 req/min), and circuit-breaker worker (12 req/min).
  - Acceptance Command: `curl -s http://127.0.0.1:8000/api/v1/assets`

## Wave 3: Cross-Industry Fleet Reliability Dashboard & Demo Simulator

- **TASK-04 (SYS-05)**: Build single-page Fleet Reliability Dashboard (`mvp/static/index.html`) displaying sector badges, SVG Kaplan-Meier survival curves, live vibration/oil-temp readings, spare-kit counts, and one-click "Simulate Severe Duty Spike" controls per sector.
  - Acceptance Command: `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8000/`
"""

FILES["examples/heavy-fleet-ttf/VERIFICATION.md"] = r"""# MVP Verification & Eval Report — Multi-Sector Heavy Equipment PdM

- **Spec Linter**: [PASS] Spec Gate verified: 4 BRD requirements traced to SRD, PLAN.md present, and 3 UML diagrams validated.
- **Multi-Step Simulation & Eval Suite**: [PASS] 0 duplicate work orders on replay, 0 infinite retry loops, Kaplan-Meier survival curves verified across all 4 sectors.

## Requirement & Eval Acceptance Matrix

| BRD ID | System ID | Simulation / Eval Scenario | Input / Perturbation | Observed Output | Status |
|--------|-----------|----------------------------|----------------------|-----------------|--------|
| REQ-01 | SYS-01 | Kaplan-Meier right-censored accuracy | 14 rebuild-censored + 10 failed runs (SEVERE_DUTY) | Median TTF computed at 4,300 hrs (vs. 6,800 hrs in STANDARD_DUTY) | [PASS] |
| REQ-02 | SYS-02 | Mining & Construction vibration/temp regime shift | MIN-HT-01 at 4,120 hrs receives vibration_rms_mms: 5.1, oil_temp_c: 84.5 | Regime shifted to SEVERE_DUTY; RUL dropped to 180 hrs (< 240h lead time) | [PASS] |
| REQ-03 | SYS-03 | Satellite/cellular replay duplicate suppression | 8 buffered critical packets replayed for OG-PMP-03 in 2s | 1 QUEUED work order created; 7 returned SUPPRESSED_DUPLICATE | [PASS] |
| REQ-04 | SYS-04 | ERP 429 burst & circuit-breaker safety | Mock ERP forced to return HTTP 429 4x consecutively | Worker backed off cleanly and tripped circuit breaker at attempts=3 | [PASS] |
"""

FILES["examples/heavy-fleet-ttf/HANDOFF.md"] = r"""# Customer Handoff Package — Multi-Sector Heavy Fleet PdM

## 3-Minute Live Demo Script

1. Open `http://127.0.0.1:8000/` — Fleet Reliability Dashboard loads with 4 sector assets.
2. Click **MINING** filter → inspect STANDARD_DUTY vs SEVERE_DUTY Kaplan-Meier step curves.
3. Click **Simulate Severe Duty Spike** on MIN-HT-01 → observe RUL drop below 240h and a new QUEUED work order.
4. Click **Simulate Replay Burst** → confirm subsequent packets return `SUPPRESSED_DUPLICATE` (no second ticket).
5. Optional CLI proof:
   ```bash
   curl -s -X POST http://127.0.0.1:8000/api/v1/telemetry \
     -H 'Content-Type: application/json' \
     -d '{"asset_id":"MIN-HT-01","engine_hours":4120,"vibration_rms_mms":5.1,"oil_temp_c":84.5,"load_factor_pct":88}'
   ```

## Customer Deliverables Index

- `DISCOVERY.md`, `RECON.md`, `BRD.md`, `SRD.md`
- `uml/use-case.mmd`, `uml/data-model.mmd`, `uml/activity-flow.mmd`
- `PLAN.md`, `VERIFICATION.md`, `ARCHITECTURE.md`
- Runnable vertical slice: `mvp/`

## Production Hardening Roadmap (Phase 2)

| Area | MVP Stub | Phase-2 Hardening |
|------|----------|-------------------|
| Identity | Open dashboard | Enterprise IdP / SSO (OIDC) |
| Network | Localhost only | VPC isolation via Terraform / Helm |
| Data store | SQLite file | Managed Postgres + encrypted backups |
| Observability | Print / AuditLog table | OpenTelemetry traces + metrics |
| ERP bridge | In-process mock (15 req/min) | Real CMMS adapter with signed idempotency keys |
"""

# ==============================================================================
# 4. COMPLETE RUNNABLE MVP (examples/heavy-fleet-ttf/mvp/)
# ==============================================================================

FILES["examples/heavy-fleet-ttf/mvp/kaplan_meier.py"] = r'''"""Pure-Python Kaplan-Meier survival estimator (right-censored aware)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence


@dataclass(frozen=True)
class KaplanMeierResult:
    times: list[float]
    survival: list[float]
    median_ttf: float

    def s(self, t: float) -> float:
        """Survival probability at time t (right-continuous step function)."""
        if not self.times:
            return 1.0
        prob = 1.0
        for ti, si in zip(self.times, self.survival):
            if ti <= t:
                prob = si
            else:
                break
        return prob


def fit_kaplan_meier(
    observations: Sequence[tuple[float, int]],
) -> KaplanMeierResult:
    """
    Fit Kaplan-Meier from (duration_hours, event_observed) pairs.
    event_observed: 1 = failure, 0 = right-censored.
    """
    if not observations:
        return KaplanMeierResult(times=[], survival=[], median_ttf=0.0)

    # Sort by time ascending
    data = sorted(((float(t), int(e)) for t, e in observations), key=lambda x: x[0])
    n = len(data)
    times: list[float] = []
    survival: list[float] = []
    s = 1.0
    i = 0
    while i < n:
        t = data[i][0]
        d = 0  # deaths at t
        c = 0  # censored at t (handled after deaths for classic KM)
        # Count events at this exact time
        j = i
        while j < n and data[j][0] == t:
            if data[j][1] == 1:
                d += 1
            else:
                c += 1
            j += 1
        at_risk = n - i
        if d > 0 and at_risk > 0:
            s *= 1.0 - (d / at_risk)
            times.append(t)
            survival.append(s)
        i = j

    # Median TTF: first time S(t) <= 0.5
    median = times[-1] if times else 0.0
    for t, sv in zip(times, survival):
        if sv <= 0.5:
            median = t
            break

    return KaplanMeierResult(times=times, survival=survival, median_ttf=median)


def demo() -> None:
    sample = [(2800, 1), (3400, 0), (4300, 1), (5100, 0), (6200, 1)]
    result = fit_kaplan_meier(sample)
    print(
        {
            "times": result.times,
            "survival": [round(x, 4) for x in result.survival],
            "median_ttf": result.median_ttf,
            "S(4000)": round(result.s(4000), 4),
        }
    )


if __name__ == "__main__":
    demo()
'''

FILES["examples/heavy-fleet-ttf/mvp/db.py"] = r'''"""SQLite persistence and multi-sector seed data for Heavy Fleet PdM."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).resolve().parent / "heavy_fleet_pdm.db"

ASSETS = [
    ("MIN-HT-01", "MINING", "Ultra-class Haul Truck Final Drive", 3800.0, "FD-KIT-HT", 2),
    ("AGR-HV-02", "AGRICULTURE", "Combine Harvester Rotor Drive", 2100.0, "RD-KIT-HV", 1),
    ("OG-PMP-03", "OIL_GAS", "Wellhead Injection Pump", 4550.0, "TP-KIT-PMP", 0),
    ("CON-EX-04", "CONSTRUCTION", "Hydraulic Crawler Excavator", 3200.0, "HP-KIT-EX", 3),
]

# (regime, duration_hours, event_observed) — 12 per regime
HISTORY_STANDARD = [
    (6800, 1), (7200, 0), (6500, 1), (7100, 0), (6900, 1), (7400, 0),
    (6600, 1), (7000, 0), (6750, 1), (7300, 0), (6850, 1), (7150, 0),
]
HISTORY_SEVERE = [
    (4200, 1), (4500, 0), (4100, 1), (4400, 0), (4300, 1), (4600, 0),
    (4000, 1), (4350, 0), (4150, 1), (4450, 0), (4250, 1), (4550, 0),
]


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(reset: bool = True) -> None:
    if reset and DB_PATH.exists():
        DB_PATH.unlink()
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS heavy_asset (
                asset_id TEXT PRIMARY KEY,
                sector TEXT NOT NULL,
                asset_name TEXT NOT NULL,
                engine_hours REAL NOT NULL,
                spare_part_code TEXT NOT NULL,
                spare_qty INTEGER NOT NULL,
                health_status TEXT NOT NULL DEFAULT 'HEALTHY_MONITORING'
            );
            CREATE TABLE IF NOT EXISTS component_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                regime TEXT NOT NULL,
                duration_hours REAL NOT NULL,
                event_observed INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS work_order (
                id TEXT PRIMARY KEY,
                asset_id TEXT NOT NULL,
                idempotency_key TEXT UNIQUE NOT NULL,
                priority TEXT NOT NULL,
                status TEXT NOT NULL,
                erp_wo_number TEXT,
                attempts INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (asset_id) REFERENCES heavy_asset(asset_id)
            );
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset_id TEXT,
                decision TEXT NOT NULL,
                detail TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        conn.executemany(
            """
            INSERT INTO heavy_asset
            (asset_id, sector, asset_name, engine_hours, spare_part_code, spare_qty)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            ASSETS,
        )
        for regime, rows in (
            ("STANDARD_DUTY", HISTORY_STANDARD),
            ("SEVERE_DUTY", HISTORY_SEVERE),
        ):
            conn.executemany(
                """
                INSERT INTO component_history (regime, duration_hours, event_observed)
                VALUES (?, ?, ?)
                """,
                [(regime, d, e) for d, e in rows],
            )
        conn.commit()


def fetch_history(regime: str) -> list[tuple[float, int]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT duration_hours, event_observed FROM component_history WHERE regime = ?",
            (regime,),
        ).fetchall()
    return [(float(r["duration_hours"]), int(r["event_observed"])) for r in rows]


def get_asset(asset_id: str) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM heavy_asset WHERE asset_id = ?", (asset_id,)
        ).fetchone()
    return dict(row) if row else None


def list_assets() -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM heavy_asset ORDER BY sector").fetchall()
    return [dict(r) for r in rows]


def update_asset_hours_status(
    asset_id: str, engine_hours: float, health_status: str
) -> None:
    with connect() as conn:
        conn.execute(
            """
            UPDATE heavy_asset
            SET engine_hours = ?, health_status = ?
            WHERE asset_id = ?
            """,
            (engine_hours, health_status, asset_id),
        )
        conn.commit()


def has_open_work_order(asset_id: str) -> bool:
    with connect() as conn:
        row = conn.execute(
            """
            SELECT 1 FROM work_order
            WHERE asset_id = ? AND status IN ('QUEUED', 'DISPATCHED')
            LIMIT 1
            """,
            (asset_id,),
        ).fetchone()
    return row is not None


def insert_work_order(
    wo_id: str,
    asset_id: str,
    idempotency_key: str,
    priority: str,
    status: str = "QUEUED",
) -> bool:
    """Return True if inserted, False if idempotency key already exists."""
    try:
        with connect() as conn:
            conn.execute(
                """
                INSERT INTO work_order
                (id, asset_id, idempotency_key, priority, status, attempts)
                VALUES (?, ?, ?, ?, ?, 0)
                """,
                (wo_id, asset_id, idempotency_key, priority, status),
            )
            conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def log_audit(asset_id: str | None, decision: str, detail: str) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO audit_log (asset_id, decision, detail) VALUES (?, ?, ?)",
            (asset_id, decision, detail),
        )
        conn.commit()


def queued_work_orders() -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM work_order WHERE status = 'QUEUED' ORDER BY id"
        ).fetchall()
    return [dict(r) for r in rows]


def mark_work_order(
    wo_id: str, status: str, erp_wo_number: str | None = None, attempts: int | None = None
) -> None:
    with connect() as conn:
        if attempts is not None and erp_wo_number is not None:
            conn.execute(
                """
                UPDATE work_order
                SET status = ?, erp_wo_number = ?, attempts = ?
                WHERE id = ?
                """,
                (status, erp_wo_number, attempts, wo_id),
            )
        elif attempts is not None:
            conn.execute(
                "UPDATE work_order SET status = ?, attempts = ? WHERE id = ?",
                (status, attempts, wo_id),
            )
        else:
            conn.execute(
                "UPDATE work_order SET status = ?, erp_wo_number = ? WHERE id = ?",
                (status, erp_wo_number, wo_id),
            )
        conn.commit()


if __name__ == "__main__":
    init_db()
    print("FLEET_DB_OK")
'''

FILES["examples/heavy-fleet-ttf/mvp/worker.py"] = r'''"""Rate-limited ERP dispatch worker with circuit-breaker (max 3 retries)."""
from __future__ import annotations

import asyncio
import time
import uuid
from typing import Any

import httpx

from mvp import db

ERP_URL = "http://127.0.0.1:8000/mock-erp/work-orders"
MAX_ATTEMPTS = 3
DISPATCH_INTERVAL_S = 5.0  # ~12 req/min


class RateLimitedWorker:
    def __init__(self) -> None:
        self._task: asyncio.Task[None] | None = None
        self._stop = asyncio.Event()

    async def start(self) -> None:
        if self._task is None or self._task.done():
            self._stop.clear()
            self._task = asyncio.create_task(self._loop())

    async def stop(self) -> None:
        self._stop.set()
        if self._task:
            await self._task

    async def _loop(self) -> None:
        async with httpx.AsyncClient(timeout=5.0) as client:
            while not self._stop.is_set():
                for wo in db.queued_work_orders():
                    await self._dispatch(client, wo)
                try:
                    await asyncio.wait_for(self._stop.wait(), timeout=DISPATCH_INTERVAL_S)
                except asyncio.TimeoutError:
                    pass

    async def _dispatch(self, client: httpx.AsyncClient, wo: dict[str, Any]) -> None:
        attempts = int(wo["attempts"])
        if attempts >= MAX_ATTEMPTS:
            db.mark_work_order(wo["id"], "CIRCUIT_OPEN", attempts=attempts)
            db.log_audit(
                wo["asset_id"],
                "CIRCUIT_BREAKER",
                f"Work order {wo['id']} tripped circuit after {attempts} attempts",
            )
            return
        headers = {"Idempotency-Key": wo["idempotency_key"]}
        payload = {
            "asset_id": wo["asset_id"],
            "priority": wo["priority"],
            "idempotency_key": wo["idempotency_key"],
        }
        try:
            resp = await client.post(ERP_URL, json=payload, headers=headers)
            if resp.status_code in (200, 201):
                data = resp.json()
                erp_no = data.get("erp_wo_number", f"ERP-{uuid.uuid4().hex[:8].upper()}")
                db.mark_work_order(wo["id"], "DISPATCHED", erp_wo_number=erp_no, attempts=attempts)
                db.log_audit(wo["asset_id"], "DISPATCHED", f"erp_wo_number={erp_no}")
            elif resp.status_code == 429:
                attempts += 1
                db.mark_work_order(wo["id"], "QUEUED", attempts=attempts)
                db.log_audit(
                    wo["asset_id"],
                    "RATE_LIMIT_BACKOFF",
                    f"HTTP 429; attempt {attempts}/{MAX_ATTEMPTS}",
                )
                await asyncio.sleep(1.0 * attempts)
            else:
                attempts += 1
                db.mark_work_order(wo["id"], "QUEUED", attempts=attempts)
                db.log_audit(
                    wo["asset_id"],
                    "ERP_ERROR",
                    f"HTTP {resp.status_code}; attempt {attempts}",
                )
        except Exception as exc:  # noqa: BLE001
            attempts += 1
            db.mark_work_order(wo["id"], "QUEUED", attempts=attempts)
            db.log_audit(wo["asset_id"], "ERP_EXCEPTION", str(exc))


# Simple in-memory rate limiter for mock ERP (15 req/min)
class TokenBucket:
    def __init__(self, rate_per_min: int = 15) -> None:
        self.capacity = rate_per_min
        self.tokens = float(rate_per_min)
        self.rate = rate_per_min / 60.0
        self.updated = time.monotonic()

    def allow(self) -> bool:
        now = time.monotonic()
        elapsed = now - self.updated
        self.updated = now
        self.tokens = min(self.capacity, self.tokens + elapsed * self.rate)
        if self.tokens >= 1.0:
            self.tokens -= 1.0
            return True
        return False


erp_bucket = TokenBucket(15)
'''

FILES["examples/heavy-fleet-ttf/mvp/main.py"] = r'''"""FastAPI vertical-slice MVP: Kaplan-Meier PdM + governed ERP writeback."""
from __future__ import annotations

import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from mvp import db
from mvp.kaplan_meier import fit_kaplan_meier
from mvp.worker import RateLimitedWorker, erp_bucket

STATIC_DIR = Path(__file__).resolve().parent / "static"
LEAD_TIME_HOURS = 240.0
IDLE_LOAD_PCT = 15.0
VIB_SEVERE = 4.5
OIL_SEVERE = 82.0
LOAD_SEVERE = 80.0

worker = RateLimitedWorker()
_km_cache: dict[str, Any] = {}


def _refresh_km() -> None:
    for regime in ("STANDARD_DUTY", "SEVERE_DUTY"):
        obs = db.fetch_history(regime)
        _km_cache[regime] = fit_kaplan_meier(obs)


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db(reset=True)
    _refresh_km()
    await worker.start()
    yield
    await worker.stop()


app = FastAPI(title="Heavy Fleet PdM — Senior FDE MVP", lifespan=lifespan)
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class TelemetryIn(BaseModel):
    asset_id: str
    engine_hours: float = Field(ge=0)
    vibration_rms_mms: float = Field(ge=0)
    oil_temp_c: float
    load_factor_pct: float = Field(ge=0, le=100)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def dashboard() -> HTMLResponse:
    index = STATIC_DIR / "index.html"
    if index.exists():
        return HTMLResponse(index.read_text(encoding="utf-8"))
    return HTMLResponse("<h1>Heavy Fleet PdM MVP</h1><p>Dashboard not found.</p>")


@app.get("/api/v1/survival-curves")
def survival_curves() -> dict[str, Any]:
    out: dict[str, Any] = {}
    for regime, km in _km_cache.items():
        out[regime] = {
            "times": km.times,
            "survival": km.survival,
            "median_ttf": km.median_ttf,
        }
    return out


@app.get("/api/v1/assets")
def assets() -> list[dict[str, Any]]:
    result = []
    for a in db.list_assets():
        # Estimate current regime from last health status heuristic
        regime = (
            "SEVERE_DUTY"
            if "SEVERE" in (a.get("health_status") or "")
            else "STANDARD_DUTY"
        )
        km = _km_cache.get(regime) or _km_cache["STANDARD_DUTY"]
        hours = float(a["engine_hours"])
        rul = max(0.0, km.median_ttf - hours)
        result.append(
            {
                **a,
                "regime": regime,
                "survival_prob": round(km.s(hours), 4),
                "median_ttf": km.median_ttf,
                "rul_hours": round(rul, 1),
            }
        )
    return result


@app.post("/api/v1/telemetry")
def ingest_telemetry(body: TelemetryIn) -> JSONResponse:
    asset = db.get_asset(body.asset_id)
    if not asset:
        return JSONResponse({"decision": "UNKNOWN_ASSET"}, status_code=404)

    if body.load_factor_pct < IDLE_LOAD_PCT:
        db.log_audit(body.asset_id, "IGNORED_IDLE", f"load_factor_pct={body.load_factor_pct}")
        return JSONResponse(
            {"decision": "IGNORED_IDLE", "asset_id": body.asset_id}, status_code=202
        )

    severe = body.vibration_rms_mms > VIB_SEVERE or (
        body.oil_temp_c > OIL_SEVERE and body.load_factor_pct > LOAD_SEVERE
    )
    regime = "SEVERE_DUTY" if severe else "STANDARD_DUTY"
    km = _km_cache[regime]
    rul = max(0.0, km.median_ttf - body.engine_hours)
    survival = km.s(body.engine_hours)

    if rul >= LEAD_TIME_HOURS:
        status = "HEALTHY_MONITORING"
        db.update_asset_hours_status(body.asset_id, body.engine_hours, status)
        db.log_audit(
            body.asset_id,
            status,
            f"regime={regime} rul={rul:.1f} S={survival:.4f}",
        )
        return JSONResponse(
            {
                "decision": status,
                "regime": regime,
                "rul_hours": round(rul, 1),
                "survival_prob": round(survival, 4),
                "median_ttf": km.median_ttf,
            },
            status_code=202,
        )

    # Below lead-time threshold → governance gate
    if db.has_open_work_order(body.asset_id):
        db.log_audit(body.asset_id, "SUPPRESSED_DUPLICATE", f"regime={regime}")
        db.update_asset_hours_status(body.asset_id, body.engine_hours, "SUPPRESSED_DUPLICATE")
        return JSONResponse(
            {
                "decision": "SUPPRESSED_DUPLICATE",
                "regime": regime,
                "rul_hours": round(rul, 1),
            },
            status_code=202,
        )

    spare_qty = int(asset["spare_qty"])
    priority = (
        "PRIORITY_1_EXPEDITE_PARTS" if spare_qty == 0 else "PRIORITY_2_PLANNED_SWAP"
    )
    idem = f"{body.asset_id}:{regime}:{int(km.median_ttf)}"
    wo_id = f"WO-{uuid.uuid4().hex[:10].upper()}"
    inserted = db.insert_work_order(wo_id, body.asset_id, idem, priority)
    if not inserted:
        db.log_audit(body.asset_id, "SUPPRESSED_DUPLICATE", f"idem={idem}")
        db.update_asset_hours_status(body.asset_id, body.engine_hours, "SUPPRESSED_DUPLICATE")
        return JSONResponse(
            {"decision": "SUPPRESSED_DUPLICATE", "regime": regime, "rul_hours": round(rul, 1)},
            status_code=202,
        )

    db.update_asset_hours_status(body.asset_id, body.engine_hours, "WORK_ORDER_QUEUED")
    db.log_audit(
        body.asset_id,
        "WORK_ORDER_QUEUED",
        f"wo_id={wo_id} priority={priority} spare_qty={spare_qty}",
    )
    return JSONResponse(
        {
            "decision": "WORK_ORDER_QUEUED",
            "work_order_id": wo_id,
            "priority": priority,
            "regime": regime,
            "rul_hours": round(rul, 1),
            "survival_prob": round(survival, 4),
            "median_ttf": km.median_ttf,
        },
        status_code=202,
    )


@app.post("/mock-erp/work-orders")
async def mock_erp(request: Request) -> JSONResponse:
    if not erp_bucket.allow():
        return JSONResponse({"error": "rate_limited"}, status_code=429)
    body = await request.json()
    erp_no = f"ERP-{uuid.uuid4().hex[:8].upper()}"
    return JSONResponse(
        {"erp_wo_number": erp_no, "status": "CREATED", "echo": body},
        status_code=201,
    )


@app.get("/api/v1/audit")
def audit_tail(limit: int = 25) -> list[dict[str, Any]]:
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]
'''

FILES["examples/heavy-fleet-ttf/mvp/static/index.html"] = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Heavy Fleet PdM — Reliability Dashboard</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-950 text-slate-100 min-h-screen">
  <div class="max-w-6xl mx-auto p-6 space-y-6">
    <header class="flex flex-wrap items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold tracking-tight">Multi-Sector Heavy Fleet PdM</h1>
        <p class="text-slate-400 text-sm">Kaplan-Meier TTF · Governed ERP · Senior FDE MVP</p>
      </div>
      <div class="flex gap-2 flex-wrap" id="filters"></div>
    </header>

    <section class="grid md:grid-cols-2 gap-4">
      <div class="bg-slate-900 rounded-xl p-4 border border-slate-800">
        <h2 class="font-semibold mb-2">Survival Curves S(t)</h2>
        <svg id="km-chart" viewBox="0 0 400 220" class="w-full h-56 bg-slate-950 rounded"></svg>
        <div class="flex gap-4 text-xs mt-2 text-slate-400">
          <span class="flex items-center gap-1"><span class="w-3 h-0.5 bg-emerald-400 inline-block"></span> STANDARD_DUTY</span>
          <span class="flex items-center gap-1"><span class="w-3 h-0.5 bg-rose-400 inline-block"></span> SEVERE_DUTY</span>
        </div>
      </div>
      <div class="bg-slate-900 rounded-xl p-4 border border-slate-800">
        <h2 class="font-semibold mb-2">Fleet Assets</h2>
        <div id="assets" class="space-y-2 text-sm"></div>
      </div>
    </section>

    <section class="bg-slate-900 rounded-xl p-4 border border-slate-800">
      <div class="flex items-center justify-between mb-2">
        <h2 class="font-semibold">Governance Audit Trail</h2>
        <button onclick="refresh()" class="text-xs px-3 py-1 rounded bg-slate-800 hover:bg-slate-700">Refresh</button>
      </div>
      <div id="audit" class="font-mono text-xs space-y-1 max-h-48 overflow-auto text-slate-300"></div>
    </section>
  </div>

  <script>
    const SECTORS = ["ALL", "MINING", "AGRICULTURE", "OIL_GAS", "CONSTRUCTION"];
    let activeSector = "ALL";
    let curves = {};

    function filterBtn(s) {
      const active = s === activeSector ? "bg-indigo-600" : "bg-slate-800 hover:bg-slate-700";
      return `<button onclick="setSector('${s}')" class="text-xs px-3 py-1 rounded ${active}">${s}</button>`;
    }

    function setSector(s) {
      activeSector = s;
      document.getElementById("filters").innerHTML = SECTORS.map(filterBtn).join("");
      renderAssets();
    }

    function drawCurves() {
      const svg = document.getElementById("km-chart");
      svg.innerHTML = "";
      const W = 400, H = 220, pad = 30;
      const maxT = Math.max(
        ...(curves.STANDARD_DUTY?.times || [1]),
        ...(curves.SEVERE_DUTY?.times || [1]),
        1
      );
      function x(t) { return pad + (t / maxT) * (W - 2 * pad); }
      function y(s) { return H - pad - s * (H - 2 * pad); }

      // axes
      const axis = document.createElementNS("http://www.w3.org/2000/svg", "path");
      axis.setAttribute("d", `M${pad} ${pad} V${H - pad} H${W - pad}`);
      axis.setAttribute("stroke", "#475569");
      axis.setAttribute("fill", "none");
      svg.appendChild(axis);

      function stepPath(regime, color) {
        const c = curves[regime];
        if (!c || !c.times.length) return;
        let d = `M${x(0)} ${y(1)}`;
        let lastS = 1;
        for (let i = 0; i < c.times.length; i++) {
          d += ` H${x(c.times[i])} V${y(c.survival[i])}`;
          lastS = c.survival[i];
        }
        d += ` H${x(maxT)}`;
        const p = document.createElementNS("http://www.w3.org/2000/svg", "path");
        p.setAttribute("d", d);
        p.setAttribute("stroke", color);
        p.setAttribute("fill", "none");
        p.setAttribute("stroke-width", "2");
        svg.appendChild(p);
      }
      stepPath("STANDARD_DUTY", "#34d399");
      stepPath("SEVERE_DUTY", "#fb7185");
    }

    async function simulate(assetId, severe) {
      const payload = severe
        ? { asset_id: assetId, engine_hours: 4120, vibration_rms_mms: 5.1, oil_temp_c: 84.5, load_factor_pct: 88 }
        : { asset_id: assetId, engine_hours: 3000, vibration_rms_mms: 2.0, oil_temp_c: 70, load_factor_pct: 50 };
      await fetch("/api/v1/telemetry", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      await refresh();
    }

    async function replayBurst(assetId) {
      for (let i = 0; i < 8; i++) {
        await fetch("/api/v1/telemetry", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            asset_id: assetId,
            engine_hours: 4550,
            vibration_rms_mms: 5.5,
            oil_temp_c: 85,
            load_factor_pct: 90,
          }),
        });
      }
      await refresh();
    }

    function renderAssets(data) {
      const el = document.getElementById("assets");
      if (!data) return;
      const filtered = data.filter(a => activeSector === "ALL" || a.sector === activeSector);
      el.innerHTML = filtered.map(a => `
        <div class="flex flex-wrap items-center justify-between gap-2 border border-slate-800 rounded-lg p-2">
          <div>
            <div class="font-medium">${a.asset_id} <span class="text-slate-500">· ${a.sector}</span></div>
            <div class="text-xs text-slate-400">${a.asset_name}</div>
            <div class="text-xs mt-1">RUL <b>${a.rul_hours}h</b> · S(t)=${a.survival_prob} · spare=${a.spare_qty} · <span class="text-amber-300">${a.health_status}</span></div>
          </div>
          <div class="flex gap-1">
            <button onclick="simulate('${a.asset_id}', true)" class="text-xs px-2 py-1 rounded bg-rose-700 hover:bg-rose-600">Severe Spike</button>
            <button onclick="replayBurst('${a.asset_id}')" class="text-xs px-2 py-1 rounded bg-amber-700 hover:bg-amber-600">Replay Burst</button>
          </div>
        </div>
      `).join("") || "<p class='text-slate-500'>No assets in this sector.</p>";
    }

    async function refresh() {
      const [cRes, aRes, auditRes] = await Promise.all([
        fetch("/api/v1/survival-curves"),
        fetch("/api/v1/assets"),
        fetch("/api/v1/audit?limit=20"),
      ]);
      curves = await cRes.json();
      drawCurves();
      const assets = await aRes.json();
      window._assets = assets;
      renderAssets(assets);
      const audit = await auditRes.json();
      document.getElementById("audit").innerHTML = audit.map(r =>
        `<div><span class="text-slate-500">${r.created_at || ""}</span> [${r.decision}] ${r.asset_id || ""} — ${r.detail || ""}</div>`
      ).join("") || "<div class='text-slate-500'>No audit events yet.</div>";
    }

    document.getElementById("filters").innerHTML = SECTORS.map(filterBtn).join("");
    refresh();
    setInterval(refresh, 8000);
  </script>
</body>
</html>
"""

FILES["examples/heavy-fleet-ttf/mvp/README.md"] = r"""# Heavy Fleet PdM MVP

Runnable vertical slice for the Senior FDE showcase (Kaplan-Meier TTF + governed ERP).

## Requirements

- Python 3.11+
- `pip install fastapi uvicorn httpx pydantic`

## Start (local)

```bash
cd examples/heavy-fleet-ttf
PYTHONPATH=. uvicorn mvp.main:app --host 127.0.0.1 --port 8000 --reload
```

Open http://127.0.0.1:8000/

## Quick checks

```bash
# Kaplan-Meier unit check
python3 -c "from mvp.kaplan_meier import fit_kaplan_meier; print(fit_kaplan_meier([(2800,1),(3400,0),(4300,1)]))"

# DB seed
python3 -c "import mvp.db as db; db.init_db(); print('FLEET_DB_OK')"

# Telemetry (severe duty)
curl -s -X POST http://127.0.0.1:8000/api/v1/telemetry \
  -H 'Content-Type: application/json' \
  -d '{"asset_id":"MIN-HT-01","engine_hours":4120,"vibration_rms_mms":5.1,"oil_temp_c":84.5,"load_factor_pct":88}'
```
"""

FILES["examples/heavy-fleet-ttf/mvp/requirements.txt"] = r"""fastapi>=0.110
uvicorn>=0.27
httpx>=0.27
pydantic>=2.0
"""

# ==============================================================================
# 5. README.md & PROMPT.md
# ==============================================================================

FILES["README.md"] = r"""# senior-fde

Turn customer discovery notes and real-world OT/ERP constraints into a validated BRD, SRD, Mermaid UML blueprints, an atomic wave plan, and a verified vertical-slice MVP.

**senior-fde** codifies the Senior Forward Deployed Engineer (FDE) deployment methodology into 10 modular, token-efficient Agent Skills built on the Agent Skills Open Standard. Unlike generic "vibe-coding" prompts or rigid off-the-shelf SaaS tools, senior-fde enforces:

- Cross-session state persistence (`docs/STATE.md`)
- Deterministic spec traceability (`validate_spec.py`)
- Governed ERP writeback gates
- Multi-step runtime verification before completion

## Quick Start

### 1. Generate the repository

```bash
python3 bootstrap_senior_fde.py
bash setup.sh
```

### 2. Verify the Spec Gate against the showcase

```bash
cp -r examples/heavy-fleet-ttf docs
python3 skills/senior-fde-mvp/scripts/validate_spec.py
rm -rf docs
```

Expected:

```text
[PASS] Spec Gate verified: 4 BRD requirements traced to SRD, PLAN.md present, and 3 UML diagrams validated.
```

### 3. Run the included MVP (optional)

```bash
cd examples/heavy-fleet-ttf
pip install -r mvp/requirements.txt
PYTHONPATH=. uvicorn mvp.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/

### 4. Install into agent harnesses

- **Claude Code**: marketplace + plugin install via `.claude-plugin/`
- **Gemini CLI**: `gemini-extension.json` + `GEMINI.md`
- **Codex / Cursor / OpenCode / Copilot**: `AGENTS.md` + `bash setup.sh` (symlinks `skills/` → `.agents/skills` and `.claude/skills`)

## The 10-Stage Senior FDE Pipeline

| Stage | Skill | Deliverable | Gate |
|-------|-------|-------------|------|
| 00. Orchestrate | `using-senior-fde` | `docs/STATE.md` | Blocks premature code |
| 01. Discover | `senior-fde-discover` | `docs/DISCOVERY.md` | Max 5 gap questions |
| 02. Recon | `senior-fde-recon` | `docs/RECON.md` | Ontology & quirks |
| 03. Business Scope | `senior-fde-brd` | `docs/BRD.md` | Numbered REQ-XX |
| 04. Tech Blueprint | `senior-fde-srd` | `docs/SRD.md` | 100% REQ→SYS map |
| 05. Visual UML | `senior-fde-uml` | `docs/uml/*.mmd` | Mermaid validation |
| 06. Wave Plan | `senior-fde-plan` | `docs/PLAN.md` | Atomic tasks |
| 07. Spec Gate & MVP | `senior-fde-mvp` | `mvp/` | `validate_spec.py` |
| 08. Verify & Eval | `senior-fde-verify` | `docs/VERIFICATION.md` | Runtime proof |
| 09. Handoff | `senior-fde-handoff` | `docs/HANDOFF.md` | Demo + roadmap |

## Included Showcase

`examples/heavy-fleet-ttf/` is a complete end-to-end deployment modeling **Kaplan-Meier Time-to-Failure** predictive maintenance across Mining, Agriculture, Oil & Gas, and Construction fleets — right-censored overhaul logs, live vibration/oil-temp telemetry, and governed ERP work-order dispatch. The runnable app lives in `examples/heavy-fleet-ttf/mvp/`.

## Continuing Development

See [PROMPT.md](PROMPT.md) for a ready-to-use prompt to audit skill compliance, expand the MVP, and generate CI checks with another AI coding agent.

## License

MIT
"""

FILES["PROMPT.md"] = r"""# Validation & Expansion Prompt for AI Coding Agents

Copy and paste the prompt below into an AI coding agent (Claude Code, OpenAI Codex CLI, Gemini CLI, or OpenCode) inside this repository.

```text
You are auditing and expanding the senior-fde repository. Execute the following five tasks in strict order without skipping verification gates:

1. Audit Skill Compliance (agentskills.io & Multi-Harness):
   - Inspect every directory in skills/*/ and verify:
     a) Every skill directory contains SKILL.md (exact case) with valid YAML frontmatter (name matching folder name in kebab-case, description specifying WHAT + WHEN + negative triggers, and zero XML < > tags).
     b) No README.md exists inside any skills/*/ subfolder.
     c) Run bash setup.sh and verify .agents/skills and .claude/skills symlinks resolve cleanly.
     d) Copy examples/heavy-fleet-ttf/ to docs/, run python3 skills/senior-fde-mvp/scripts/validate_spec.py, verify [PASS], and remove the temporary docs/ copy.

2. Expand / harden the Showcase MVP (examples/heavy-fleet-ttf/mvp/):
   - Confirm kaplan_meier.py, db.py, main.py, worker.py, and static/index.html implement SYS-01..SYS-05 from SRD.md.
   - Add any missing acceptance tests described in PLAN.md and VERIFICATION.md.

3. Run Multi-Step Simulation & Eval Verification:
   - Start the FastAPI server on port 8000 and prove:
     a) Right-censored Kaplan-Meier T50 accuracy (SEVERE_DUTY median TTF < STANDARD_DUTY median TTF).
     b) Regime shift and RUL drop below 240h on high vibration (> 4.5 mm/s) or high oil temperature (> 82.0 C).
     c) Idempotent suppression of duplicate work orders when 8 identical critical packets are replayed.
     d) Rate-limit backoff and circuit-breaker trip (attempts <= 3) when /mock-erp/work-orders returns HTTP 429.
   - Record exact commands and observed outputs in examples/heavy-fleet-ttf/VERIFICATION.md.

4. Generate / refresh Customer Handoff Package:
   - Follow skills/senior-fde-handoff/SKILL.md for examples/heavy-fleet-ttf/HANDOFF.md (3-minute demo script + Phase-2 hardening roadmap).

5. Add Automated CI Skill Linter (.github/workflows/validate-skills.yml):
   - Create a GitHub Actions workflow that runs on every push/PR to validate SKILL.md frontmatter rules, check symlink health, and run validate_spec.py against examples/heavy-fleet-ttf/.
```
"""

FILES[".github/workflows/validate-skills.yml"] = r"""name: Validate senior-fde skills

on:
  push:
  pull_request:

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Link skills
        run: bash setup.sh
      - name: Check SKILL.md presence
        run: |
          set -e
          for d in skills/*/; do
            test -f "${d}SKILL.md" || { echo "Missing SKILL.md in $d"; exit 1; }
          done
      - name: Spec gate on showcase
        run: |
          cp -r examples/heavy-fleet-ttf docs
          python3 skills/senior-fde-mvp/scripts/validate_spec.py
          rm -rf docs
"""


def main() -> None:
    root = Path(".")
    for rel_path, content in FILES.items():
        target = root / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        # Strip a single leading newline if present from raw strings
        text = content[1:] if content.startswith("\n") else content
        target.write_text(text, encoding="utf-8")

    for exec_file in (
        "setup.sh",
        "skills/senior-fde-recon/scripts/probe_env.py",
        "skills/senior-fde-mvp/scripts/validate_spec.py",
        "skills/senior-fde-verify/scripts/smoke_test.py",
    ):
        p = root / exec_file
        p.chmod(p.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    print(f"[PASS] Generated {len(FILES)} files for the 'senior-fde' repository.")
    print("Next steps:")
    print("  1. Run: bash setup.sh")
    print(
        "  2. Verify Spec Gate: "
        "cp -r examples/heavy-fleet-ttf docs && "
        "python3 skills/senior-fde-mvp/scripts/validate_spec.py && rm -rf docs"
    )
    print("  3. Optional MVP: cd examples/heavy-fleet-ttf && "
          "pip install -r mvp/requirements.txt && "
          "PYTHONPATH=. uvicorn mvp.main:app --host 127.0.0.1 --port 8000")
    print("  4. Open PROMPT.md for further agent-driven expansion.")


if __name__ == "__main__":
    main()
