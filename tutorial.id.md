# Tutorial Live Session: Senior FDE dari Discovery sampai MVP

> 🌐 English version: [`tutorial.en.md`](tutorial.en.md) · Index: [`tutorial.md`](tutorial.md)

Panduan ini untuk sesi langsung yang diikuti sekitar 100 orang. Setiap peserta bekerja di cloud IDE lewat browser. Laptop peserta tidak perlu memasang Python, Git, atau editor.

## Tiga jalur showcase (pilih salah satu)

Repo berisi tiga studi kasus lengkap. Pilih **satu** di awal sesi. Setiap milestone di bawah bekerja untuk ketiganya; hanya catatan rapat pelanggan dan folder `examples/<showcase>/` yang berbeda.

| Jalur | Domain | Metode inti | File rujukan |
| --- | --- | --- | --- |
| **A. Heavy Fleet TTF** (default) | PdM alat berat (tambang, pertanian, migas, konstruksi) | Kaplan-Meier untuk log rebuild right-censored | [`examples/heavy-fleet-ttf/`](examples/heavy-fleet-ttf/) |
| **B. Retail Supply Risk** | Alokasi multi-node ritel + promo | Kaplan-Meier untuk lead-time PO yang dibatalkan/parsial | [`examples/retail-supply-risk/`](examples/retail-supply-risk/) |
| **C. Energy Ops GraphRAG** | Retrieval di atas 50 entitas + 66 relasi operasi hilir migas | Flat TF-IDF sebagai baseline vs retrieval multi-hop pakai graf | [`examples/energy-ops-graphrag/`](examples/energy-ops-graphrag/) |

Jika sesi Anda **tambang / industri**, pakai Jalur A. Jika sesi Anda **ritel / supply chain**, pakai Jalur B. Jika sesi Anda **retrieval / knowledge graph**, pakai Jalur C. Semua perintah `workshop_check.py`, `validate_spec.py`, dan `smoke_test.py` identik; yang berubah hanya isi dokumen fase.

**Kenapa Jalur C spesial.** Folder `energy-ops-graphrag` membawa dua aplikasi berdampingan: **`flat-rag/`** yang dibangun tanpa senior-fde, dan **`mvp/`** yang dibangun melalui pipeline lengkap. Perbedaannya terlihat di layar:

| Tanpa senior-fde (Flat RAG) | Dengan senior-fde (GraphRAG) |
| :-- | :-- |
| ![Jawaban Flat RAG, baris terpisah](examples/energy-ops-graphrag/assets/rag_without_fde.png) | ![Jawaban GraphRAG dengan provenance](examples/energy-ops-graphrag/assets/graph_rag_with_fde.png) |
| TF-IDF di atas deskripsi baris. Mengembalikan tiga baris terdekat. Tidak ada model entitas, tidak ada traversal relasi, tidak ada provenance. | Pertanyaan sama, satu kali gerbang spec kemudian. Jangkar diselesaikan TF-IDF lalu ego-graph 2-hop menarik seluruh rantai pemasok, proses, dan sistem yang bergantung. Kartu jawaban membawa `nodes_used` dan `edges_used` sebagai data. |

Bukti runtime lengkap ada di [`examples/energy-ops-graphrag/VERIFICATION.md`](examples/energy-ops-graphrag/VERIFICATION.md).

Catatan rapat pelanggan untuk kedua jalur ada di bagian [Catatan rapat pelanggan](#catatan-rapat-pelanggan-dipakai-di-m1). Gunakan hanya satu, sesuai jalur yang Anda pilih.

Peran yang dilatih adalah Forward Deployed Engineer (FDE): mendengar masalah pelanggan, menulis spesifikasi yang bisa dilacak, lalu baru membuat irisan produk (MVP) yang terbukti berjalan.

## Rekomendasi jalur

Gunakan dua alat gratis yang terpisah tugasnya.

| Peran | Alat | Akun | Mengapa |
| --- | --- | --- | --- |
| Komputer sesi (file, terminal, browser aplikasi) | **GitHub Codespaces** | Email, lalu akun GitHub | Repo ini sudah berisi dev container: Python 3.11, `setup.sh`, dan port `8000`. |
| Otak FDE (menulis dokumen fase demi fase) | **GitHub Copilot Chat** di dalam Codespace | Paket Copilot Free | Chat berada di repo yang sama, jadi bisa membaca `skills/` dan menulis `docs/`. |
| Cadangan otak FDE | **Google AI Studio** | Akun Google | Dipakai hanya jika jatah chat Copilot habis. Hasil teks disalin ke file di Codespace. Terminal tetap di Codespace. |
| Cadangan komputer sesi | **Firebase Studio** | Akun Google | Dipakai jika kuota Codespaces akun itu sudah habis. Perintah terminal di bawah tetap sama. |

Google AI Studio sendiri tidak cukup untuk sesi ini. Skill Senior FDE harus menulis file dan lulus perintah `validate_spec.py`. Studio adalah tempat menulis teks. Codespace adalah tempat menyimpan file dan menjalankan gerbang.

Tombol yang dipakai di GitHub adalah **Code → Codespaces → Create codespace on main**. Editor `github.dev` (tombol titik) tidak memiliki terminal, jadi lewati.

### Kuota gratis yang perlu dijaga

Angka kuota berubah. Cek halaman resmi pada hari sesi:

- Codespaces: [github.com/settings/billing](https://github.com/settings/billing) → bagian Codespaces. Akun personal biasanya mendapat jatah core-hours per bulan. Pilih mesin **2-core**. Satu sesi sekitar 2 jam cukup untuk jatah bulanan satu orang, asalkan Codespace **di-stop** setelah sesi.
- Copilot Free: terbatas jumlah chat per bulan. Rencanakan **satu pesan chat per fase** (sekitar 10 pesan). Jika satu fase gagal, kirim ulang sekali, lalu pakai jalur susul.
- AI Studio: [aistudio.google.com](https://aistudio.google.com) punya batas permintaan gratis. Cukup untuk cadangan menulis satu fase.

Seratus orang membuat Codespace bersamaan akan lambat. Minta peserta membuat Codespace **sehari sebelumnya**, lalu stop. Pada hari-H mereka hanya menekan **Restart**.

## Pembagian peran di ruang

- **Instruktur** membagikan layar, membacakan satu fase, lalu menunggu papan milestone.
- **Peserta** menempel prompt, menunggu file tertulis, lalu menjalankan perintah cek.
- Satu fase selesai untuk peserta itu hanya jika baris milestone-nya bertuliskan `[PASS]`.
- Di chat ruang, peserta menulis `M3 PASS` atau `M3 STUCK`. Instruktur baru membuka fase berikutnya ketika sebagian besar ruang sudah `PASS`. Yang `STUCK` menjalankan jalur susul di bagian bawah, lalu menyusul.

Jangan menulis kode aplikasi sebelum `M6` berstatus `[PASS]`.

## Sebelum hari-H (15 menit, sekali)

### 1. Buat akun GitHub dengan email

1. Buka [https://github.com/signup](https://github.com/signup).
2. Isi email, kata sandi, dan nama pengguna.
3. Buka email, lalu selesaikan verifikasi.

### 2. Aktifkan Copilot Free

1. Buka [https://github.com/settings/copilot](https://github.com/settings/copilot).
2. Pilih paket **Free** dan selesaikan aktivasi.

### 3. Fork repositori instruktur

1. Buka URL repo yang dibagikan instruktur.
2. Klik **Fork** → **Create fork**.
3. Fork milik Anda sendiri. Jangan membuat Codespace di repo instruktur, karena pekerjaan 100 orang akan saling menimpa.

### 4. Buat Codespace, lalu stop

1. Di fork Anda, klik **Code** → tab **Codespaces** → **Create codespace on main**.
2. Biarkan mesin **2-core**.
3. Tunggu sampai terminal bawah menampilkan baris dari `setup.sh`, misalnya `[OK] senior-fde skills symlinked...`. Boot pertama bisa 2–4 menit.
4. Menu **Codespaces** di kiri bawah (atau situs [github.com/codespaces](https://github.com/codespaces)) → **Stop codespace**.

## Hari-H: nyalakan komputer sesi

1. Buka [https://github.com/codespaces](https://github.com/codespaces).
2. Pada fork Anda, klik **Restart** atau buka Codespace yang sudah ada.
3. Menu **Terminal → New Terminal**. Prompt berada di root repo. Perintah di bawah adalah bash di dalam Codespace, bukan PowerShell di laptop.

Cek lingkungan:

```bash
python3 --version
bash setup.sh
python3 scripts/workshop_check.py --expect M0
```

Hasil yang dicari:

```text
Python 3.11.x
[OK] senior-fde skills symlinked into .agents/skills and .claude/skills.
[PASS] M0  Skill router dan spec gate ada di repo.
[PASS] Gate M0 terpenuhi. Boleh lanjut.
```

Jika `python3` tidak ketemu, tunggu `postCreateCommand` selesai, lalu jalankan ulang `bash setup.sh`.

### Buka chat Copilot

Di Codespace, buka panel **Copilot Chat**. Pintasan yang umum: `Ctrl+Alt+I`. Pilih mode yang bisa mengedit file di repo.

Setiap prompt di tutorial ini ditempel utuh ke chat. Tunggu sampai agent selesai menulis file. Baru jalankan perintah cek di terminal.

### Jika chat Copilot tidak tersedia

1. Buka [https://aistudio.google.com](https://aistudio.google.com) dengan akun Google.
2. Tempel prompt fase yang sama.
3. Salin jawaban ke file yang disebut prompt itu. Di Codespace Anda bisa menempel lewat editor, atau:

```bash
cat > docs/DISCOVERY.md
```

Tempel isi, lalu tekan `Ctrl+D`.

4. Perintah cek tetap dijalankan di terminal Codespace.

### Jika kuota Codespaces habis

1. Buka [https://studio.firebase.google.com](https://studio.firebase.google.com).
2. Import repo dari fork GitHub Anda.
3. Buka terminal di situ dan jalankan perintah yang sama, mulai dari `bash setup.sh`.

## Papan milestone

Perintah ini boleh dijalankan kapan saja. Papan menunjukkan posisi Anda.

```bash
python3 scripts/workshop_check.py
```

Cek satu gerbang (exit code `0` berarti lolos):

```bash
python3 scripts/workshop_check.py --expect M1
```

| Kode | Fase FDE | File yang harus ada | Isi `Current Phase` di `docs/STATE.md` |
| --- | --- | --- | --- |
| M0 | Lingkungan | skill router ada | belum wajib |
| M1 | 01 Discovery | `docs/DISCOVERY.md` | `02-RECON` |
| M2 | 02 Recon | `docs/RECON.md` | `03-BRD` |
| M3 | 03 BRD | `docs/BRD.md` dengan `REQ-01` … | `04-SRD` |
| M4 | 04 SRD | `docs/SRD.md` memuat semua `REQ-XX` | `05-UML` |
| M5 | 05 UML | `docs/uml/*.mmd` (3 file) | `06-PLAN` |
| M6 | 06 Plan + spec gate | `docs/PLAN.md` dan gate `07-MVP` | `07-MVP` |
| M7 | 07 MVP | `mvp/main.py`, `mvp/README.md` | `08-VERIFY` |
| M8 | 08 Verify | `docs/VERIFICATION.md` berisi `[PASS]` | `09-HANDOFF` |
| M9 | 09 Handoff | `docs/HANDOFF.md` | `COMPLETED` |

Arti status:

- `[PASS]` — fase ini selesai, boleh ikut instruktur ke fase berikutnya.
- `[WAIT]` — file sudah ada, baris fase di `docs/STATE.md` belum tepat. Minta chat memperbaiki satu baris itu, lalu cek ulang.
- `[FAIL]` — artefak belum memenuhi syarat. Kirim ulang prompt fase itu, atau pakai jalur susul.
- `[LOCK]` — fase sebelumnya belum lulus. Jangan loncat.

Bentuk `docs/STATE.md` yang dikenali gerbang:

```markdown
# Engagement State

- **Current Phase**: 02-RECON
- **Last Completed Gate**: 01-DISCOVERY
```

Nilai fase yang sah: `01-DISCOVERY`, `02-RECON`, `03-BRD`, `04-SRD`, `05-UML`, `06-PLAN`, `07-MVP`, `08-VERIFY`, `09-HANDOFF`, `COMPLETED`.

## Aturan untuk setiap fase

1. Instruktur mengumumkan kode milestone, misalnya "sekarang M3".
2. Peserta menempel prompt fase itu ke chat.
3. Peserta menjalankan `python3 scripts/workshop_check.py --expect M3`.
4. Peserta menulis `M3 PASS` atau `M3 STUCK` di chat ruang.
5. Fase berikutnya dimulai setelah instruktur memberi aba-aba.

Folder `examples/` adalah jawaban referensi. Jangan meminta agent menyalin folder itu pada jalur utama. Folder itu hanya untuk jalur susul.

## Catatan rapat pelanggan (dipakai di M1)

Semua peserta memakai catatan yang sama supaya gerbangnya sama. Ini ringkasan rapat, bukan dokumen jadi. **Pilih satu saja** sesuai jalur showcase.

### Jalur A — Heavy Fleet TTF (tambang, pertanian, migas, konstruksi)

```text
Pelanggan mengoperasikan alat berat di empat sektor: tambang (haul truck MIN-HT-01),
pertanian (combine AGR-HV-02), minyak dan gas (pompa OG-PMP-03), dan konstruksi
(excavator CON-EX-04). Sekitar 65% log servis terpotong (right-censored) karena
rebuild terjadwal, bukan karena rusak. SaaS prediktif biasa membuang log itu dan
membuat work order ERP ganda saat gateway satelit memutar ulang paket.

Data OT: asset_id, sector, engine_hours, vibration_rms_mms, oil_temp_c, load_factor_pct.
ERP CMMS dibatasi sekitar 15 permintaan per menit. Downtime lokasi terpencil
18.000–45.000 dolar per hari. Suku cadang kritis butuh 10 hari (240 jam).

MVP yang diminta: hitung survival Kaplan-Meier dari log tersensor, pisahkan
STANDARD_DUTY dan SEVERE_DUTY dari getaran dan suhu oli, lalu kirim work order
ERP yang idempoten dan dibatasi laju ketika sisa umur di bawah 240 jam.
```

### Jalur B — Retail Supply Risk (ritel multi-node + promo)

```text
Pelanggan adalah ritel grosir/umum multi-banner dengan DC regional dan 120+ toko.
SaaS inventori umum mengasumsikan fill-rate kontinu dan membuang lead-time PO
yang dibatalkan atau diterima parsial — persis data right-censored yang paling
informatif. Saat EDI diputar ulang karena jeda carrier, muncul transfer order
ganda yang menyedot margin promo.

Data: POS velocity per toko, on-hand DC, ETA ASN, skor OTIF supplier, kalender promo.
ERP SAP-style dibatasi ~20 req/min (target worker ≤ 18 req/min). Stockout SKU
promo merugikan £8k–£25k/hari; expedited carrier menambah 12–18% biaya logistik.

MVP yang diminta: skor risiko lead-time Kaplan-Meier dari history PO tersensor,
API risiko gabungan on-hand + velocity + uplift promo → projected days-of-supply,
dan transfer order ERP idempoten + rate-limited saat DOS di bawah cover promo.
```

### Jalur C — Energy Ops GraphRAG (retrieval knowledge graph)

```text
Pelanggan adalah operator hilir migas yang mencakup 10 segmen (kilang, gas alam,
LPG, pelumas, SPBU, petrokimia, bahan bakar penerbangan, bahan bakar marin,
trading, dan integrated planning lintas segmen) dengan 50 entitas dan
66 relasi berarah (SUPPLIES, PRODUCES, MONITORS, COORDINATES, ...).

Lead Integrated Planning menjalankan pilot RAG tradisional di atas 300+ dokumen
operasi. Hasilnya hanya tiga baris terdekat dan melewatkan setiap rantai
multi-hop yang penting: supplier → segmen → proses → produk → sistem. Para
analis selalu bertanya, "Kenapa baris ini? Terhubung ke apa lagi?" dan RAG itu
tidak punya jawaban.

Dataset: data/nodes.csv (50 baris: id,label,type,segment,color,radius,description)
dan data/links.csv (66 baris: source,target,relation). Batasan ketat:
sepenuhnya offline, tanpa .env, tanpa kunci LLM eksternal, tanpa Ollama.

MVP yang diminta: layanan retrieval dua mode (Local = anchor + ego 2-hop;
Global = rollup komunitas segmen) yang mengembalikan jawaban bersama
nodes_used dan edges_used sebagai data. Visualisasi graf interaktif memakai
warna NCOL dan radius NRAD persis dari node.js sumber. Baseline Flat RAG di
flat-rag/ tetap di repo supaya kesenjangannya terlihat di hari demo.
```

## M0 — Router FDE

Tempel ke chat:

```text
Baca skills/using-senior-fde/SKILL.md dan AGENTS.md.
Jangan menulis kode aplikasi. Jangan membuat folder mvp/.
Buat docs/STATE.md dengan tepat dua baris kunci ini:
- **Current Phase**: 01-DISCOVERY
- **Last Completed Gate**: (belum ada)
Lalu berhenti. Sebutkan file yang baru ditulis.
```

Cek:

```bash
python3 scripts/workshop_check.py --expect M0
test -s docs/STATE.md && echo "[PASS] STATE.md ada"
```

## M1 — Discovery

Tempel ke chat. Ganti bagian catatan jika instruktur membacakan versi yang sama dari atas.

```text
Jalankan hanya skill skills/senior-fde-discover/SKILL.md.
Baca juga skills/senior-fde-discover/references/discovery-rubric.md.
Jangan menulis kode. Jangan menyalin examples/.

Catatan rapat pelanggan:
<tempel catatan rapat dari bagian atas tutorial>

Tulis docs/DISCOVERY.md yang memuat:
- konteks pelanggan dan alasan SaaS umum gagal
- input data OT dan IT
- bottleneck operasional yang ada angkanya
- hasil MVP yang terukur

Perbarui docs/STATE.md:
- **Current Phase**: 02-RECON
- **Last Completed Gate**: 01-DISCOVERY

Berhenti. Jangan lanjut ke recon.
```

Cek:

```bash
python3 scripts/workshop_check.py --expect M1
```

Lihat cepat isinya:

```bash
python3 - << 'PY'
from pathlib import Path
text = Path("docs/DISCOVERY.md").read_text(encoding="utf-8")
print("baris", len(text.splitlines()))
for key in ("SaaS", "240", "OT"):
    print(key, "OK" if key.lower() in text.lower() or key in text else "CEK ISI")
PY
```

Chat ruang: `M1 PASS` jika perintah `--expect M1` selesai dengan exit code 0.

## M2 — Recon lingkungan

Di terminal, jalankan probe dulu. Simpan keluarannya.

```bash
python3 skills/senior-fde-recon/scripts/probe_env.py | tee /tmp/probe.json
python3 -c "import json; d=json.load(open('/tmp/probe.json')); print('manifests', len(d['manifests'])); print('extensions', list(d['top_extensions'])[:5])"
```

Hasil yang dicari: JSON berisi `manifests`, `env_var_names`, dan `top_extensions`, serta angka manifest lebih dari 0.

Tempel ke chat:

```text
Jalankan hanya skill skills/senior-fde-recon/SKILL.md.
Baca docs/DISCOVERY.md dan file /tmp/probe.json jika ada.
Jangan menulis kode aplikasi. Jangan menyalin examples/.

Tulis docs/RECON.md yang memuat:
- ontologi aset: Sector / Site -> Asset -> SubAssembly -> ERP Material Code
- quirk telemetri, termasuk log right-censored (event teramati vs tersensor)
- quirk ERP: batas laju, idempotensi, dan penahan keselamatan

Perbarui docs/STATE.md:
- **Current Phase**: 03-BRD
- **Last Completed Gate**: 02-RECON

Berhenti.
```

Cek:

```bash
python3 scripts/workshop_check.py --expect M2
```

## M3 — BRD (bahasa bisnis)

Tempel ke chat:

```text
Jalankan hanya skill skills/senior-fde-brd/SKILL.md.
Baca skills/senior-fde-brd/references/brd-template.md, docs/DISCOVERY.md, dan docs/RECON.md.
Jangan menulis skema API atau kode.

Tulis docs/BRD.md, bahasa eksekutif, di bawah 500 kata.
Setiap kemampuan In-Scope wajib punya ID REQ-01, REQ-02, REQ-03, REQ-04.
Sertakan bagian Out-of-Scope.

Perbarui docs/STATE.md:
- **Current Phase**: 04-SRD
- **Last Completed Gate**: 03-BRD

Berhenti.
```

Cek:

```bash
python3 scripts/workshop_check.py --expect M3
python3 - << 'PY'
import re
from pathlib import Path
ids = sorted(set(re.findall(r"REQ-\d+", Path("docs/BRD.md").read_text(encoding="utf-8"))))
print("REQ di BRD:", ", ".join(ids) if ids else "TIDAK ADA")
PY
```

Hasil yang dicari: minimal `REQ-01` sampai `REQ-04`.

## M4 — SRD (kontrak sistem)

Tempel ke chat:

```text
Jalankan hanya skill skills/senior-fde-srd/SKILL.md.
Baca skills/senior-fde-srd/references/srd-template.md, docs/BRD.md, dan docs/RECON.md.
Kumpulkan setiap ID REQ dari BRD. Petakan 100% ke SYS-01, SYS-02, dan seterusnya.
Jangan menulis CSS atau layout.

Tulis docs/SRD.md dengan:
- matriks ketertelusuran REQ ke SYS
- stack Python 3.11, FastAPI, SQLite
- aturan laju, kunci idempotensi, batas retry circuit-breaker, dan audit log
- endpoint yang nanti dicek smoke test:
  GET /health
  GET /api/v1/assets
  GET /api/v1/survival-curves
  POST /api/v1/telemetry

Perbarui docs/STATE.md:
- **Current Phase**: 05-UML
- **Last Completed Gate**: 04-SRD

Berhenti.
```

Cek:

```bash
python3 scripts/workshop_check.py --expect M4
```

## M5 — UML

Tempel ke chat:

```text
Jalankan hanya skill skills/senior-fde-uml/SKILL.md.
Baca skills/senior-fde-uml/references/mermaid-patterns.md, docs/BRD.md, dan docs/SRD.md.
Jangan membuat folder mvp/. Jangan menulis PLAN.md pada langkah ini.

Buat tiga file:
- docs/uml/use-case.mmd diawali flowchart atau graph
- docs/uml/data-model.mmd diawali erDiagram
- docs/uml/activity-flow.mmd diawali sequenceDiagram
Tulis docs/ARCHITECTURE.md yang menautkan ketiga diagram.

Perbarui docs/STATE.md:
- **Current Phase**: 06-PLAN
- **Last Completed Gate**: 05-UML

Berhenti.
```

Cek header diagram dan gerbang:

```bash
python3 - << 'PY'
from pathlib import Path
files = [
    "docs/uml/use-case.mmd",
    "docs/uml/data-model.mmd",
    "docs/uml/activity-flow.mmd",
]
for name in files:
    lines = [ln.strip() for ln in Path(name).read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.strip().startswith("%%")]
    print(name, "->", lines[0] if lines else "KOSONG")
PY
python3 scripts/workshop_check.py --expect M5
```

Hasil yang dicari: tiga baris header Mermaid, lalu `[PASS] Gate M5`.

Perintah `validate_spec.py` tanpa `PLAN.md` memang gagal pada fase ini. Itu diharapkan. Gate penuh ada di M6.

## M6 — Rencana gelombang dan spec gate

Tempel ke chat:

```text
Jalankan hanya skill skills/senior-fde-plan/SKILL.md.
Baca docs/BRD.md, docs/SRD.md, dan docs/uml/.
Jangan menulis kode di mvp/.

Tulis docs/PLAN.md dengan 3 wave. Setiap tugas memuat Task ID, SYS-XX, nama file, dan perintah CLI penerimaan.
Wave 1: model dan SQLite.
Wave 2: API, deduplikasi, mock ERP, circuit breaker.
Wave 3: satu halaman dashboard.

Perbarui docs/STATE.md:
- **Current Phase**: 07-MVP
- **Last Completed Gate**: 06-PLAN

Berhenti sebelum membuat folder mvp/.
```

Cek gerbang resmi. Kode aplikasi baru boleh ditulis setelah perintah ini exit code 0:

```bash
python3 skills/senior-fde-mvp/scripts/validate_spec.py --target-phase 07-MVP
echo "exit=$?"
python3 scripts/workshop_check.py --expect M6
```

Hasil yang dicari:

```text
[PASS] Spec Gate verified: N BRD requirements traced to SRD, PLAN.md present, and 3 UML diagrams validated.
exit=0
[PASS] Gate M6 terpenuhi. Boleh lanjut.
```

`N` adalah jumlah `REQ` di BRD Anda (pada jalur ini biasanya 4).

Jika muncul `[FAIL] Illegal phase jump`, `Current Phase` di `STATE.md` masih terlalu awal. Minta chat mengubahnya ke `07-MVP` hanya setelah `PLAN.md` ada, lalu jalankan ulang perintah di atas.

## M7 — Bangun dan nyalakan MVP

Instruktur mengumumkan: "M6 sudah PASS. Sekarang baru boleh ada folder `mvp/`."

Tempel ke chat:

```text
Jalankan skill skills/senior-fde-mvp/SKILL.md.
Sebelum menulis kode, jalankan:
python3 skills/senior-fde-mvp/scripts/validate_spec.py --target-phase 07-MVP
Lanjutkan hanya jika exit code 0.

Bangun folder mvp/ sesuai docs/PLAN.md, wave demi wave.
Wajib ada:
- mvp/main.py (FastAPI)
- mvp/README.md dengan perintah pasang dan jalankan
- ketergantungan di mvp/requirements.txt
- data awal yang masuk akal, tanpa API key eksternal
Endpoint minimum:
- GET /health
- GET /api/v1/assets
- GET /api/v1/survival-curves
- POST /api/v1/telemetry

Jangan menandai pekerjaan selesai. Setelah file tertulis, ubah docs/STATE.md:
- **Current Phase**: 08-VERIFY
- **Last Completed Gate**: 07-MVP
```

Di terminal, pasang dan jalankan. Biarkan proses ini hidup.

```bash
pip install -r mvp/requirements.txt
PYTHONPATH=. uvicorn mvp.main:app --host 0.0.0.0 --port 8000
```

Buka terminal kedua: **Terminal → New Terminal**. Server tetap di terminal pertama.

```bash
curl -sS http://127.0.0.1:8000/health
echo
curl -sS http://127.0.0.1:8000/api/v1/assets
echo
curl -sS http://127.0.0.1:8000/api/v1/survival-curves
echo
python3 scripts/workshop_check.py --expect M7
```

Di panel **Ports**, baris `8000` muncul. Klik ikon globe untuk membuka dashboard. Itu outcome visual MVP.

Hasil yang dicari di terminal:

- `/health` menjawab HTTP 200
- `/api/v1/assets` menjawab JSON
- `/api/v1/survival-curves` menjawab JSON
- papan menampilkan `[PASS] Gate M7`

### Outcome seluruh proses pada saat MVP menyala

Pada titik ini peserta sudah membawa satu benang yang utuh:

| Tahap | Bukti di repo | Apa yang pelanggan bisa lihat |
| --- | --- | --- |
| Discovery | `docs/DISCOVERY.md` | Masalah dan angka kerugian |
| Recon | `docs/RECON.md` | Peta aset dan quirk ERP |
| BRD | `docs/BRD.md` | `REQ-01` … yang masuk MVP |
| SRD | `docs/SRD.md` | Setiap `REQ` punya `SYS` |
| UML | `docs/uml/*.mmd` | Alur aktor, data, dan dispatch |
| Plan | `docs/PLAN.md` | Tugas wave plus perintah terima |
| Spec gate | exit code 0 | Kode tidak ditulis sebelum spesifikasi lulus |
| MVP | `http://127.0.0.1:8000/` | Dashboard hidup di port 8000 |

Sesi belum selesai sebagai pekerjaan FDE sampai M8 dan M9 lulus. Aplikasi yang menyala tanpa `docs/VERIFICATION.md` belum boleh disebut selesai.

### Jika server Anda belum menyala dalam 8 menit

Jalankan showcase yang sudah ada di repo supaya Anda tetap melihat produk akhirnya. Ini jalur lihat hasil, bukan pengganti `mvp/` Anda.

Terminal server:

```bash
cd examples/heavy-fleet-ttf
pip install -r mvp/requirements.txt
PYTHONPATH=. uvicorn mvp.main:app --host 0.0.0.0 --port 8000
```

Terminal kedua, dari folder yang sama:

```bash
curl -sS http://127.0.0.1:8000/health
echo
python3 mvp/simulate_eval.py
```

Lalu kembali ke root repo sebelum cek berikutnya:

```bash
cd "$(git rev-parse --show-toplevel)"
```

Showcase membuktikan bentuk outcome pipeline yang sama. `M7` pada papan tetap mengawasi folder `mvp/` di root, yaitu hasil kerja fase Anda.

## M8 — Verifikasi runtime

Server di port 8000 harus masih hidup. Di terminal kedua, dari root repo:

```bash
python3 skills/senior-fde-mvp/scripts/validate_spec.py
python3 skills/senior-fde-verify/scripts/smoke_test.py
```

Hasil yang dicari:

```text
[PASS] Spec Gate verified: ...
[PASS] http://127.0.0.1:8000/ -> HTTP 200
[PASS] MVP runtime smoke test succeeded.
```

Jika smoke menulis `[SKIP]` atau `[FAIL]`, endpoint di `mvp/main.py` belum sesuai daftar di M4. Minta chat menambahkan route yang hilang, restart `uvicorn`, lalu jalankan smoke lagi.

Tempel ke chat:

```text
Jalankan skill skills/senior-fde-verify/SKILL.md.
Server sudah berjalan di http://127.0.0.1:8000.
Jalankan validate_spec.py dan skills/senior-fde-verify/scripts/smoke_test.py.
Uji juga tiga hal ini dan catat perintah plus keluaran yang benar-benar terlihat:
1. Akurasi model pada input tersensor dan tidak tersensor.
2. Paket telemetri kritis yang diulang tidak membuat tiket ganda.
3. HTTP 429 dari ERP tiruan berhenti setelah batas retry, tanpa loop tak berujung.

Tulis docs/VERIFICATION.md. Setiap baris yang lulus memakai [PASS].
Jangan menulis [PASS] untuk tes yang tidak Anda jalankan.
Jika masih ada [FAIL], perbaiki mvp/ lalu ulangi tes itu.

Setelah tidak ada [FAIL], perbarui docs/STATE.md:
- **Current Phase**: 09-HANDOFF
- **Last Completed Gate**: 08-VERIFY
```

Cek:

```bash
python3 scripts/workshop_check.py --expect M8
```

## M9 — Handoff

Tempel ke chat:

```text
Jalankan skill skills/senior-fde-handoff/SKILL.md.
Pastikan docs/VERIFICATION.md ada dan tidak memuat [FAIL].
Tulis docs/HANDOFF.md yang memuat:
- skrip demo 3 menit (klik UI dan perintah curl)
- indeks deliverable: BRD, SRD, UML, PLAN, VERIFICATION, mvp/
- peta pengerasan produksi: SSO, jaringan, Postgres, observabilitas

Perbarui docs/STATE.md:
- **Current Phase**: COMPLETED
- **Last Completed Gate**: 09-HANDOFF

Berhenti dan ringkas handoff dalam 5 baris.
```

Cek akhir:

```bash
python3 scripts/workshop_check.py --expect M9
python3 scripts/workshop_check.py
```

Hasil yang dicari: semua baris `[PASS]`, dan kalimat `OUTCOME: pipeline FDE selesai.`

Baca skrip demo:

```bash
python3 - << 'PY'
from pathlib import Path
text = Path("docs/HANDOFF.md").read_text(encoding="utf-8")
print("\n".join(text.splitlines()[:40]))
PY
```

Instruktur meminta 1–2 peserta menjalankan demo 3 menit dari `docs/HANDOFF.md` di port 8000.

## Jalur susul (hanya jika tertinggal lebih dari 5 menit)

Jalur ini menyalin artefak referensi supaya Anda bisa masuk lagi ke fase ruang. Tandai di chat: `M4 CATCH-UP`. Setelah susul, jalankan cek milestone yang sama. Jangan menyalin `examples/heavy-fleet-ttf/STATE.md` karena statusnya sudah `COMPLETED` dan akan melompati fase.

Dari root repo:

Ganti `<showcase>` dengan `heavy-fleet-ttf` (Jalur A), `retail-supply-risk` (Jalur B), atau `energy-ops-graphrag` (Jalur C) sesuai yang dipilih peserta.

```bash
SHOWCASE=heavy-fleet-ttf          # atau retail-supply-risk, atau energy-ops-graphrag
mkdir -p docs/uml
cp examples/$SHOWCASE/DISCOVERY.md docs/DISCOVERY.md
cp examples/$SHOWCASE/RECON.md docs/RECON.md
cp examples/$SHOWCASE/BRD.md docs/BRD.md
cp examples/$SHOWCASE/SRD.md docs/SRD.md
cp examples/$SHOWCASE/uml/*.mmd docs/uml/
cp examples/$SHOWCASE/ARCHITECTURE.md docs/ARCHITECTURE.md
cp examples/$SHOWCASE/PLAN.md docs/PLAN.md
```

Lalu set fase sesuai tempat ruang berada. Contoh jika ruang sedang di M6:

```bash
cat > docs/STATE.md << 'EOF'
# Engagement State

- **Current Phase**: 07-MVP
- **Last Completed Gate**: 06-PLAN

## Artifact Registry

- [x] 01-DISCOVERY -> DISCOVERY.md
- [x] 02-RECON -> RECON.md
- [x] 03-BRD -> BRD.md
- [x] 04-SRD -> SRD.md
- [x] 05-UML -> uml/*.mmd
- [x] 06-PLAN -> PLAN.md
EOF
python3 skills/senior-fde-mvp/scripts/validate_spec.py --target-phase 07-MVP
python3 scripts/workshop_check.py --expect M6
```

Jika ruang sudah di MVP dan Anda hanya perlu aplikasi yang hidup, pakai perintah showcase di bagian M7, dari folder `examples/heavy-fleet-ttf`.

## Menutup sesi

Stop Codespace supaya jatah gratis tidak terus terpakai.

1. Buka [https://github.com/codespaces](https://github.com/codespaces).
2. Pada Codespace sesi ini, pilih **Stop codespace**.

Simpan pekerjaan di fork Anda dengan commit hanya jika instruktur memintanya. File penting yang menjadi hasil sesi:

```text
docs/STATE.md
docs/DISCOVERY.md
docs/RECON.md
docs/BRD.md
docs/SRD.md
docs/uml/use-case.mmd
docs/uml/data-model.mmd
docs/uml/activity-flow.mmd
docs/PLAN.md
docs/VERIFICATION.md
docs/HANDOFF.md
mvp/
```

## Kartu perintah peserta

Jalankan dari atas ke bawah. Jangan lompat baris yang exit code-nya bukan 0.

```bash
python3 --version
bash setup.sh
python3 scripts/workshop_check.py --expect M0
```

```bash
python3 scripts/workshop_check.py --expect M1
```

```bash
python3 skills/senior-fde-recon/scripts/probe_env.py | tee /tmp/probe.json
python3 scripts/workshop_check.py --expect M2
```

```bash
python3 scripts/workshop_check.py --expect M3
```

```bash
python3 scripts/workshop_check.py --expect M4
```

```bash
python3 scripts/workshop_check.py --expect M5
```

```bash
python3 skills/senior-fde-mvp/scripts/validate_spec.py --target-phase 07-MVP
python3 scripts/workshop_check.py --expect M6
```

```bash
pip install -r mvp/requirements.txt
PYTHONPATH=. uvicorn mvp.main:app --host 0.0.0.0 --port 8000
```

Terminal kedua:

```bash
curl -sS http://127.0.0.1:8000/health
python3 skills/senior-fde-verify/scripts/smoke_test.py
python3 scripts/workshop_check.py --expect M7
python3 scripts/workshop_check.py --expect M8
python3 scripts/workshop_check.py --expect M9
```

## Jadwal instruktur (sekitar 150 menit)

| Menit | Aba-aba | Selesai jika |
| --- | --- | --- |
| 0–15 | Restart Codespace, M0 | Chat ruang penuh `M0 PASS` |
| 15–30 | Prompt M1 | `--expect M1` |
| 30–45 | Probe + prompt M2 | `--expect M2` |
| 45–60 | Prompt M3 | `--expect M3` dan ada `REQ-` |
| 60–75 | Prompt M4 | `--expect M4` |
| 75–90 | Prompt M5 | `--expect M5` |
| 90–105 | Prompt M6 | `validate_spec.py` exit 0 |
| 105–130 | Prompt M7, buka port 8000 | `curl /health` menjawab |
| 130–145 | Smoke + prompt M8 | `--expect M8` |
| 145–150 | Prompt M9 dan demo singkat | papan semua `[PASS]` |

Yang tertinggal menjalankan jalur susul pada menit ke-5 fase itu, lalu ikut aba-aba berikutnya.
