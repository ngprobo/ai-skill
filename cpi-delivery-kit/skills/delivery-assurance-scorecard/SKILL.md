---
name: delivery-assurance-scorecard
display_name: "Delivery Assurance Scorecard (Schedule · Delivery · Quality · Safety)"
description: "Nilai kesehatan proyek dengan bukti, bukan klaim: jalankan aturan delivery assurance (Schedule, Project Delivery, Quality, Safety) ke daftar proyek, beri RAG per pilar, daftar pengecualian, dan tampilkan scorecard visual. Gunakan saat user bilang 'delivery assurance', 'assurance scorecard', 'health check proyek', 'gate review', 'cek proyek mana yang red', 'audit delivery', atau menyiapkan exec pack / steering committee. Versi awal (v0.1) — akan diperbarui bertahap."
icon: "🛡️"
trigger: delivery assurance scorecard
inputs:
  - name: projects_csv
    description: "CSV proyek (dummy atau ekspor Procore/RetroWSU) dengan kolom: project,csd,cfd,progress_pct,po_date,baseline_approved,gate_ok,open_ncr_max_days,obs_open_max_days,safety_plan_ok,vendor_audit_ok"
    type: path
    required: true
    default: "~/Downloads/pmstack/evals/cases/assurance-projects.csv"
  - name: as_of_date
    description: "Tanggal penilaian (YYYY-MM-DD) untuk menghitung progress yang diharapkan"
    type: string
    default: today
tools: [url_fetch, run_python_on_device_with_write, run_python_on_device]
---

## Overview
Laporan biasa = apa yang diklaim PM. Assurance = apakah bukti cocok dengan klaim. Skill ini menjalankan aturan (invariant) ke `{{projects_csv}}` per `{{as_of_date}}`, memberi PASS/FAIL/NO-DATA per aturan, RAG per pilar dan per proyek, lalu menampilkan scorecard HTML interaktif. Sumber kebenaran kerangka: `~/Downloads/pmstack/assurance/delivery-assurance.md` (20 aturan; 8 sudah otomatis).

## Workflow

### Step 1: Muat kerangka & ambang
- **Mode**: `deterministic`
- **Tool**: `run_python_on_device`
- **Input**: `~/Downloads/pmstack/assurance/delivery-assurance.md`, `rules.yaml`
- **Output**: Daftar aturan aktif + ambang (toleransi progress 10 poin, NCR 30 hari, observasi 14 hari, aturan kritis S1/D1/D2/Q4/H2)
- **Validate**: File ada dan terbaca
- **On failure**: Pakai nilai default di atas, beri tahu user bahwa repo pmstack tidak ditemukan

### Step 2: Validasi input
- **Mode**: `agentic`
- **Input**: `{{projects_csv}}`
- **Output**: Data proyek yang siap dicek
- **Validate**: Semua kolom wajib ada; tanggal ISO
- **On failure**: Kolom kosong → biarkan sebagai NO-DATA (jangan diisi tebakan). Kolom hilang → tanya user atau petakan dari ekspor Procore/RetroWSU.

### Step 3: Jalankan pengecek
- **Mode**: `deterministic`
- **Tool**: `run_python_on_device`
- **Input**: `scripts/check_rules.py` (salinan juga di `~/Downloads/pmstack/assurance/check_rules.py`), `{{projects_csv}}`, `{{as_of_date}}`
- **Output**: Per proyek: RAG + hasil S1, S3, D1, D2, Q3, H1, H2, H3
- **Validate**: Setiap proyek punya 8 hasil
- **On failure**: Sandbox memblok `sys.path` → jalankan via `exec(open(path).read())` seperti di sesi awal

Logika: expected progress = (as_of − CSD)/(CFD − CSD) × 100, dibatasi 0–100. RAG proyek: RED jika ada FAIL kritis atau >2 FAIL; AMBER jika ada FAIL atau NO-DATA; selain itu GREEN. RAG pilar memakai aturan yang sama per pilar.

### Step 4: Sanity check hasil (verify before trust)
- **Mode**: `agentic`
- **Input**: Hasil Step 3
- **Output**: Hasil terverifikasi
- **Validate**: Cek 1–2 angka secara manual (mis. expected progress). Bila hasil berbeda dari harapan, periksa dulu apakah harapannya yang salah — di sesi awal, pengecek benar dan ekspektasi ALPHA yang keliru.
- **On failure**: Catat di `~/Downloads/pmstack/CHANGELOG.md`

### Step 5: Tampilkan scorecard visual
- **Mode**: `agentic`
- **Input**: Hasil terverifikasi
- **Output**: HTML artifact inline (load `html_design` dulu): judul berupa temuan, kartu proyek dengan RAG + 4 pill pilar (bisa diklik), tabel aturan × proyek dengan label KRITIS, daftar pengecualian proyek terpilih beserta nilai bukti, baris sumber
- **Validate**: Tanpa scroll horizontal; warna hanya dari token status
- **On failure**: Fallback ke tabel markdown

### Step 6: Ringkas & tindak lanjut
- **Mode**: `agentic`
- **Input**: Scorecard
- **Output**: 2–4 bullet temuan per proyek RED/AMBER + catatan berapa aturan yang belum otomatis + decision card langkah berikut
- **Validate**: Tidak ada yang dikirim ke orang lain (draft-not-send)

## Output
Scorecard HTML interaktif + ringkasan temuan berbahasa Indonesia. Opsional: isi `~/Downloads/pmstack/assurance/scorecard-template.md`.

## Lessons Learned
### Do
- Perlakukan NO-DATA sebagai Amber — bukti hilang adalah temuan.
- Jangan pernah melemahkan aturan agar lolos; ubah datanya hanya jika datanya yang salah, dan catat di CHANGELOG.
- Satu tarikan data (ekspor), banyak pengecekan — jangan memukul Procore berulang.
- Sebutkan terang-terangan berapa dari 20 aturan yang benar-benar otomatis.

### Don't
- Jangan memasukkan data internal (ID proyek, nama PM, angka) ke repo pmstack publik.
- Jangan pakai `sys.path` di sandbox on-device (diblok).

### Common Failures
- Ekspektasi eval salah, bukan pengecek → verifikasi aritmetika dulu.
- CSD/CFD kosong → S3 NO-DATA, bukan FAIL.

### When to Ask the User
- Memetakan ekspor Procore/RetroWSU nyata ke kolom CSV.
- Menambah atau mengubah ambang/aturan kritis.
- Sebelum membagikan scorecard ke siapa pun.

### Backlog (perbarui over time)
- Otomatiskan 12 aturan sisanya: S2 DCMA-14, S4 SPI/float, S5 CFD konsisten, D3 change record, D4 CPI, D5 RAID aging, D6 cadence WSU, Q1 ITP, Q2 submittal, Q4 urutan Cx L1–L5, Q5 handover, H4 foto observasi severity tinggi, H5 leading indicators.
- Konektor data nyata CPI (Procore observations, RetroWSU CSD/CFD, vendor audit list).
- Simpan scorecard HTML ke `pmstack/assurance/`.
