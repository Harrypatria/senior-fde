# Tutorial — Senior FDE from Discovery to MVP (English)

> 🌏 Bahasa Indonesia: [`tutorial.id.md`](tutorial.id.md) · Index: [`tutorial.md`](tutorial.md)

This is the English companion to [`tutorial.id.md`](tutorial.id.md). It is written for a live cohort of up to 100 participants working in a browser-based cloud IDE (GitHub Codespaces or a hosted VS Code). No local Python, Git, or editor install is required.

The role being practiced is **Forward Deployed Engineer (FDE)**: hear the customer problem, write traceable specifications, and only then build a vertical slice (MVP) that is proven to run.

---

## 1. Choose your showcase (do this first)

The repository ships three end-to-end case studies. Pick **one** at the start of the session. Every milestone below works for all three; only the customer notes and the `examples/<showcase>/` path differ.

| Track | Domain | Core method | Reference folder |
| --- | --- | --- | --- |
| **A. Heavy Fleet TTF** (default) | Predictive maintenance for mining, agriculture, oil & gas, construction | Kaplan-Meier on right-censored rebuild logs | [`examples/heavy-fleet-ttf/`](examples/heavy-fleet-ttf/) |
| **B. Retail Supply Risk** | Multi-node grocery / general-merchandise allocation with promotions | Kaplan-Meier on cancelled / partial PO lead times | [`examples/retail-supply-risk/`](examples/retail-supply-risk/) |
| **C. Energy Ops GraphRAG** | Retrieval over 50 entities and 66 edges of downstream energy operations | Flat TF-IDF baseline vs graph-augmented multi-hop retrieval | [`examples/energy-ops-graphrag/`](examples/energy-ops-graphrag/) |

Industrial cohort → Track A. Retail / supply-chain cohort → Track B. Retrieval / knowledge-graph cohort → Track C. All three pass the same `workshop_check.py`, `validate_spec.py`, and `smoke_test.py` gates; only the content of the phase documents changes.

**Why Track C is special.** The `energy-ops-graphrag` folder ships two apps side by side: a **`flat-rag/`** built without any senior-fde spec work, and a **`mvp/`** built through the full pipeline. The before/after is on the page:

| Without senior-fde (Flat RAG) | With senior-fde (GraphRAG) |
| :-- | :-- |
| ![Flat RAG answer, isolated rows](examples/energy-ops-graphrag/assets/rag_without_fde.png) | ![GraphRAG answer with provenance](examples/energy-ops-graphrag/assets/graph_rag_with_fde.png) |
| TF-IDF over row descriptions. Returns the three closest rows. No entity model, no edge traversal, no provenance. | Same question, 2-hop ego-graph from the anchors. Returns `nodes_used` and `edges_used` as data, not as a template. |

Full runtime evidence lives in [`examples/energy-ops-graphrag/VERIFICATION.md`](examples/energy-ops-graphrag/VERIFICATION.md).

---

## 2. The 11-skill pipeline at a glance

```mermaid
flowchart LR
  subgraph Spec["Spec phases — no application code is written yet"]
    direction LR
    M0[M0 · using-senior-fde<br/>docs/STATE.md]
    M1[M1 · discover<br/>DISCOVERY.md]
    M2[M2 · recon<br/>RECON.md]
    M3[M3 · brd<br/>BRD.md · REQ-XX]
    M4[M4 · srd<br/>SRD.md · SYS-XX]
    M5[M5 · uml<br/>uml/*.mmd]
    M6[M6 · plan<br/>PLAN.md]
    M0 --> M1 --> M2 --> M3 --> M4 --> M5 --> M6
  end
  M6 -->|validate_spec.py gate| M7[M7 · mvp<br/>mvp/ scaffold]
  M7 --> M8[M8 · verify<br/>VERIFICATION.md]
  M8 --> M9[M9 · handoff<br/>HANDOFF.md]
  Eval[[eval · senior-fde-eval<br/>eval_triggers.py]] -. guards every SKILL.md .-> Spec
```

**The invariant:** no file inside `mvp/` exists until `docs/PLAN.md` exists *and* `validate_spec.py --target-phase 07-MVP` exits `0`. This is the only thing the whole method really does: force the agent to write the specification before the code.

---

## 3. Why this is different from "vibe-coding"

The old flow (ad-hoc prompting):

```
User: "Build me a predictive maintenance app."
Agent: <generates 400 lines of Python, invents schema, hallucinates ERP endpoint>
User: <spends the next 3 days debugging an app that solves the wrong problem>
```

The senior-fde flow (every file is traceable):

```
User: "Build me a predictive maintenance app."
Agent: Invokes using-senior-fde → asks you to pick phase 01-DISCOVERY.
       Writes docs/DISCOVERY.md with ≤5 gap questions.
       Blocked by validate_spec.py until BRD → SRD → UML → PLAN all exist
       and every REQ-XX in BRD traces to a SYS-XX in SRD.
       Then — and only then — scaffolds mvp/, runs smoke tests, writes
       VERIFICATION.md from real HTTP responses.
```

Participants finish the session with a vertical-slice MVP **and** the documentation trail that would let a real team maintain it.

---

## 4. Prerequisites for the live session

- A GitHub account.
- GitHub Codespaces access (free tier is enough for 60 min; upgrade once per cohort if you exceed it).
- The participant forks `Harrypatria/senior-fde` **the day before** the session, then stops the Codespace. On session day they click **Restart** — this avoids 100 people building Codespaces at the same minute.
- An agent chat available inside the Codespace: GitHub Copilot Chat is the default; Gemini CLI or Claude Code also work via `bash setup.sh` which places skills under `.agents/skills` and `.claude/skills`.

---

## 5. Milestone / Phase map

Every participant runs `python3 scripts/workshop_check.py --expect M<N>` at the end of each milestone. The script exits `0` only when the right files exist and `docs/STATE.md` carries the right `Current Phase` line.

| Code | FDE phase | Required file(s) | `Current Phase` line in `docs/STATE.md` |
| --- | --- | --- | --- |
| M0 | Router | `docs/STATE.md` | `01-DISCOVERY` |
| M1 | Discover | `docs/DISCOVERY.md` | `02-RECON` |
| M2 | Recon | `docs/RECON.md` | `03-BRD` |
| M3 | BRD | `docs/BRD.md` (REQ-01 … REQ-N) | `04-SRD` |
| M4 | SRD | `docs/SRD.md` (SYS-01 … SYS-M, every REQ traced) | `05-UML` |
| M5 | UML | `docs/uml/use-case.mmd`, `data-model.mmd`, `activity-flow.mmd` | `06-PLAN` |
| M6 | Plan | `docs/PLAN.md` (atomic tasks, Wave 1/2/3) | `07-MVP` |
| M7 | MVP | `mvp/main.py`, `mvp/README.md`, etc. | `08-VERIFY` |
| M8 | Verify | `docs/VERIFICATION.md` | `09-HANDOFF` |
| M9 | Handoff | `docs/HANDOFF.md` | `COMPLETED` |

---

## 6. Customer meeting notes (used at M1)

All participants paste the same notes so every room's gate behaves the same. **Pick one** based on your chosen track.

### Track A — Heavy Fleet TTF

```text
The customer runs heavy equipment in four sectors: mining (haul truck MIN-HT-01),
agriculture (combine AGR-HV-02), oil & gas (wellhead pump OG-PMP-03), and
construction (excavator CON-EX-04). About 65% of service logs are right-censored
because the overhaul was scheduled, not failure-driven. Generic predictive-
maintenance SaaS discards those logs and creates duplicate ERP work orders when
the satellite gateway replays packets.

OT data: asset_id, sector, engine_hours, vibration_rms_mms, oil_temp_c, load_factor_pct.
ERP CMMS is rate-limited at ~15 req/min. Remote-site downtime costs
USD 18k–45k/day. Critical spare parts need 10 days (240 h) lead time.

MVP requested: compute Kaplan-Meier survival from censored logs, split
STANDARD_DUTY vs SEVERE_DUTY from vibration + oil temperature, and dispatch
idempotent rate-limited ERP work orders when remaining-useful-life < 240 h.
```

### Track B — Retail Supply Risk

```text
The customer is a multi-banner grocery / general-merchandise retailer with
regional DCs and 120+ stores. Generic inventory SaaS assumes continuous supplier
fill rates and discards lead times for cancelled or partially-received POs —
exactly the right-censored data that carries the most signal. When EDI replays
packets during carrier outages, duplicate transfer orders eat promotional margin.

Data: per-store POS velocity, DC on-hand, ASN ETA, supplier OTIF scores,
promotion calendar. The SAP-style ERP is rate-limited at ~20 req/min (target
worker ≤ 18 req/min). Stockouts on promoted SKUs cost £8k–£25k/day; expedited
carriers add 12–18% to logistics cost when alerts fire too late.

MVP requested: Kaplan-Meier lead-time risk from censored PO history, a live
risk API that blends on-hand + velocity + promotion uplift into projected
days-of-supply, and idempotent rate-limited ERP transfer orders when projected
DOS drops below the promotion-cover threshold.
```

### Track C — Energy Ops GraphRAG

```text
The customer is a downstream energy operator spanning 10 segments (refining,
natural gas, LPG, lubricants, retail fuel stations, petrochemical, aviation
fuels, marine fuels, trading, and cross-segment integrated planning) with
50 entities and 66 directed operational / contractual relationships
(SUPPLIES, PRODUCES, MONITORS, COORDINATES, ...).

The Integrated Planning lead ran a traditional RAG pilot over 300+ ops Word
docs. It returned the three closest rows and missed every multi-hop chain
that mattered: supplier → segment → process → product → system. Analysts
kept asking, "Why this row? What else does it connect to?" and the RAG had
no answer.

Dataset: data/nodes.csv (50 rows: id,label,type,segment,color,radius,description)
and data/links.csv (66 rows: source,target,relation). Hard constraints: fully
offline, no .env, no external LLM keys, no Ollama.

MVP requested: a two-mode retrieval service (Local = anchor + 2-hop ego;
Global = segment community rollup) that returns the answer alongside
nodes_used and edges_used as data. Interactive graph view using the exact
NCOL colors and NRAD node radii from the source node.js. The Flat RAG
baseline in flat-rag/ stays in the repo so the gap is visible on demo day.
```

---

## 7. The milestones (participant prompts)

Each milestone is **one prompt pasted into the agent chat**, then **one check command in the terminal**. Wait for the agent to finish writing files before running the check.

### M0 — FDE router

Paste into chat:

```text
Read skills/using-senior-fde/SKILL.md and AGENTS.md.
Do not write application code. Do not create the mvp/ folder.
Create docs/STATE.md with exactly these two key lines:
- **Current Phase**: 01-DISCOVERY
- **Last Completed Gate**: (none yet)
Then stop. List the files you just wrote.
```

Verify:

```bash
python3 scripts/workshop_check.py --expect M0
```

### M1 — Discovery

Paste the customer notes from §6 above (one track only), then:

```text
Run only the skill skills/senior-fde-discover/SKILL.md.
Also read skills/senior-fde-discover/references/discovery-rubric.md.
Using the customer notes above, write docs/DISCOVERY.md.
Update docs/STATE.md: Current Phase: 02-RECON.
Do not write any code. Stop when DISCOVERY.md is complete.
```

Verify:

```bash
python3 scripts/workshop_check.py --expect M1
```

### M2 — Recon

```bash
python3 skills/senior-fde-recon/scripts/probe_env.py | tee /tmp/probe.json
```

```text
Run only the skill skills/senior-fde-recon/SKILL.md.
Also read docs/DISCOVERY.md and the file /tmp/probe.json if present.
Write docs/RECON.md: source systems, data contracts, rate limits, known quirks.
Update docs/STATE.md: Current Phase: 03-BRD.
```

Verify: `python3 scripts/workshop_check.py --expect M2`

### M3 — BRD

```text
Run only the skill skills/senior-fde-brd/SKILL.md.
Also read skills/senior-fde-brd/references/brd-template.md, docs/DISCOVERY.md, and docs/RECON.md.
Write docs/BRD.md in executive language, under 500 words.
Each in-scope capability must be numbered REQ-01, REQ-02, …
Update docs/STATE.md: Current Phase: 04-SRD.
```

Verify: `python3 scripts/workshop_check.py --expect M3`. The script fails unless at least four unique `REQ-XX` IDs appear.

### M4 — SRD

```text
Run only the skill skills/senior-fde-srd/SKILL.md.
Also read skills/senior-fde-srd/references/srd-template.md, docs/BRD.md, and docs/RECON.md.
For every REQ-XX in BRD.md, write one or more SYS-XX rows in docs/SRD.md
including API path, request/response schema, and the invariant it preserves.
Update docs/STATE.md: Current Phase: 05-UML.
```

Verify: `python3 scripts/workshop_check.py --expect M4`. The script fails if any REQ lacks a SYS.

### M5 — UML

```text
Run only the skill skills/senior-fde-uml/SKILL.md.
Also read skills/senior-fde-uml/references/mermaid-patterns.md, docs/BRD.md, and docs/SRD.md.
Write three validated Mermaid diagrams under docs/uml/:
- use-case.mmd (actors + system boundary)
- data-model.mmd (entities + cardinalities)
- activity-flow.mmd (telemetry → decision → ERP)
Update docs/STATE.md: Current Phase: 06-PLAN.
```

Verify: `python3 scripts/workshop_check.py --expect M5`

### M6 — Plan

```text
Run only the skill skills/senior-fde-plan/SKILL.md.
Also read docs/BRD.md, docs/SRD.md, and docs/uml/.
Write docs/PLAN.md with three waves. Each task carries:
Task ID, SYS-XX link, target filename, and the CLI command that proves it works.
Update docs/STATE.md: Current Phase: 07-MVP.
```

Verify: `python3 scripts/workshop_check.py --expect M6`

### M7 — MVP (the spec gate fires)

```text
Run the skill skills/senior-fde-mvp/SKILL.md.
First: run python3 skills/senior-fde-mvp/scripts/validate_spec.py --target-phase 07-MVP.
If it exits non-zero, STOP and show the output. Do not scaffold mvp/ until it passes.
When it passes, build the files docs/PLAN.md lists for Wave 1 and Wave 2:
- mvp/main.py (FastAPI)
- mvp/kaplan_meier.py (pure Python survival)
- mvp/db.py (SQLite schema + seed)
- mvp/worker.py (rate-limited ERP dispatcher)
- mvp/static/index.html (dashboard)
- mvp/requirements.txt, mvp/README.md
Update docs/STATE.md: Current Phase: 08-VERIFY.
```

Verify:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r mvp/requirements.txt
PYTHONPATH=. uvicorn mvp.main:app --host 127.0.0.1 --port 8000 &
sleep 3
python3 skills/senior-fde-verify/scripts/smoke_test.py
```

### M8 — Verify

```text
Run the skill skills/senior-fde-verify/SKILL.md.
Drive the running server from HTTP (urllib is enough — no new dependency).
Exercise the four acceptance scenarios (idle filter, severe-duty shift, replay
burst idempotency, ERP 429 back-off + circuit breaker at 3 attempts).
Write docs/VERIFICATION.md with actual HTTP status codes, JSON bodies, and
UTC timestamps. Update docs/STATE.md: Current Phase: 09-HANDOFF.
```

Verify: `python3 scripts/workshop_check.py --expect M8`. The script fails if `VERIFICATION.md` has any `[FAIL]` line.

### M9 — Handoff

```text
Run the skill skills/senior-fde-handoff/SKILL.md.
Write docs/HANDOFF.md: a 3-minute live demo script (UI clicks + exact curl),
a deliverables index with links to every phase file, and a Phase-2 enterprise
hardening checklist (VPC, SSO/RBAC, managed Postgres, OpenTelemetry).
Mark Current Phase: COMPLETED in docs/STATE.md.
```

Verify: `python3 scripts/workshop_check.py --expect M9`

---

## 8. If a participant is stuck — the recovery path

The `examples/` folder is the reference answer set. On the main path nobody copies from `examples/`. On the recovery path, replace `<showcase>` with the chosen track (`heavy-fleet-ttf`, `retail-supply-risk`, or `energy-ops-graphrag`):

```bash
SHOWCASE=heavy-fleet-ttf          # or retail-supply-risk, or energy-ops-graphrag
mkdir -p docs/uml
cp examples/$SHOWCASE/DISCOVERY.md docs/DISCOVERY.md
cp examples/$SHOWCASE/RECON.md docs/RECON.md
cp examples/$SHOWCASE/BRD.md docs/BRD.md
cp examples/$SHOWCASE/SRD.md docs/SRD.md
cp examples/$SHOWCASE/uml/*.mmd docs/uml/
cp examples/$SHOWCASE/ARCHITECTURE.md docs/ARCHITECTURE.md
cp examples/$SHOWCASE/PLAN.md docs/PLAN.md
```

Then re-run the checks in order. Participants who used the recovery path still finish with a passing `validate_spec.py --target-phase 07-MVP` and can continue M7 → M9 on their own.

---

## 9. Comparing the two tracks

The three tracks are **not** random. They are deliberate inverses that prove the method generalises across domains and across problem classes (prediction vs retrieval).

| Dimension | Track A — Heavy Fleet TTF | Track B — Retail Supply Risk | Track C — Energy Ops GraphRAG |
| --- | --- | --- | --- |
| Problem class | Survival / prediction | Survival / prediction | Retrieval over a knowledge graph |
| Primary data | Engine-hour overhaul logs | PO lead-time history | 50 nodes, 66 directed edges, 10 segments |
| Censoring / gap source | Scheduled rebuilds | Cancelled / partial POs | Multi-hop chains invisible to flat RAG |
| Live telemetry | Vibration, oil temp, load factor | POS velocity, on-hand, ASN ETA | n/a (static ontology) |
| Regime split | STANDARD_DUTY vs SEVERE_DUTY | Normal vs promotion-uplift | Local anchor + 2-hop vs global community rollup |
| Decision threshold | RUL < 240 h | Projected DOS < promotion cover | Return anchors + 2-hop neighbours with provenance |
| Governance invariant | Idempotent ERP work orders, 15 req/min | Idempotent transfer orders, 18 req/min | `nodes_used` + `edges_used` surfaced as data |
| Failure cost | USD 18k–45k/day remote downtime | £8k–£25k/day promo stockout | Lost analyst trust after one bad RAG answer |
| MVP endpoint | `POST /api/v1/telemetry` | `POST /api/v1/risk` | `GET /api/v1/search?mode=local\|global` (Streamlit UI) |

Tracks A and B end in the same pattern: Kaplan-Meier on censored data + rate-limited idempotent write-back to a legacy ERP. Track C ends in a different pattern: anchor + N-hop graph traversal with provenance-by-construction. Seeing the method work on both shapes of problem is the point.

---

## 10. Facilitator checklist

- **T-24 h**: participants fork the repo and create (then stop) a Codespace.
- **T-15 min**: start the session, confirm every participant is in a chatroom and has the Codespace restarting.
- **During**: in each chatroom the participant posts `M<N> PASS` or `M<N> STUCK`. The instructor only unlocks the next milestone when most chatrooms are `PASS`. `STUCK` rooms run the recovery path in §8, then catch up.
- **Wrap-up**: ask each room to post its `docs/HANDOFF.md` demo-script link. The session is complete when every room's `scripts/workshop_check.py --expect M9` exits `0`.

---

## 11. Where to go next

- Dive into the full installer and architecture in [`README.md`](README.md).
- Add a fourth showcase of your own: copy any of the three existing `examples/<showcase>/` folders as a template, replace the data + customer notes, and run the whole pipeline from M0.
- Contribute back via [`CONTRIBUTING.md`](CONTRIBUTING.md) — the PR template lists the local checks your change must still pass.
- Security concerns: see [`SECURITY.md`](SECURITY.md).
