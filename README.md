# senior-fde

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

Live eval (with server running):

```bash
python3 mvp/simulate_eval.py --write-report ../VERIFICATION.md
```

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

## Included Showcases

### 1. `examples/heavy-fleet-ttf/` — Industrial PdM (Kaplan-Meier)
Cross-sector heavy equipment TTF with right-censored overhaul logs. Seed data in `data/*.csv` (assets, component history, telemetry samples).

### 2. `examples/retail-supply-risk/` — Retail Supply Risk
Multi-node grocery/GM allocation with censored supplier lead times, promotion DOS risk, and EDI-deduped transfer orders. Seed data in `data/*.csv` (nodes, lead_time_history).

## Included Showcase (detail)

`examples/heavy-fleet-ttf/` is a complete end-to-end deployment modeling **Kaplan-Meier Time-to-Failure** predictive maintenance across Mining, Agriculture, Oil & Gas, and Construction fleets — right-censored overhaul logs, live vibration/oil-temp telemetry, and governed ERP work-order dispatch. The runnable app lives in `examples/heavy-fleet-ttf/mvp/`.

## Continuing Development

See [PROMPT.md](PROMPT.md) for a ready-to-use prompt to audit skill compliance, expand the MVP, and generate CI checks with another AI coding agent.

## Author

**Harry Patria** — [patriaco.co.uk](https://www.patriaco.co.uk)

## License

MIT
