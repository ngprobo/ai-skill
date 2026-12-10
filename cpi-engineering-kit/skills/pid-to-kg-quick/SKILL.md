---
name: pid-to-kg-quick
display_name: P&ID / SLD → Knowledge Graph + System Check & System Description
description: "Ubah drawing P&ID/PFD/skematik dan SLD elektrikal (PDF vektor/scan) — fire hydrant, sprinkler, chiller, pump room, MV/LV one-line CGK — jadi knowledge graph (alur upstream/downstream, instrumen, control loop; sumber, busbar, breaker+normal state, RMU, trafo, proteksi), plus system check dan system description (.md/.docx) dengan sequence of operation dan kontingensi otomatis. Adaptasi pid-to-kg (MIT) untuk Quick. Gunakan saat user bilang 'P&ID ke knowledge graph', 'digitalkan P&ID', 'baca skematik', 'baca SLD', 'single line diagram', 'upstream/downstream dari X', 'apa yang padam kalau breaker X dibuka', 'normally open point', 'control loop', 'system description', 'buat system description dari PID/SLD', 'deskripsi proses', 'sequence of operation', 'system check P&ID', atau melampirkan drawing MEP/elektrikal."
icon: "🕸️"
trigger: p&id ke knowledge graph
inputs:
  - name: pdf_path
    description: "Path PDF drawing (P&ID/PFD/schematic) di komputer user atau workspace"
    type: path
    required: true
  - name: pages
    description: "Halaman P&ID di dalam PDF, mis. '1' atau '47-60' (kosong = tanya user bila PDF > 3 halaman)"
    type: string
  - name: plant_name
    description: "Nama sistem/plant, mis. 'CGK062 Fire Hydrant'"
    type: string
tools: [run_python, run_python_with_write, file_copy, file_read, file_read_image, open_in_session_tab]
---

## Overview
Membaca drawing P&ID dan membangun knowledge graph proses yang bisa ditanya ("apa yang mengumpani tangki X?", "valve apa antara pompa dan header?"). Pembagian kerja: **skrip** (deterministik) melakukan probe, render, tile, hints, build, QA, DuckDB, DEXPI; **agent** membaca gambar dan menulis satu file ekstraksi JSON per sheet. Upstream: `ScottDuncanAI/PID-to-Knowledge-Graph` (MIT, lihat `references/UPSTREAM_LICENSE.md`). Paket `pidkg` digabung ke `scripts/pidkg_flat.py` karena sandbox Quick memblok `sys.path`, `__file__`, `importlib`, `.format()`. Diuji 2026-12-10 pada `CGK062-SD-M-1008 Overall Fire Hydrant Schematics` (vector_text, 5000×3532 px) → 55 node, 68 edge, DEXPI valid.

## Aturan dasar
- **Hanya halaman P&ID.** PDF panjang (laporan, spec) → tentukan `{{pages}}` atau tanya user.
- **Satu sistem = satu work dir = satu graph.** Jangan campur sheet dari plant berbeda.
- **Satu revisi.** Dua revisi drawing yang sama (mis. "system normalisation A/B") → tanya user mana yang dipakai.
- **Catat hanya yang tergambar.** Tidak mengarang tag/koneksi/loop; ragu → `confidence` rendah atau `unreadable` (list of string).
- **QA loop wajib.** Rebuild sampai 0 error; cek ulang setiap warning di gambar.
- **Hasil adalah ekstraksi mesin** — wajib review engineer (FRE/FE) sebelum dipakai untuk desain, operasi, MOP, atau safety.

## Workflow

### Step 1: Siapkan file & loader
- **Mode**: `deterministic`
- **Tool**: `file_copy`, `run_python_with_write`
- **Input**: `{{pdf_path}}`
- **Output**: PDF di `tmp/<nama>.pdf`; work dir `artifacts/pid_<plant_id>/`; `ns` (fungsi pidkg)
- **Validate**: `load_pidkg` tanpa error
```python
SKILL_DIR = "<path skill ini>"   # folder yang berisi scripts/
exec(open(f"{SKILL_DIR}/scripts/quick_runner.py").read())
ns = load_pidkg(SKILL_DIR)
```
- **On failure**: File di device → `file_copy` dulu ke workspace (skrip tidak bisa membaca device langsung)

### Step 2: Probe
- **Mode**: `deterministic`
- **Tool**: `run_python_with_write`
- **Input**: PDF, work dir, `{{plant_name}}`
- **Output**: `manifest.json`; kelas tiap halaman (`vector_text`, `vector_outlined`, `raster`, `raster_with_text`, `hybrid`)
- **Validate**: Laporkan 1 baris ke user, mis. "1 sheet vektor dengan text layer"
`probe(ns, pdf, W, plant_name)`

### Step 3: Render, orientasi, hints
- **Mode**: `deterministic`
- **Tool**: `run_python_with_write`, `file_read_image`
- **Input**: halaman `{{pages}}`
- **Output**: `pages/page_NN/` (page.png, overview.png, overview_grid.png, tiles/, tiles.json) + `hints/page_NN.json`
- **Validate**: Buka `overview_grid.png`; teks drawing harus tegak (orientasi menurut label drawing, bukan title block). Kalau miring → `render(..., rotation=90)` (searah jarum jam)
`render(ns, pdf, W, [1]); hints(ns, pdf, W, [1])`
- **On failure**: Halaman raster/outlined → tidak ada OCR di Quick; hints kosong, catat di laporan

### Step 4: Ekstrak tiap sheet
- **Mode**: `agentic`
- **Tool**: `file_read_image`, `file_read`
- **Input**: overview + setiap tile non-blank + crop zoom; `references/extraction_procedure.md` (WAJIB diikuti), `isa_5_1.md`, `symbol_guide.md`, `ontology.md`, `schema/extraction.schema.json`
- **Output**: `extract/page_NN.json` per sheet (simpan sebelum sheet berikut)
- **Validate**: Self-check di extraction_procedure §6; `tiles_reviewed` berisi semua tile non-blank
- Zoom: `crop(W, 1, [x0,y0,x1,y1], scale=1.5)` lalu `file_read_image`
- Kosakata `kind` harus dari ontology (mis. `centrifugal_pump`, `tank`, `butterfly_valve`, `check_valve`, `gate_valve`, `relief_valve`). Fire protection: diesel/jockey pump = `centrifugal_pump` + `attributes.driver`; hydrant pillar/Siamese = `boundary` sink atau `other` dengan `name`; PS/PG/FM tanpa nomor = `function` (bukan tag karangan).
- Sheet banyak → boleh paralel dengan sub-agent, satu sheet per sub-agent.

### Step 5: Build & QA loop
- **Mode**: `deterministic` + `agentic`
- **Tool**: `run_python_with_write`
- **Input**: `extract/*.json`
- **Output**: `kg/graph.json`, `graph.duckdb`, `summary.md`, `qa_report.md`, `graph.dexpi.xml` (hanya bila valid), `dexpi_export_report.md`
`res = build(ns, W, plant_id="cgk062_fh", plant_name="...", source="<file>.pdf")`
- **Validate**: 0 error. Setiap warning dicek di gambar; yang benar (mis. off-page ke drawing yang tidak diberikan) boleh dibiarkan dan dilaporkan
- **On failure**:
  - `plant_id` harus `[A-Za-z_][A-Za-z_0-9]*` (tanpa tanda hubung) → kalau tidak, DEXPI gagal
  - `unreadable` harus list of string
  - `duplicate_tag` (mis. dua "PRV") → hapus `tag`, pakai id unik + `notes`
  - `component_not_connected` → masukkan komponen ke `path` line
  - DuckDB "different configuration" → pakai work dir baru (koneksi lama terkunci)

### Step 6: Laporkan & tanya graph
- **Mode**: `agentic`
- **Tool**: `run_python`, `open_in_session_tab`
- **Input**: `kg/`
- **Output**: lokasi output; jumlah equipment/instrumen/loop; 2–3 contoh alur dari `summary.md`; status DEXPI; ketidakpastian; pernyataan wajib review engineer
- Query: `q(W, "SELECT * FROM equipment_flow")`, `q(W, "SELECT * FROM downstream('TK-FH-P1')")`, `upstream(id)`; view: `equipment`, `equipment_flow`, `instruments`, `loops`, `signals`


### Step 7: System description & system check (P&ID)
- **Mode**: `deterministic` + `agentic`
- **Tool**: `run_python_with_write`, `open_in_session_tab`
- **Input**: `kg/graph.json` dari Step 5 (0 error); opsional hasil walk-down lapangan
- **Output**: `kg/system_check.md`, `kg/system_description.md` + `.docx`
```python
exec(open(f"{SKILL_DIR}/scripts/pid_sysdesc.py").read())
r = PID_write_sysdesc(W, "CGK062 Fire Hydrant System", {"date": "10 Dec 2026", "author": "Probo Nogoya (CPI)"},
                      field=[{"item": "FHPR-1-01", "check": "suction BFV present & open", "result": "match", "note": "site walk 12 Dec"}])
```
- **System check** = verifikasi bahwa equipment, line, valve, instrumen, dan safety interlock sesuai **standar engineering** DAN **kondisi lapangan aktual**:
  - *Equipment*: terhubung ke proses; pompa punya isolasi suction, check valve & isolasi discharge; tangki punya fill line.
  - *Safety*: relief/PRV discharge pompa (fire pump NFPA 20 / SNI); interlock / start signal termodelkan.
  - *Instruments*: setiap instrumen mengukur titik yang terlokasi; pressure switch start pompa; level alarm tangki.
  - *Lines & valves*: valve berada di line; arah aliran tergambar (bukan inferensi); ukuran tercatat.
  - *QA build*: semua issue dari `qa_report.md`.
  - *Field verification*: hasil walk-down (`field=[...]`, result `match|mismatch`). Tanpa walk-down → baris **NOT CHECKED** dan open item.
- **System description (13 bagian)**: tujuan & scope · **alur kerja pembuatan** · overview · equipment · process flow · valve & isolasi · instrumentasi & kontrol · **sequence of operation** (jockey → duty → standby untuk fire pump; menyesuaikan pompa/tangki yang ada) · **kontingensi otomatis** (satu pompa / tangki dikeluarkan dari graph → outlet yang kehilangan suplai) · system check · interface · asumsi & open items · tabel review.
- **Validate**: Tidak ada FAIL tanpa penjelasan; status DRAFT; start pressure/timing tidak dikarang (ambil dari controller schedule).
- **On failure**: Header pompa dimodelkan sebagai `boundary` → kontingensi salah (semua pompa tampak "mati"). Modelkan header bersama sebagai equipment `kind: other` lalu rebuild.
- Diuji 2026-12-10 pada CGK062-SD-M-1008: 21 PASS, 5 WARN (level alarm tangki, PRV jockey, 14 arah aliran inferensi, 2 QA), field NOT CHECKED; kontingensi: satu pompa keluar → tidak ada outlet hilang; TK-FH-P1 hilang → semua suction hilang (TK-FH-P2 masih future).

## Mode SLD (single-line diagram elektrikal)
Dipakai untuk drawing MV/LV one-line, RMU loop, trafo, genset, UPS, switchboard. Probe/render/crop/hints sama (Step 1–3); ekstraksi dan build memakai `scripts/sld_kg.py` dan `references/sld_extraction.md`.

1. **Pilih halaman** — PDF shop drawing sering berisi sampul/transmittal di halaman awal; SLD-nya ada di halaman dengan text layer terbesar. Render dengan `long_edge=7000` untuk A3/A1 yang padat.
2. **Ekstrak** `extract_sld/page_NN.json` mengikuti `references/sld_extraction.md`: `nodes` (source, busbar, breaker/VFI/LBS/disconnector/fuse, transformer, CT/VT, relay, RMU/switchboard, load), `connections` (power path, urut dari sumber), `protection` (relay → input CT/VT → trip device + fungsi ANSI), `interlocks`, `off_page`, `unreadable`. **Selalu catat `normal_state`** (open/closed) setiap alat switching — tanpa itu analisis energisasi tidak benar.
3. **Build**: `exec(open(f"{SKILL_DIR}/scripts/sld_kg.py").read()); res = sld_build(W, "cgk065_mv", "CGK065 MV")` → `kg_sld/graph.json`, `graph.duckdb` (tabel `nodes`, `edges`, `protection`; macro `connected(id)` mengikuti hanya alat yang tertutup), `summary.md`, `qa_report.md`, `diagram.mmd` (Mermaid).
4. **QA SLD**: `not_connected`, `breaker_without_protection`, `normal_state_missing`, `deenergised_normal` (alat tidak bertegangan dalam kondisi normal), `parallel_sources` (interlock dilanggar), `rating_missing`, `off_page`.
5. **Pertanyaan khas**: trafo ini disuplai dari mana (normal vs dengan switching)? Apa yang padam bila VCB-F1 dibuka (`connected()` sebelum/sesudah)? Di mana normally-open point? Item mana yang single-source? Relay mana yang men-trip breaker ini?
6. **System description (dari SLD)** — setelah `sld_build`, jalankan `sld_write_sysdesc(W, "<nama sistem>", {"date": "...", "author": "..."})` → `kg_sld/system_description.md` + `.docx`. Isi 15 bagian: tujuan & scope, referensi, overview, incoming supply, switchboard (tabel device + normal state), ring & RMU (feed normal vs alternatif), trafo, proteksi (ANSI), kontrol/interlock/monitoring, suplai auxiliary, operasi normal (trafo ← sumber), **skenario kontingensi** (hilang sumber / feeder trip → trafo yang padam → alat yang ditutup untuk restorasi; dihitung dari graph), interface & scope split, asumsi & open items, tabel review.
   - Semua angka/rating berasal dari ekstraksi; yang diinferensi tercantum di §14. Status dokumen selalu **DRAFT — for FRE/FE/designer review, not for switching/LOTO/MOP**.
   - Bila perlu format resmi, teruskan ke **Technical Writing** (format narrative/SOP) memakai isi ini.
   - Diuji 2026-12-10 pada E-111 R1 versi lengkap: 2 switchboard MV-1A/1B (masing-masing incomer Day 1 + future, bus-tie NO, 3 feeder), 6 RMU, 6 trafo 750 kVA (4.500 kVA); kehilangan satu PLN incomer → 3 trafo padam → dipulihkan dengan menutup NOP ring.
- Kosakata simbol mengikuti IEC 60617 (set simbol seperti template `synergycodes/ng-diagram-single-line-diagram`: breaker, disconnector, earthing switch, surge arrester, 2-/3-winding transformer, CT, VT, dll.), diperluas untuk distribusi DC: RMU, VFI, LBS, UPS, genset, ATS.
- Uji pertama (hal. 3, sebagian kanan terpotong) salah membaca satu switchboard dengan bus-coupler; pembacaan ulang versi lengkap menunjukkan **dua switchboard (MV-1A, MV-1B) dengan bus-tie**. Pelajaran: baca seluruh lebar drawing dan cek label 'SWITCH ROOM @ …' sebelum memodelkan switchboard.
- **Keselamatan**: hasil SLD tidak boleh dipakai sebagai dasar switching/LOTO/MOP tanpa verifikasi FRE/FE dan dokumen switching resmi (MCM).

## Output
Folder `artifacts/pid_<plant_id>/` berisi pages/, extract/, hints/, kg/ (6 file) + ringkasan di chat.

## Lessons Learned
### Do
- Mulai dari sheet skematik (overall schematic), bukan layout/denah — layout tidak punya konektivitas yang jelas.
- Equipment schedule di drawing (pump duty/standby, kPa, L/s, kW) masuk `attributes`/`name`.
- Ring main dengan puluhan pillar: boleh diringkas sebagai satu `boundary` dulu, lalu diperinci di iterasi kedua.
- Pakai CGK site code baku di `plant_id` (mis. `cgk062_fh`).

### Don't
- Jangan pakai skrip CLI asli (`build_kg.py` dll.) di Quick — memakai `sys.path`; pakai `quick_runner.py`.
- Jangan menyerahkan `graph.dexpi.xml` lama bila build terakhir DEXPI FAILED.
- Jangan memakai hasil untuk keputusan desain/safety tanpa review FRE/FE.

### Common Failures
- OCR (rapidocr) tidak tersedia di Quick → drawing scan/outlined-text tanpa hints; QA `possible_missed_tags` tidak berjalan; baca lebih teliti.
- Drawing A0 → 12 tile; baca semua, catat di `tiles_reviewed`.

### When to Ask the User
- Halaman mana yang P&ID dalam PDF panjang.
- Revisi mana bila ada dua versi (A/B, as-built vs tender).
- Kode/tag yang tidak terbaca setelah zoom.
