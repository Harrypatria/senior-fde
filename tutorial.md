# Tutorial / Tutorial Index

**EN** — [Open the English tutorial →](tutorial.en.md)
**ID** — [Buka tutorial Bahasa Indonesia →](tutorial.id.md)

---

## What this tutorial teaches / Apa yang diajarkan

**EN** — You will play the role of a **Forward Deployed Engineer (FDE)**: hear the customer problem, write traceable specifications, and *only then* build a vertical-slice MVP that is proven to run. No code is written until the spec gate passes.

**ID** — Anda memainkan peran **Forward Deployed Engineer (FDE)**: mendengar masalah pelanggan, menulis spesifikasi yang bisa dilacak, dan *baru kemudian* membuat irisan produk (MVP) yang terbukti berjalan. Tidak ada kode yang ditulis sebelum gerbang spesifikasi lulus.

---

## The 11-skill pipeline / Pipeline 11 skill

```mermaid
flowchart LR
  subgraph Spec["Spec phases — no application code / fase spesifikasi, belum menulis kode"]
    direction LR
    M0[M0 · using-senior-fde<br/>docs/STATE.md]
    M1[M1 · discover]
    M2[M2 · recon]
    M3[M3 · brd<br/>REQ-XX]
    M4[M4 · srd<br/>SYS-XX]
    M5[M5 · uml]
    M6[M6 · plan]
    M0 --> M1 --> M2 --> M3 --> M4 --> M5 --> M6
  end
  M6 -->|validate_spec.py gate / gerbang| M7[M7 · mvp]
  M7 --> M8[M8 · verify]
  M8 --> M9[M9 · handoff]
  Eval[[senior-fde-eval]] -. guards each SKILL.md / menjaga setiap SKILL.md .-> Spec
```

**The one invariant / Invarian satu-satunya:** no file inside `mvp/` exists until `docs/PLAN.md` exists *and* `validate_spec.py --target-phase 07-MVP` exits `0`. Tidak ada file di dalam `mvp/` yang boleh ada sebelum `docs/PLAN.md` ada *dan* `validate_spec.py --target-phase 07-MVP` keluar dengan kode `0`.

---

## Pick your showcase / Pilih showcase

Both tracks pass the same gates; only the customer notes and the `examples/<showcase>/` folder differ. Kedua jalur lulus gerbang yang sama; hanya catatan rapat dan folder `examples/<showcase>/` yang berbeda.

| Track / Jalur | Domain | Math / Matematika | Folder |
| --- | --- | --- | --- |
| **A. Heavy Fleet TTF** | PdM for mining, agriculture, oil & gas, construction. *PdM alat berat (tambang, pertanian, migas, konstruksi).* | Kaplan-Meier on right-censored rebuild logs. *Kaplan-Meier pada log rebuild right-censored.* | [`examples/heavy-fleet-ttf/`](examples/heavy-fleet-ttf/) |
| **B. Retail Supply Risk** | Multi-node grocery / general-merchandise allocation with promotions. *Alokasi ritel grosir multi-node dengan promo.* | Kaplan-Meier on cancelled / partial PO lead times. *Kaplan-Meier pada lead-time PO yang dibatalkan/parsial.* | [`examples/retail-supply-risk/`](examples/retail-supply-risk/) |

**EN** — Industrial cohort? Track A. Retail cohort? Track B. If unsure, pick A — it's the default used throughout the tutorial examples.

**ID** — Kelompok industri? Jalur A. Kelompok ritel? Jalur B. Jika ragu, pilih A — itu default yang dipakai di seluruh contoh tutorial.

---

## How the two tracks compare / Perbandingan kedua jalur

| Dimension / Dimensi | Track A — Heavy Fleet | Track B — Retail Supply Risk |
| --- | --- | --- |
| Primary data / Data utama | Engine-hour overhaul logs | PO lead-time history |
| Censoring source / Sumber censoring | Scheduled rebuilds (log selesai sebelum rusak) | Cancelled / partial POs (PO dibatalkan/parsial) |
| Live telemetry / Telemetri live | Vibration, oil temp, load factor | POS velocity, on-hand, ASN ETA |
| Regime split / Pemisahan rezim | STANDARD vs SEVERE_DUTY | Normal vs promotion-uplift |
| Decision threshold / Ambang keputusan | RUL < 240 h | Projected DOS < promotion cover |
| ERP rate limit | 15 req/min | 18 req/min |
| Failure cost / Biaya kegagalan | USD 18k–45k/day remote downtime | £8k–£25k/day promo stockout |
| MVP endpoint | `POST /api/v1/telemetry` | `POST /api/v1/risk` |

Both end in the same architectural pattern: **Kaplan-Meier on censored data + idempotent rate-limited write-back to a legacy ERP.** *Keduanya berakhir dengan pola arsitektur yang sama: Kaplan-Meier di atas data tersensor + penulisan balik ke ERP legacy yang idempoten dan rate-limited.*

---

## Milestone quick-reference / Referensi cepat milestone

| Code | Phase | Expected files | `Current Phase` in `STATE.md` |
| --- | --- | --- | --- |
| M0 | Router | `docs/STATE.md` | `01-DISCOVERY` |
| M1 | Discover | `docs/DISCOVERY.md` | `02-RECON` |
| M2 | Recon | `docs/RECON.md` | `03-BRD` |
| M3 | BRD | `docs/BRD.md` (REQ-01…) | `04-SRD` |
| M4 | SRD | `docs/SRD.md` (every REQ traced to SYS) | `05-UML` |
| M5 | UML | `docs/uml/{use-case,data-model,activity-flow}.mmd` | `06-PLAN` |
| M6 | Plan | `docs/PLAN.md` (atomic tasks, Wave 1/2/3) | `07-MVP` |
| M7 | MVP | `mvp/main.py`, `mvp/kaplan_meier.py`, `mvp/db.py`, `mvp/worker.py`, `mvp/static/index.html` | `08-VERIFY` |
| M8 | Verify | `docs/VERIFICATION.md` | `09-HANDOFF` |
| M9 | Handoff | `docs/HANDOFF.md` | `COMPLETED` |

Every milestone is proven by one command: `python3 scripts/workshop_check.py --expect M<N>` — it exits `0` only when the required files exist and `docs/STATE.md` carries the right `Current Phase`.

---

## Open the full guide / Buka panduan lengkap

| Language / Bahasa | File | Length |
| --- | --- | --- |
| English | [`tutorial.en.md`](tutorial.en.md) | ~360 lines |
| Bahasa Indonesia | [`tutorial.id.md`](tutorial.id.md) | ~800 lines |

Both cover: prerequisites (Codespaces setup), the customer notes for each track, the exact chat prompt and shell check for every milestone M0–M9, a recovery path when a participant is stuck, and a facilitator checklist for cohorts of up to 100 people.

---

## Related docs / Dokumen terkait

- [`README.md`](README.md) — install (`npx senior-fde`), architecture diagram, multi-harness install table.
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — how to open a PR and the local checks it must pass.
- [`SECURITY.md`](SECURITY.md) — how to report a security issue in a skill, the installer, or the showcase.
- [`examples/heavy-fleet-ttf/HANDOFF.md`](examples/heavy-fleet-ttf/HANDOFF.md) — reference handoff deliverable (3-min demo script + Phase-2 enterprise hardening checklist).
