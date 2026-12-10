---
name: sld-to-kg
display_name: "SLD → Knowledge Graph & System Description (MV/LV elektrikal)"
description: "Baca single-line diagram (SLD / one-line) MV/LV — utility/PLN incomer, switchboard, busbar, bus-tie, breaker/VFI/LBS dengan normal state, RMU open-loop ring, trafo, CT/VT, relay & fungsi ANSI, interlock — jadi knowledge graph, lalu QA energisasi dan system description (.md/.docx) dengan operasi normal dan kontingensi otomatis (hilang sumber / feeder trip → apa yang padam → alat yang ditutup untuk restorasi). Gunakan saat user bilang 'baca SLD', 'single line diagram', 'one-line', 'MV schematic', 'trafo ini disuplai dari mana', 'apa yang padam kalau breaker X dibuka', 'normally open point', 'proteksi relay', 'buat system description dari SLD', 'deskripsi sistem kelistrikan', atau melampirkan SLD."
icon: "⚡"
trigger: baca sld
inputs:
  - name: pdf_path
    description: "PDF SLD (vektor atau scan)"
    type: path
    required: true
  - name: system_name
    description: "Nama sistem, mis. 'CGK065 MV Power Distribution'"
    type: string
tools: [run_python, run_python_with_write, file_copy, file_read, file_read_image, open_in_session_tab]
depends-on: [8a2d46aaf28846ada9cead9de11f210e]
---

## Overview
Skill khusus SLD. Memakai probe/render/crop dari skill **P&ID / SLD → Knowledge Graph** (`quick_runner.py`) dan modul SLD `scripts/sld_kg.py` yang dibundel di sini. Agent membaca drawing; skrip membangun graph, QA, analisis energisasi, dan system description. Kosakata simbol IEC 60617 (seperti template synergycodes/ng-diagram-single-line-diagram) diperluas untuk distribusi data center (RMU, VFI, LBS, UPS, genset, ATS).

## Workflow

### Step 1: Siapkan & render
- **Mode**: `deterministic`
- **Tool**: `file_copy`, `run_python_with_write`
- **Input**: `{{pdf_path}}`
- **Output**: halaman SLD terender (`long_edge=7000–8000` untuk A3/A1 padat)
- **Validate**: pilih halaman dengan text layer terbesar (sampul/transmittal sering di halaman awal)
```python
PK = "<path skill pid-to-kg-quick>"; SD = "<path skill ini>"
exec(open(f"{PK}/scripts/quick_runner.py").read()); ns = load_pidkg(PK)
probe(ns, pdf, W, "{{system_name}}"); render(ns, pdf, W, [page], long_edge=8000)
exec(open(f"{SD}/scripts/sld_kg.py").read())
```

### Step 2: Baca seluruh drawing
- **Mode**: `agentic`
- **Tool**: `file_read_image`, `run_python`
- **Input**: overview + crop zoom per bay; teks text layer (`ns["text_runs"]`) untuk label & posisi
- **Output**: peta sumber → switchboard → feeder → ring → trafo
- **Validate**: **baca seluruh lebar drawing**; cek label "SWITCH ROOM @ …", "TO MV-1A/1B", "DAY 1 / FUTURE" sebelum memutuskan jumlah switchboard dan tie
- **On failure**: bagian terpotong → jangan disimpulkan; catat di `unreadable`

### Step 3: Ekstrak `extract_sld/page_NN.json`
- **Mode**: `agentic`
- **Input**: `references/sld_extraction.md`
- **Output**: nodes, connections (jalur daya saja), protection, interlocks, off_page, unreadable
- **Validate**: setiap alat switching punya `normal_state`; future = `status:"future"`; suplai kontrol = `status:"aux"`; topologi hasil inferensi dicatat

### Step 4: Build & QA
- **Mode**: `deterministic`
- **Tool**: `run_python_with_write`
- **Input**: `res = sld_build(W, "cgk065_mv", "{{system_name}}")`
- **Output**: `kg_sld/graph.json`, `graph.duckdb` (macro `connected(id)`), `summary.md`, `qa_report.md`, `diagram.mmd`
- **Validate**: 0 error; warning `deenergised_normal`, `parallel_sources`, `breaker_without_protection`, `normal_state_missing` dicek ulang di drawing

### Step 5: System description
- **Mode**: `deterministic` + `agentic`
- **Tool**: `run_python_with_write`, `open_in_session_tab`
- **Input**: `sld_write_sysdesc(W, "{{system_name}}", {"date": ..., "author": ...})`
- **Output**: `kg_sld/system_description.md` + `.docx` — 15 bagian: scope, referensi, overview, incoming supply, switchboard, ring & RMU (feed normal vs alternatif), trafo, proteksi, kontrol/interlock/monitoring, auxiliary, operasi normal, **kontingensi otomatis**, scope split, asumsi, review
- **Validate**: status DRAFT; semua asumsi (urutan ring, lokasi NOP, normal state bus-tie) ada di §14

### Step 6: Laporkan
- **Mode**: `agentic`
- **Input**: hasil Step 4–5
- **Output**: ringkasan sistem, temuan QA, skenario kontingensi, asumsi yang harus dikonfirmasi, link file

## Output
`artifacts/sld_<id>/kg_sld/` (graph, DuckDB, summary, QA, Mermaid, system description md/docx).

## Lessons Learned
### Do
- Satu switchboard per "SWITCH ROOM"; bus-tie antar board, bukan bus-coupler, bila ada label "TO MV-1A / TO MV-1B".
- Ambil rating dari teks (20kV 1250A 25kA 3s; 750kVA KNAN Dyn11 6%Z; CT 500/1A 5P20) — jangan dari ingatan.
- Kontingensi dihitung dari graph; selalu disebut indikatif.
### Don't
- Jangan menyimpulkan temuan kritis dari crop sebagian (uji pertama salah membaca 1 switchboard + bus-coupler).
- Jangan memakai hasil untuk switching, LOTO, MOP, atau setting proteksi — wajib verifikasi FRE/FE + dokumen switching resmi (MCM).
### When to Ask the User
- Urutan ring / lokasi normally-open point bila tidak tercetak.
- Revisi mana bila ada revision cloud.
