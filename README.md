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
  <a href="https://github.com/Harrypatria/senior-fde/stargazers"><strong>Star</strong></a> ·
  <a href="https://github.com/Harrypatria/senior-fde/fork"><strong>Fork</strong></a> ·
  <a href="https://github.com/Harrypatria/senior-fde/blob/main/CONTRIBUTING.md"><strong>Contribute</strong></a> ·
  <a href="https://www.npmjs.com/package/senior-fde"><strong>Install via npm</strong></a>
</p>

> **v1.2.3 (2026-12-25).** New showcase: **Invoice ERP Posting** (28 supplier invoices, 6 OLAs, 7/7 PASS). Pin with `npx senior-fde@1.2.3 install`. [Release notes](https://github.com/Harrypatria/senior-fde/releases/tag/v1.2.3)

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

Live code in [`examples/energy-ops-graphrag/`](examples/energy-ops-graphrag/). Evidence in [`VERIFICATION.md`](examples/energy-ops-graphrag/VERIFICATION.md).

<p align="center">
  <a href="https://github.com/Harrypatria/senior-fde#how-it-works">
    <img src="assets/repo-timeline-scurve.svg" alt="Senior FDE Pipeline Chronicle" width="100%" />
  </a>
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

## Research: FDE evidence map (49 sources)

49 published sources on the Forward Deployed Engineer role, coded on six dimensions (checked 21 December 2026). Full list and method in [`research/SOURCES.md`](research/SOURCES.md).

<p align="center">
  <img src="assets/wef-2032-alignment.svg" alt="FDE evidence map across 49 sources" width="100%" />
</p>

<table>
  <tr>
    <th width="50%">Timeline · 36 / 49 dated</th>
    <th width="50%">Actionability &amp; Independence · 1 high / high</th>
  </tr>
  <tr>
    <td><a href="https://github.com/Harrypatria/senior-fde/blob/main/research/timeline.svg"><img src="research/timeline.svg" alt="Sources by publication month, Jun 2025 to Nov 2026" width="100%" /></a></td>
    <td><a href="https://github.com/Harrypatria/senior-fde/blob/main/research/matrix.svg"><img src="research/matrix.svg" alt="2x2 matrix of practical actionability and evidence independence" width="100%" /></a></td>
  </tr>
  <tr>
    <td>Confirmed publication month from Jun 2025 to Nov 2026.</td>
    <td>1 scores high on both axes; 23 sit in the market-signal cluster.</td>
  </tr>
  <tr>
    <th width="50%">Article by Dimension · 6 dimensions</th>
    <th width="50%">Mean Score by Period · 3 windows</th>
  </tr>
  <tr>
    <td><a href="https://github.com/Harrypatria/senior-fde/blob/main/research/heatmap.svg"><img src="research/heatmap.svg" alt="Heatmap of each source scored 0 to 2 on six dimensions" width="100%" /></a></td>
    <td><a href="https://github.com/Harrypatria/senior-fde/blob/main/research/longitudinal.svg"><img src="research/longitudinal.svg" alt="Mean dimension score for 2025, H1 2026, and H2 2026" width="100%" /></a></td>
  </tr>
  <tr>
    <td>Each source scored 0 to 2 across six coding dimensions.</td>
    <td>Descriptive means across 2025, H1 2026, and H2 2026.</td>
  </tr>
</table>

## Install, star, and contribute

```bash
npx senior-fde
```

- **Star** [`Harrypatria/senior-fde`](https://github.com/Harrypatria/senior-fde/stargazers) to track new showcases and releases.
- **Fork** [the repository](https://github.com/Harrypatria/senior-fde/fork) to adapt the spec gate for your team.
- **Contribute** via [`CONTRIBUTING.md`](https://github.com/Harrypatria/senior-fde/blob/main/CONTRIBUTING.md) or [open an issue](https://github.com/Harrypatria/senior-fde/issues).
- **Download** from [npmjs.com/package/senior-fde](https://www.npmjs.com/package/senior-fde).

**Stack:** Python 3.11 · FastAPI · Streamlit 1.68.0 · Mermaid · Node 20 · Agent Skills Open Standard · MIT License

<details>
<summary><strong>Summary</strong></summary>

<br/>

| Area | Detail |
| :-- | :-- |
| **Release** | v1.2.3 (2026-12-25) · Invoice ERP Posting, 7/7 OLA PASS |
| **Invariant** | No file inside mvp/ until validate_spec.py exits 0 |
| **Install** | npx senior-fde · 11 skills · 10 harnesses |
| **Research** | 49 FDE sources · 36 dated · 6 coding dimensions |

</details>

<details>
<summary><strong>Showcases (6 case studies)</strong></summary>

<br/>

| Showcase | Domain | Proof | Folder |
| :-- | :-- | :-- | :-- |
| **Invoice ERP Posting** | Finance Ops | 7/7 OLA · 28 rows | [`examples/invoice-erp-posting/`](examples/invoice-erp-posting/) |
| **Customer Master DQ** | Master Data | 258 recs · 160 pairs | [`examples/customer-master-data-quality/`](examples/customer-master-data-quality/) |
| **Energy Ops GraphRAG** | Energy Ops | 50 entities · 66 edges | [`examples/energy-ops-graphrag/`](examples/energy-ops-graphrag/) |
| **Heavy Fleet TTF** | Industrial | 4 REQs · 3 UMLs | [`examples/heavy-fleet-ttf/`](examples/heavy-fleet-ttf/) |
| **Retail Supply Risk** | Retail | Multi-node stock | [`examples/retail-supply-risk/`](examples/retail-supply-risk/) |
| **CRM Thread Triage** | Revenue Ops | 25 B2B accounts | [`examples/crm-thread-triage/`](examples/crm-thread-triage/) |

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
