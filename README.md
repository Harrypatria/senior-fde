<p align="center">
  <a href="https://github.com/Harrypatria/senior-fde">
    <img src="assets/hero-banner.svg" alt="Senior FDE. Forward Deployed Engineer Skills." width="100%" />
  </a>
</p>

<p align="center">
  <a href="https://github.com/Harrypatria/senior-fde/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/Harrypatria/senior-fde/ci.yml?branch=main&label=CI&style=flat-square&color=3B82F6" alt="CI" /></a>
  <a href="https://www.npmjs.com/package/senior-fde"><img src="https://img.shields.io/npm/dm/senior-fde?style=flat-square&color=3B82F6&label=downloads" alt="npm downloads" /></a>
  <a href="https://github.com/Harrypatria/senior-fde/stargazers"><img src="https://img.shields.io/github/stars/Harrypatria/senior-fde?style=flat-square&color=3B82F6&label=stars" alt="GitHub stars" /></a>
  <a href="https://github.com/Harrypatria/senior-fde/network/members"><img src="https://img.shields.io/github/forks/Harrypatria/senior-fde?style=flat-square&color=3F3F46&label=forks" alt="GitHub forks" /></a>
  <a href="https://www.npmjs.com/package/senior-fde"><img src="https://img.shields.io/npm/v/senior-fde?style=flat-square&logo=npm&logoColor=white&color=27272A&label=npm" alt="npm version" /></a>
  <a href="https://github.com/Harrypatria/senior-fde/commits/main"><img src="https://img.shields.io/github/last-commit/Harrypatria/senior-fde?style=flat-square&label=updated&color=3F3F46" alt="Last commit" /></a>
</p>

<p align="center">
  <code>npx senior-fde</code> ·
  <a href="https://github.com/Harrypatria/senior-fde/stargazers"><strong>Star</strong></a> ·
  <a href="https://github.com/Harrypatria/senior-fde/fork"><strong>Fork</strong></a> ·
  <a href="https://github.com/Harrypatria/senior-fde/blob/main/CONTRIBUTING.md"><strong>Contribute</strong></a> ·
  <a href="https://github.com/Harrypatria/senior-fde/releases/tag/v1.2.14"><strong>v1.2.14</strong></a>
</p>

<p align="center">
  <a href="https://github.com/Harrypatria/senior-fde#how-it-works">
    <img src="assets/repo-timeline-scurve.svg" alt="Senior FDE Pipeline Chronicle" width="100%" />
  </a>
</p>

> **Release — v1.2.14 (2027-01-02).** Ninth showcase: **financial-fraud-queue** (card-not-present investigation prioritisation, ROC-AUC 0.736, PR-AUC 0.114, human-review only, 155/180 queue with 0 negative-net rows). Three Tier-3 fixes from [@Hasban-Fardani](https://github.com/Hasban-Fardani): `validate_spec.py` now parses the bare `Phase:` line the skills write ([#36](https://github.com/Harrypatria/senior-fde/pull/36)), `09-HANDOFF` now requires a PASS verdict for every BRD REQ ([#38](https://github.com/Harrypatria/senior-fde/pull/38)), and the installer links `.claude/skills` with a relative path so moves survive ([#40](https://github.com/Harrypatria/senior-fde/pull/40)). 9/9 showcases pass the spec gate; 16/16 repo tests green; 0 open PRs, 0 open issues. [Release notes](https://github.com/Harrypatria/senior-fde/releases/tag/v1.2.14) · `npx senior-fde@1.2.14 install`

## Same question. Two agents. One spec gate.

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
    <td>Three isolated matches. No links or proof path.</td>
    <td>2-hop links with <code>nodes_used</code> and <code>edges_used</code> to audit every claim.</td>
  </tr>
</table>

Live code: [`examples/energy-ops-graphrag/`](examples/energy-ops-graphrag/) · Proof: [`VERIFICATION.md`](examples/energy-ops-graphrag/VERIFICATION.md)

<p align="center">
  <img src="assets/claude-journey.svg" alt="Claude AI /senior-fde user journey with layered thought process and subskill annotations" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/Harrypatria/senior-fde#showcases">
    <img src="assets/repo-periodic-table.svg" alt="Periodic Table of Senior FDE Elements" width="100%" />
  </a>
</p>

<p align="center">
  <img src="assets/impact-sankey.svg" alt="Senior FDE Invariants Ledger" width="100%" />
</p>

<p align="center">
  <img src="assets/leadership-radial.svg" alt="Showcases and Harnesses Radial Chart" width="100%" />
</p>

<p align="center">
  <img src="assets/agentic-pipeline.svg" alt="Spec-to-MVP Sigil Pipeline" width="100%" />
</p>

## Research: 49 FDE sources

Public sources coded across six criteria (21 Dec 2026). Full list: [`research/SOURCES.md`](research/SOURCES.md).

<p align="center">
  <img src="assets/wef-2032-alignment.svg" alt="FDE evidence map across 49 sources" width="100%" />
</p>

<h3>01. Timeline · <a href="https://github.com/Harrypatria/senior-fde/blob/main/research/timeline.svg">source</a></h3>
<p align="center">
  <a href="https://github.com/Harrypatria/senior-fde/blob/main/research/timeline.svg">
    <img src="assets/research-timeline.svg" alt="Sources by publication month, Jun 2025 to Nov 2026" width="100%" />
  </a>
</p>

<h3>02. Actionability &amp; Independence · <a href="https://github.com/Harrypatria/senior-fde/blob/main/research/matrix.svg">source</a></h3>
<p align="center">
  <a href="https://github.com/Harrypatria/senior-fde/blob/main/research/matrix.svg">
    <img src="assets/research-matrix.svg" alt="2x2 matrix of practical actionability and evidence independence" width="100%" />
  </a>
</p>

<h3>03. Mean Score by Period · <a href="https://github.com/Harrypatria/senior-fde/blob/main/research/longitudinal.svg">source</a></h3>
<p align="center">
  <a href="https://github.com/Harrypatria/senior-fde/blob/main/research/longitudinal.svg">
    <img src="assets/research-longitudinal.svg" alt="Mean dimension score for 2025, H1 2026, and H2 2026" width="100%" />
  </a>
</p>

<details>
<summary><strong>04. Article by Dimension (49 sources · 6 dims)</strong></summary>

<br/>

<p align="center">
  <a href="https://github.com/Harrypatria/senior-fde/blob/main/research/heatmap.svg">
    <img src="research/heatmap.svg" alt="Heatmap of each source scored 0 to 2 on six dimensions" width="100%" />
  </a>
</p>

</details>

---

**Install:** `npx senior-fde` · **Stack:** Python 3.11 · FastAPI · Streamlit 1.68.0 · Mermaid · Node 20 · MIT

<details>
<summary><strong>Unreleased (post v1.2.14)</strong></summary>

<br/>

- `09-HANDOFF` gate: rejects FAIL verdicts, matches `deferred` / `TBD` / `pending` as whole words, and requires every `REQ-XX` in `BRD.md` to appear in `VERIFICATION.md`.
- `smoke_test.py` exits `1` on a broken endpoint (a 404 on a built-in default route is still skipped).
- Installer adds its skills to an existing `.claude/skills` or `.agents/skills` folder instead of skipping it.
- Invoice and customer-master showcases install again (`fastapi` pinned to `0.115.12` to match Streamlit 1.68.0).
- Customer Master DQ Streamlit app shows the same OLA scorecard as `verify_quality.py`.
- CRM Thread Triage runs one sample verification at a time, so two overlapping dashboard calls no longer mix their OLA counts.

</details>

## Install in 60 seconds

Pick your tool. Every command is one line, click the copy button on the right of the code block to grab it.

<details open>
<summary><strong>Claude Code</strong> (recommended)</summary>

<br/>

```bash
npx senior-fde install
```

Installs all 11 skills into `.claude/skills/` in your current project. Then in Claude Code:

```text
/using-senior-fde
```

</details>

<details>
<summary><strong>ChatGPT / Codex / any agent</strong></summary>

<br/>

Clone the repo and point your agent at the `skills/` folder.

```bash
git clone https://github.com/Harrypatria/senior-fde.git
```

Then paste the content of `skills/using-senior-fde/SKILL.md` as a system / developer message, followed by your brief.

```bash
cat skills/using-senior-fde/SKILL.md
```

</details>

<details>
<summary><strong>Global install</strong> (available in every project)</summary>

<br/>

```bash
npm install -g senior-fde
senior-fde install
```

</details>

**Run a showcase.** From inside any `examples/<name>/mvp/`:

```bash
pip install -r requirements.txt && streamlit run app.py
```

<details>
<summary><strong>Showcases (9)</strong></summary>

<br/>

| Showcase | Domain | Proof | Folder |
| :-- | :-- | :-- | :-- |
| **Invoice ERP Posting** | Finance Ops | 7/7 OLA · 28 rows | [`examples/invoice-erp-posting/`](examples/invoice-erp-posting/) |
| **Customer Master DQ** | Master Data | 8/8 OLA · 258 recs · 160 pairs · 0 false merges | [`examples/customer-master-data-quality/`](examples/customer-master-data-quality/) |
| **Energy Ops GraphRAG** | Energy Ops | 50 entities · 66 edges · flat vs graph recall | [`examples/energy-ops-graphrag/`](examples/energy-ops-graphrag/) |
| **Heavy Fleet TTF** | Industrial | 24 runs · 12 censored · median TTF 6,800h | [`examples/heavy-fleet-ttf/`](examples/heavy-fleet-ttf/) |
| **Retail Supply Risk** | Retail | 20 POs · p50 5.0d · 35% censored share | [`examples/retail-supply-risk/`](examples/retail-supply-risk/) |
| **CRM Thread Triage** | Revenue Ops | 28 threads · 24/28 intent · 0 unauthorised writes | [`examples/crm-thread-triage/`](examples/crm-thread-triage/) |
| **Healthcare Prior Auth** | Payer / Clinical | 7/7 OLA · 40 reqs · 0 unauthorised | [`examples/healthcare-prior-authorisation/`](examples/healthcare-prior-authorisation/) |
| **Telco Churn Retention** | Telecom / Growth | 8/8 OLA · AUC 0.756 · 20 contacts · MYR 453 / 18,000 · 1605 excluded · 113 routed | [`examples/telco-churn-retention/`](examples/telco-churn-retention/) |
| **Financial Fraud Queue** | Financial Crime | 8/8 OLA · ROC-AUC 0.736 · PR-AUC 0.114 · 155 / 180 queue · 0 auto-actions | [`examples/financial-fraud-queue/`](examples/financial-fraud-queue/) |

</details>

<details>
<summary><strong>Tutorials &amp; Citations</strong></summary>

<br/>

| Language | File | Scope |
| :-- | :-- | :-- |
| English | [`tutorial.en.md`](tutorial.en.md) | Milestones M0 to M9 |
| Bahasa Indonesia | [`tutorial.id.md`](tutorial.id.md) | Panduan M0 hingga M9 |
| Bilingual Index | [`tutorial.md`](tutorial.md) | Diagram and tracks |

<br/>

```text
Harry Patria · https://github.com/Harrypatria · https://www.patriaco.co.uk · https://convergeni.com/
License: MIT · Security: hpatria85@gmail.com (72h ack, 30d fix SLA)
```

</details>

## Contributors

<a href="https://github.com/Harrypatria/senior-fde/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=Harrypatria/senior-fde" alt="Contributors to senior-fde" />
</a>

Full roster, including contributors whose commit email isn't linked to a GitHub
account, is in [`CONTRIBUTORS.md`](CONTRIBUTORS.md). The image above is generated
by [contrib.rocks](https://contrib.rocks) from the GitHub contributor graph and
refreshes automatically.

## Star history

<p align="center">
  <a href="https://star-history.com/#Harrypatria/senior-fde&Date">
    <picture>
      <source
        media="(prefers-color-scheme: dark)"
        srcset="https://api.star-history.com/svg?repos=Harrypatria/senior-fde&type=Date&theme=dark"
      />
      <source
        media="(prefers-color-scheme: light)"
        srcset="https://api.star-history.com/svg?repos=Harrypatria/senior-fde&type=Date"
      />
      <img
        alt="Star history of Harrypatria/senior-fde"
        src="https://api.star-history.com/svg?repos=Harrypatria/senior-fde&type=Date"
        width="100%"
      />
    </picture>
  </a>
</p>

<p align="center">
  <sub>
    Live chart from <a href="https://star-history.com/#Harrypatria/senior-fde&Date">star-history.com</a>.
    If this chart helps you decide, consider
    <a href="https://github.com/Harrypatria/senior-fde/stargazers">leaving a star</a>. Thank you.
  </sub>
</p>
