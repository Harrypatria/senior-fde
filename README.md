<div align="center">
  <a href="https://github.com/Harrypatria/senior-fde">
    <img src="assets/banner_fde.jpeg" alt="Senior FDE. Forward Deployed Engineer Skills." width="1200" />
  </a>

[![CI](https://github.com/Harrypatria/senior-fde/actions/workflows/ci.yml/badge.svg)](https://github.com/Harrypatria/senior-fde/actions/workflows/ci.yml)
[![Skills](https://github.com/Harrypatria/senior-fde/actions/workflows/validate-skills.yml/badge.svg)](https://github.com/Harrypatria/senior-fde/actions/workflows/validate-skills.yml)
[![Publish](https://github.com/Harrypatria/senior-fde/actions/workflows/publish.yml/badge.svg)](https://github.com/Harrypatria/senior-fde/actions/workflows/publish.yml)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-Open%20Standard-8A2BE2?style=flat-square)](https://agentskills.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-10B981?style=flat-square)](LICENSE)
[![Harnesses](https://img.shields.io/badge/Harnesses-Claude%20·%20Codex%20·%20Gemini%20·%20Cursor%20·%20OpenCode%20·%20Copilot%20·%20Antigravity%20·%20Hermes%20·%20Kimi%20·%20Muse-0EA5E9?style=flat-square)](#install-into-any-agent-harness)
[![npm version](https://img.shields.io/npm/v/senior-fde?style=flat-square&logo=npm&logoColor=white&color=F59E0B&label=npm)](https://www.npmjs.com/package/senior-fde)
[![npm downloads](https://img.shields.io/npm/dm/senior-fde?style=flat-square&color=10B981&label=downloads)](https://www.npmjs.com/package/senior-fde)

<br/>

<img src="https://img.shields.io/badge/01%20Discover-18181B?style=flat-square" height="24"/> <img src="https://img.shields.io/badge/02%20Recon-27272A?style=flat-square" height="24"/> <img src="https://img.shields.io/badge/03%20BRD-3F3F46?style=flat-square" height="24"/> <img src="https://img.shields.io/badge/04%20SRD-52525B?style=flat-square" height="24"/> <img src="https://img.shields.io/badge/05%20UML-71717A?style=flat-square" height="24"/> <img src="https://img.shields.io/badge/06%20Plan-A1A1AA?style=flat-square" height="24"/> <img src="https://img.shields.io/badge/07%20MVP-D4D4D8?style=flat-square&labelColor=D4D4D8" height="24"/> <img src="https://img.shields.io/badge/08%20Verify-10B981?style=flat-square" height="24"/> <img src="https://img.shields.io/badge/09%20Handoff-059669?style=flat-square" height="24"/> <img src="https://img.shields.io/badge/✎%20Eval-8B5CF6?style=flat-square" height="24"/>

</div>

<br/>

> **Release — v1.2.3 (2026-12-25).** Sixth showcase: **Invoice ERP Posting** — governed capture pipeline for supplier invoices (28 rows incl. 3 exact replays) scored against six Outcome-Level Agreements, 7/7 PASS. SYS-01..07 engine with confidence tiering, arithmetic check (tolerance 0.05), PO match, review router (≥ $10k OR low-conf OR mismatch OR no-PO), idempotent ERP write keyed on `(supplier_id, invoice_number)`, single-row audit, and a scorecard reporter. FastAPI service + four-tab Streamlit viewer (`streamlit run mvp/app.py`) + headless `verify_pipeline.py` harness all share one engine module so every number matches. [Release notes](https://github.com/Harrypatria/senior-fde/releases/tag/v1.2.3) · `npx senior-fde@1.2.3 install`

> **Release — v1.2.1 (2026-12-23).** Customer Master Data Quality ships a single-page **Streamlit viewer** (`streamlit run mvp/app.py`) — four tabs (OLA scorecard, linkage decisions, change requests, data quality) driven by the same engine modules the FastAPI service calls, so every number matches the headless harness. Also: Skills + Publish workflow badges surfaced in the README, Streamlit API pinned to `1.68.0` to avoid a transitive-dep break. First tag-triggered OIDC publish (zero OTP). [Release notes](https://github.com/Harrypatria/senior-fde/releases/tag/v1.2.1) · `npx senior-fde@1.2.1 install`

<br/>

## Same question. Two agents. One spec gate between them.

<table>
  <tr>
    <th width="50%">Without senior-fde (Flat RAG)</th>
    <th width="50%">With senior-fde (GraphRAG)</th>
  </tr>
  <tr>
    <td><img src="assets/rag_without_fde.png" alt="Flat RAG answer on energy operations: three isolated rows, no relationships, no provenance" width="100%"></td>
    <td><img src="assets/graph_rag_with_fde.png" alt="GraphRAG answer on the same query: anchors, multi-hop neighbours, relation-tagged edges, graph view with provenance" width="100%"></td>
  </tr>
  <tr>
    <td>TF-IDF over row descriptions. Returns the three rows that lexically match. No entity model, no edge traversal, no provenance. The user cannot tell <em>why</em> any row was returned or how the matches relate to one another.</td>
    <td>The same question, one spec gate later. Anchor nodes resolved by TF-IDF, then a 2-hop ego-graph pulls every supplier chain, process, and system that depends on them. The answer card ships with <code>nodes_used</code> and <code>edges_used</code> as data, so the Integrated Planning lead can audit the path.</td>
  </tr>
</table>

Live code in [`examples/energy-ops-graphrag/`](examples/energy-ops-graphrag/). Runtime evidence in [`VERIFICATION.md`](examples/energy-ops-graphrag/VERIFICATION.md).

<p align="center">
  <img src="assets/pipeline_fde.jpeg" alt="Senior FDE spec-to-MVP pipeline schematic" width="1200">
</p>

<br/>

## Why this exists

Your AI coding agent can write code. It cannot write a traceable specification, enforce an ERP contract, or prove a right-censored model is correct before it ships. `senior-fde` closes that gap with one invariant: **no file inside `mvp/` exists until the specification passes a deterministic gate**.

<details>
<summary><strong>Bare agent vs <code>senior-fde</code> — side by side</strong></summary>

<br/>

| | Bare agent (what you have today) | With `senior-fde` |
| :-- | :-- | :-- |
| **First artifact written** | ~300 lines of `main.py` | `docs/DISCOVERY.md` (≤5 gap questions) |
| **Requirements traceability** | None | Every `REQ-XX` in BRD maps to a `SYS-XX` in SRD; checked by script |
| **Math for censored data** | Invented or dropped | Kaplan-Meier with right-censoring, verifiable against seed data |
| **ERP write-back** | Hand-coded, no governance | Token-bucket rate limit, idempotency keys, circuit breaker, audit log |
| **"Done" signal** | "The code compiles" | `VERIFICATION.md` written from real HTTP responses on a live server |
| **Second agent picks up work** | Starts over, loses context | Reads `docs/STATE.md`, resumes at the exact phase |
| **Typical path to a production-plausible MVP** | 2 to 5 days, then field failures | Half a day per phase, verified before handoff |
| **Blast radius of a bad prompt** | Silent drift until a customer notices | Spec gate exits non-zero; agent refuses to proceed |

</details>

<details>
<summary><strong>What it does — five enforced invariants</strong></summary>

<br/>

`senior-fde` codifies the Senior Forward Deployed Engineer deployment methodology into 11 modular, token-efficient Agent Skills built on the [Agent Skills Open Standard](https://agentskills.io/). It replaces ad-hoc prompting with five enforced invariants:

| Invariant | Mechanism |
| :-- | :-- |
| Cross-session state persistence | `docs/STATE.md` survives context resets; a fresh agent resumes at the exact phase the previous one exited. |
| Deterministic spec traceability | `validate_spec.py` refuses to scaffold `mvp/` until every `REQ-XX` in BRD traces to a `SYS-XX` in SRD and UML diagrams validate. |
| Governed ERP writeback | Token-bucket rate limits, idempotency keys, and a circuit breaker ship with the showcase, not as an afterthought. |
| Runtime verification before completion | `run_simulation.py` drives the live app over HTTP and writes `VERIFICATION.md` from real responses. |
| Skill-trigger regression tests | `senior-fde-eval` proves each skill still fires on target prompts and stays silent on unrelated coding asks. |

</details>

## Install

```bash
npx senior-fde
```

Drops the 11 skills plus harness context files into the current folder and mirrors them into `.claude/skills` and `.agents/skills` so every supported harness sees them.

<details>
<summary><strong>More install flags</strong></summary>

```bash
npx senior-fde install --target ./my-project   # pick a target folder
npx senior-fde --help                          # list flags
npx github:Harrypatria/senior-fde              # install straight from main
```

Harness context files dropped: `AGENTS.md`, `GEMINI.md`, `.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`, `gemini-extension.json`, `.antigravity-plugin/`, `.hermes-plugin/`, `.kimi-plugin/`, `.muse-plugin/`.

</details>

<details>
<summary><strong>Install into a specific harness (10 supported)</strong></summary>

<br/>

```bash
git clone https://github.com/Harrypatria/senior-fde.git
cd senior-fde
bash setup.sh
```

`setup.sh` links `skills/` into both `.agents/skills` (Codex, Cursor, OpenCode, Copilot convention) and `.claude/skills` (Claude Code convention), falling back to a copy on filesystems that disallow symlinks.

| Harness | One-liner | Context file |
| :-- | :-- | :-- |
| **Claude Code** | Install from `.claude-plugin/marketplace.json`, or copy `.claude-plugin/plugin.json` into your plugin dir. | `.claude-plugin/plugin.json` |
| **Codex CLI** | `bash setup.sh` (picks up `AGENTS.md` and `.codex-plugin/`) | `AGENTS.md` |
| **Gemini CLI** | `bash setup.sh`. `gemini-extension.json` points the CLI at `GEMINI.md` and `skills/`. | `GEMINI.md` |
| **OpenCode** | `bash setup.sh` (uses `AGENTS.md` and `.agents/skills`) | `AGENTS.md` |
| **Cursor** | `bash setup.sh`, then enable `.cursor-plugin/plugin.json` in Cursor Settings → MCP/Plugins. | `AGENTS.md` |
| **GitHub Copilot (Workspaces)** | `bash setup.sh`. Copilot consumes `AGENTS.md`. | `AGENTS.md` |
| **Antigravity** | `bash setup.sh`, then register `.antigravity-plugin/plugin.json`. See [`.antigravity-plugin/INSTALL.md`](.antigravity-plugin/INSTALL.md). | `AGENTS.md` |
| **Hermes** | `bash setup.sh`, then register `.hermes-plugin/plugin.json`. See [`.hermes-plugin/INSTALL.md`](.hermes-plugin/INSTALL.md). | `AGENTS.md` |
| **Kimi** | `bash setup.sh`, then register `.kimi-plugin/plugin.json`. See [`.kimi-plugin/INSTALL.md`](.kimi-plugin/INSTALL.md). | `AGENTS.md` |
| **Muse** | `bash setup.sh`, then register `.muse-plugin/plugin.json`. See [`.muse-plugin/INSTALL.md`](.muse-plugin/INSTALL.md). | `AGENTS.md` |

</details>

<details>
<summary><strong>Try it in VS Code or GitHub Codespaces (no local install)</strong></summary>

<br/>

Everything needed for the live demo is defined in `.devcontainer/devcontainer.json`.

- **Codespaces (one click):** `Code ▸ Codespaces ▸ Create codespace on main`. The devcontainer bootstraps Node 20 + Python 3.11, runs `bash setup.sh`, and preinstalls `examples/heavy-fleet-ttf/mvp/requirements.txt`.
- **VS Code locally:** install the *Dev Containers* extension and run `Dev Containers: Reopen in Container`.

Inside the container:

```bash
cd examples/heavy-fleet-ttf
PYTHONPATH=. uvicorn mvp.main:app --host 127.0.0.1 --port 8000 &
python3 mvp/run_simulation.py       # drives the live server, writes VERIFICATION.md
```

Port 8000 is auto-forwarded; open the dashboard from the Codespaces *Ports* tab.

</details>

## Showcases

Five end-to-end case studies ship with the repo. Each passes the same spec gate before any code is written.

| Showcase | Domain | Core method | Folder |
| :-- | :-- | :-- | :-- |
| **CRM Thread Triage** | Sales and customer-success email threads across 25 synthetic B2B accounts | Keyword-based intent extraction with exact-replay dedup and a $50k+ approval gate, writing to a simulated CRM | [`examples/crm-thread-triage/`](examples/crm-thread-triage/) |
| **Customer Master Data Quality** | Four-source B2B customer master (CRM, billing, support, CS spreadsheet) with 258 records and 160 labeled pairs | Deterministic trigram-Jaccard linkage with hard/soft veto gate, evidence-driven change control, sensitive-field approval queue. Streamlit viewer: `streamlit run mvp/app.py` | [`examples/customer-master-data-quality/`](examples/customer-master-data-quality/) |
| **Heavy Fleet TTF** | Predictive maintenance for mining, agriculture, oil and gas, construction | Kaplan-Meier on right-censored rebuild logs | [`examples/heavy-fleet-ttf/`](examples/heavy-fleet-ttf/) |
| **Retail Supply Risk** | Multi-node grocery / general-merchandise allocation with promotions | Kaplan-Meier on cancelled or partial PO lead times | [`examples/retail-supply-risk/`](examples/retail-supply-risk/) |
| **Energy Ops GraphRAG** | Retrieval over 50 entities and 66 edges of downstream energy operations | Flat TF-IDF baseline vs graph-augmented multi-hop retrieval | [`examples/energy-ops-graphrag/`](examples/energy-ops-graphrag/) |
| **Invoice ERP Posting** | 28 supplier invoices (incl. 3 exact replays) with varying layouts, PO references and arithmetic | Governed capture: SYS-01..SYS-06 confidence + arithmetic + PO match + idempotent ERP write, six-OLA scorecard. Streamlit viewer: `streamlit run mvp/app.py` | [`examples/invoice-erp-posting/`](examples/invoice-erp-posting/) |

<details>
<summary><strong>Quick start — verify the gate and run an MVP</strong></summary>

<br/>

### 1. Verify the spec gate against a showcase

```bash
cp -r examples/heavy-fleet-ttf docs
python3 skills/senior-fde-mvp/scripts/validate_spec.py
rm -rf docs
```

Expected:

```text
[PASS] Spec Gate verified: 4 BRD requirements traced to SRD, PLAN.md present, and 3 UML diagrams validated.
```

### 2. Run the included MVP

```bash
cd examples/heavy-fleet-ttf
pip install -r mvp/requirements.txt
PYTHONPATH=. uvicorn mvp.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/` and (with the server running) write real runtime evidence:

```bash
python3 mvp/simulate_eval.py --write-report ../VERIFICATION.md
```

</details>

## How it works

<details>
<summary><strong>The 10 pipeline stages + 1 skill-quality gate</strong></summary>

<br/>

| Stage | Skill | Deliverable | Gate |
| :-- | :-- | :-- | :-- |
| 00. Orchestrate | `using-senior-fde` | `docs/STATE.md` | Blocks premature code |
| 01. Discover | `senior-fde-discover` | `docs/DISCOVERY.md` | Max 5 gap questions |
| 02. Recon | `senior-fde-recon` | `docs/RECON.md` | Ontology and quirks |
| 03. Business Scope | `senior-fde-brd` | `docs/BRD.md` | Numbered REQ-XX |
| 04. Tech Blueprint | `senior-fde-srd` | `docs/SRD.md` | 100% REQ to SYS map |
| 05. Visual UML | `senior-fde-uml` | `docs/uml/*.mmd` | Mermaid validation |
| 06. Wave Plan | `senior-fde-plan` | `docs/PLAN.md` | Atomic tasks |
| 07. Spec Gate and MVP | `senior-fde-mvp` | `mvp/` | `validate_spec.py` |
| 08. Verify and Eval | `senior-fde-verify` | `docs/VERIFICATION.md` | Runtime proof |
| 09. Handoff | `senior-fde-handoff` | `docs/HANDOFF.md` | Demo and roadmap |
| ✎. Skill Eval (cross-cutting) | `senior-fde-eval` | `skills/senior-fde-eval/scripts/eval_triggers.py` | Positive/negative trigger tests |

</details>

<details>
<summary><strong>Architecture diagram</strong></summary>

<br/>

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
  K -. guards .-> D
  K -. guards .-> G
  K -. guards .-> H
  K -. guards .-> J
```

</details>

<details>
<summary><strong>Same brief, in code — before/after walkthrough</strong></summary>

<br/>

**Before** (bare agent)

> _"Build me a predictive maintenance dashboard for our heavy fleet; we track overhaul logs and some telemetry."_

```text
agent:  "Got it! Let me create a FastAPI app with a dashboard."
        writes ~300 lines of code
        invents thresholds, skips right-censoring
        no requirement IDs, no ERP governance, no verification
```

**After** (`senior-fde` installed)

```text
agent:  using-senior-fde        → docs/STATE.md, phase 01-DISCOVERY
        senior-fde-discover     → DISCOVERY.md, ≤5 gap questions
        senior-fde-recon        → RECON.md (ontology, API quirks, censoring)
        senior-fde-brd          → BRD.md (REQ-01..REQ-04)
        senior-fde-srd          → SRD.md (SYS-01..SYS-04, 100% REQ→SYS)
        senior-fde-uml          → uml/{use-case, data-model, activity-flow}.mmd
        senior-fde-plan         → PLAN.md (3 waves, atomic tasks)
        validate_spec.py        → BLOCKS if spec is incomplete
        senior-fde-mvp          → mvp/ scaffold (Kaplan-Meier + governed ERP)
        senior-fde-verify       → run_simulation.py, writes VERIFICATION.md
        senior-fde-handoff      → HANDOFF.md (3-min demo + hardening checklist)
```

Every artifact above is a real file in [`examples/heavy-fleet-ttf/`](examples/heavy-fleet-ttf/). The spec gate blocks code generation until the chain is complete.

</details>

## Tutorial

Full walkthrough for a live cohort (up to ~100 participants) from Discovery to MVP using any showcase.

<details>
<summary><strong>Pick a language</strong></summary>

<br/>

| Language | File |
| :-- | :-- |
| 🇬🇧 English | [`tutorial.en.md`](tutorial.en.md) |
| 🇮🇩 Bahasa Indonesia | [`tutorial.id.md`](tutorial.id.md) |
| 🗂️ Bilingual index (pipeline diagram and track comparison) | [`tutorial.md`](tutorial.md) |

Each milestone (M0 to M9) is one chat prompt plus one shell check. The tutorial parameterises `examples/heavy-fleet-ttf/`, `examples/retail-supply-risk/`, and `examples/energy-ops-graphrag/`, so the same instructions work whether you take the industrial, the retail, or the retrieval track.

</details>

<details>
<summary><strong>Research — FDE evidence map (49 sources)</strong></summary>

<br/>

49 published sources on the Forward Deployed Engineer role, coded on six dimensions (checked 21 December 2026). Scores are single-coder, provisional judgments from titles and summaries. [Method and full source list](research/SOURCES.md).

### Timeline

<img src="research/timeline.svg" alt="Sources by publication month and type, June 2025 to November 2026" width="100%">

36 of 49 sources have a confirmed month. The curve reflects how this list was gathered, not total publication volume.

### Actionability and independence

<p align="center"><img src="research/matrix.svg" alt="2x2 matrix of sources by practical actionability and evidence independence" width="640"></p>

1 of 49 sources scores high on both axes. 23 score low or middling on both (market signal).

### Article by dimension

<img src="research/heatmap.svg" alt="Heatmap of each source scored 0 to 2 on six dimensions" width="100%">

### Mean score by period

<img src="research/longitudinal.svg" alt="Mean dimension score for 2025, January to June 2026 and July to November 2026" width="100%">

Group sizes are uneven, so read this as description, not as a trend.

</details>

<details>
<summary><strong>Continuing development · Contributing · Security</strong></summary>

<br/>

**Continuing development.** See [`PROMPT.md`](PROMPT.md) for a ready-to-use prompt that audits skill compliance, expands the MVP, and generates CI checks with another AI coding agent.

**Contributing.** See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the five PR shapes (new `SKILL.md`, script change, showcase change, CLI/installer, docs), the required local checks (`scripts/test_repo.py` and `eval_triggers.py`), and the PR checklist. Participation is governed by the [Code of Conduct](CODE_OF_CONDUCT.md).

**Security.** Found something that looks like a vulnerability in a skill, the installer, or the showcase? Follow [`SECURITY.md`](SECURITY.md): email `hpatria85@gmail.com`, don't open a public issue. Acknowledgement within 72 hours, fix merged within 30 days.

</details>

## Author · License

**Harry Patria** · [github.com/Harrypatria](https://github.com/Harrypatria) · [patriaco.co.uk](https://www.patriaco.co.uk) · [convergeni.com](https://convergeni.com/)

Released under the [MIT License](LICENSE). Use, modify, and redistribute freely, including in commercial deployments, provided the copyright notice is kept.
