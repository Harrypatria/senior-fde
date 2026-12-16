<div align="center">

# senior-fde

**Forward Deployed Engineering Skills.**
Turn customer discovery notes and real-world OT/ERP constraints into a validated BRD, SRD, Mermaid UML blueprints, an atomic wave plan, and a verified vertical-slice MVP — without the agent ever writing code ahead of spec.

[![CI](https://github.com/Harrypatria/senior-fde/actions/workflows/ci.yml/badge.svg)](https://github.com/Harrypatria/senior-fde/actions/workflows/ci.yml)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-Open%20Standard-8A2BE2?style=flat-square)](https://agentskills.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-10B981?style=flat-square)](#license)
[![Harnesses](https://img.shields.io/badge/Harnesses-Claude%20·%20Codex%20·%20Gemini%20·%20Cursor%20·%20OpenCode%20·%20Copilot-0EA5E9?style=flat-square)](#install-into-any-agent-harness)
[![npm version](https://img.shields.io/npm/v/senior-fde?style=flat-square&logo=npm&logoColor=white&color=F59E0B&label=npm)](https://www.npmjs.com/package/senior-fde)
[![npm downloads](https://img.shields.io/npm/dm/senior-fde?style=flat-square&color=10B981&label=downloads)](https://www.npmjs.com/package/senior-fde)

<br/>

<img src="https://img.shields.io/badge/01%20Discover-18181B?style=flat-square" height="24"/> <img src="https://img.shields.io/badge/02%20Recon-27272A?style=flat-square" height="24"/> <img src="https://img.shields.io/badge/03%20BRD-3F3F46?style=flat-square" height="24"/> <img src="https://img.shields.io/badge/04%20SRD-52525B?style=flat-square" height="24"/> <img src="https://img.shields.io/badge/05%20UML-71717A?style=flat-square" height="24"/> <img src="https://img.shields.io/badge/06%20Plan-A1A1AA?style=flat-square" height="24"/> <img src="https://img.shields.io/badge/07%20MVP-D4D4D8?style=flat-square&labelColor=D4D4D8" height="24"/> <img src="https://img.shields.io/badge/08%20Verify-10B981?style=flat-square" height="24"/> <img src="https://img.shields.io/badge/09%20Handoff-059669?style=flat-square" height="24"/> <img src="https://img.shields.io/badge/✎%20Eval-8B5CF6?style=flat-square" height="24"/>

</div>

<br/>

**senior-fde** codifies the Senior Forward Deployed Engineer (FDE) deployment methodology into 11 modular, token-efficient Agent Skills built on the [Agent Skills Open Standard](https://agentskills.io/). Unlike generic "vibe-coding" prompts or rigid off-the-shelf SaaS tools, senior-fde enforces:

- **Cross-session state persistence** — `docs/STATE.md` survives context resets, so a fresh agent picks up at the exact phase the previous one exited.
- **Deterministic spec traceability** — `validate_spec.py` refuses to let the agent scaffold `mvp/` until every `REQ-XX` in BRD traces to a `SYS-XX` in SRD and UML diagrams validate.
- **Governed ERP writeback** — token-bucket rate limits, idempotency keys, and a circuit breaker are built into the showcase, not bolted on.
- **Runtime verification before completion** — `run_simulation.py` drives the live app from HTTP and writes `VERIFICATION.md` from real responses.
- **Skill-trigger regression tests** — `senior-fde-eval` proves each skill still fires on target prompts and stays silent on unrelated coding asks.

## Install

One command, any project directory:

```bash
npx senior-fde
```

That drops the 11 skills + harness context files (`AGENTS.md`, `GEMINI.md`, `.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`, `gemini-extension.json`) into your current folder and mirrors them into `.claude/skills` + `.agents/skills` so every supported agent harness sees them.

```bash
# target a specific directory
npx senior-fde install --target ./my-project

# see flags
npx senior-fde --help
```

Prefer the git source (always matches `main`)?

```bash
npx github:Harrypatria/senior-fde
```

## Before / after

One brief, same agent, two runs — the only difference is whether `senior-fde` is installed.

**Before — bare agent, no skills**

> _"Build me a predictive maintenance dashboard for our heavy fleet; we track overhaul logs and some telemetry."_

```text
agent:  "Got it! Let me create a FastAPI app with a dashboard."
        <writes 300 lines of code>
        <invents random thresholds>
        <no requirements traceability>
        <no mathematical model for right-censored data>
        <no ERP governance, no rate limits, no idempotency>
        <no verification step before declaring done>
```

**After — same brief, same agent, `senior-fde` installed**

> _"Build me a predictive maintenance dashboard for our heavy fleet; we track overhaul logs and some telemetry."_

```text
agent:  invokes using-senior-fde  → sets docs/STATE.md, phase 01-DISCOVERY
        invokes senior-fde-discover → writes DISCOVERY.md, asks ≤5 gap questions
        invokes senior-fde-recon    → RECON.md (ontology, API quirks, censoring rules)
        invokes senior-fde-brd      → BRD.md (REQ-01..REQ-04, numbered)
        invokes senior-fde-srd      → SRD.md (SYS-01..SYS-04, 100% REQ→SYS map)
        invokes senior-fde-uml      → uml/use-case.mmd, data-model.mmd, activity-flow.mmd
        invokes senior-fde-plan     → PLAN.md (3 waves, atomic tasks)
        runs validate_spec.py --target-phase 07-MVP   # BLOCKS if PLAN is missing
        invokes senior-fde-mvp      → mvp/ scaffold (Kaplan-Meier + governed ERP + dashboard)
        invokes senior-fde-verify   → run_simulation.py drives live uvicorn, writes VERIFICATION.md
        invokes senior-fde-handoff  → HANDOFF.md (3-min demo + hardening checklist)
```

Every artifact above is a real file in [`examples/heavy-fleet-ttf/`](examples/heavy-fleet-ttf/). The spec gate blocks code generation until the chain is complete; `senior-fde-eval` blocks skill releases that would misroute.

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

Live eval (with server running):

```bash
python3 mvp/simulate_eval.py --write-report ../VERIFICATION.md
```

### 4. Install into any agent harness

```bash
git clone https://github.com/Harrypatria/senior-fde.git
cd senior-fde
bash setup.sh
```

`setup.sh` links `skills/` into both `.agents/skills` (Codex/Cursor/OpenCode/Copilot convention) and `.claude/skills` (Claude Code convention), falling back to a copy on filesystems that disallow symlinks.

| Harness | One-liner | Context file |
|---------|-----------|--------------|
| **Claude Code** | Install from `.claude-plugin/marketplace.json` (local marketplace) or copy `.claude-plugin/plugin.json` into your plugin dir. | `.claude-plugin/plugin.json` |
| **Codex CLI** | `bash setup.sh` (picks up `AGENTS.md` + `.codex-plugin/`) | `AGENTS.md` |
| **Gemini CLI** | `bash setup.sh` — `gemini-extension.json` points the CLI at `GEMINI.md` and `skills/`. | `GEMINI.md` |
| **OpenCode** | `bash setup.sh` (uses `AGENTS.md` + `.agents/skills`) | `AGENTS.md` |
| **Cursor** | `bash setup.sh` + enable `.cursor-plugin/plugin.json` in Cursor Settings → MCP/Plugins. | `AGENTS.md` |
| **GitHub Copilot (Workspaces)** | `bash setup.sh`; Copilot consumes `AGENTS.md`. | `AGENTS.md` |

### 5. Try it in VS Code or GitHub Codespaces (zero local install)

Everything needed for the live demo is in `.devcontainer/devcontainer.json`.

- **Codespaces (one click):** `Code ▸ Codespaces ▸ Create codespace on main`. The devcontainer bootstraps Node 20 + Python 3.11, runs `bash setup.sh`, and pre-installs `examples/heavy-fleet-ttf/mvp/requirements.txt`.
- **VS Code locally:** install the *Dev Containers* extension and run `Dev Containers: Reopen in Container`.

Then inside the container:

```bash
cd examples/heavy-fleet-ttf
PYTHONPATH=. uvicorn mvp.main:app --host 127.0.0.1 --port 8000 &
python3 mvp/run_simulation.py       # drives the live server, writes VERIFICATION.md
```

Port 8000 is auto-forwarded; open the dashboard from the Codespaces *Ports* tab.

## Architecture — the 11-skill pipeline

```mermaid
flowchart LR
  subgraph Spec["Spec phases (no code written)"]
    A[using-senior-fde<br/>docs/STATE.md] --> B[senior-fde-discover<br/>DISCOVERY.md]
    B --> C[senior-fde-recon<br/>RECON.md]
    C --> D[senior-fde-brd<br/>BRD.md · REQ-XX]
    D --> E[senior-fde-srd<br/>SRD.md · SYS-XX]
    E --> F[senior-fde-uml<br/>uml/*.mmd]
    F --> G[senior-fde-plan<br/>PLAN.md]
  end
  G -->|validate_spec.py| H[senior-fde-mvp<br/>mvp/ scaffold]
  H --> I[senior-fde-verify<br/>VERIFICATION.md]
  I --> J[senior-fde-handoff<br/>HANDOFF.md]
  K[[senior-fde-eval<br/>eval_triggers.py]] -. guards .-> A
  K -. guards .-> B
  K -. guards .-> C
  K -. guards .-> D
  K -. guards .-> E
  K -. guards .-> F
  K -. guards .-> G
  K -. guards .-> H
  K -. guards .-> I
  K -. guards .-> J
```

## The Senior FDE Pipeline (10 pipeline stages + 1 skill-quality gate)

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
| ✎. Skill Eval (cross-cutting) | `senior-fde-eval` | `skills/senior-fde-eval/scripts/eval_triggers.py` | Positive/negative trigger tests |

## Included Showcases

### 1. `examples/heavy-fleet-ttf/` — Industrial PdM (Kaplan-Meier)
Cross-sector heavy equipment TTF with right-censored overhaul logs. Seed data in `data/*.csv` (assets, component history, telemetry samples).

### 2. `examples/retail-supply-risk/` — Retail Supply Risk
Multi-node grocery/GM allocation with censored supplier lead times, promotion DOS risk, and EDI-deduped transfer orders. Seed data in `data/*.csv` (nodes, lead_time_history).

## Included Showcase (detail)

`examples/heavy-fleet-ttf/` is a complete end-to-end deployment modeling **Kaplan-Meier Time-to-Failure** predictive maintenance across Mining, Agriculture, Oil & Gas, and Construction fleets — right-censored overhaul logs, live vibration/oil-temp telemetry, and governed ERP work-order dispatch. The runnable app lives in `examples/heavy-fleet-ttf/mvp/`.

## Tutorial

Full walkthrough for a live cohort (up to ~100 participants) from **Discovery → MVP** using either showcase:

- 🇬🇧 **English** — [`tutorial.en.md`](tutorial.en.md)
- 🇮🇩 **Bahasa Indonesia** — [`tutorial.id.md`](tutorial.id.md)
- 🗂️ **Bilingual index with the pipeline diagram and track comparison** — [`tutorial.md`](tutorial.md)

Each milestone (M0 → M9) is one chat prompt plus one shell check. The tutorial parameterises both `examples/heavy-fleet-ttf/` and `examples/retail-supply-risk/`, so the same instructions work for the industrial or the retail track.

## Continuing Development

See [PROMPT.md](PROMPT.md) for a ready-to-use prompt to audit skill compliance, expand the MVP, and generate CI checks with another AI coding agent.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the five PR shapes (new `SKILL.md`, script change, showcase change, CLI/installer, docs), the required local checks (`scripts/test_repo.py` + `eval_triggers.py`), and the PR checklist. Participation is governed by the [Code of Conduct](CODE_OF_CONDUCT.md).

## Security

Found something that looks like a vulnerability in a skill, the installer, or the showcase? Follow [SECURITY.md](SECURITY.md) — email `hpatria85@gmail.com`, don't open a public issue. Acknowledgement within 72 hours, fix merged within 30 days.

## Author

**Harry Patria** — [github.com/Harrypatria](https://github.com/Harrypatria) · [patriaco.co.uk](https://www.patriaco.co.uk) · [convergeni.com](https://convergeni.com/)

## License

Released under the [MIT License](LICENSE). You may use, modify, and redistribute the skills, installer, and showcases freely — including in commercial deployments — provided the copyright notice is kept.
