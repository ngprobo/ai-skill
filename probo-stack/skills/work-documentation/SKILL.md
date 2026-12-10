---
name: work-documentation
display_name: "Work Documentation — Dokumentasi Kerja Otomatis (pola CPI-Kiro)"
description: "Dokumentasikan setiap pekerjaan Probo ke satu struktur rapi di ~/Downloads/CPI-Kiro: tracker, folder per proyek (README + chat-log), area terpisah (cpi, ip-consulting, prototypes, career, learning), dan case study portfolio. WAJIB dijalankan otomatis di akhir setiap sesi kerja yang menghasilkan keputusan atau file. Juga gunakan saat user bilang 'dokumentasikan', 'catat sesi ini', 'update tracker', 'buat proyek baru', 'buat case study', 'rapikan dokumentasi', atau 'di mana file proyek X'."
icon: "🗂️"
trigger: dokumentasikan
inputs:
  - name: project
    description: "Nama proyek yang dikerjakan di sesi ini (boleh kosong — agent menebak dari percakapan lalu konfirmasi bila ragu)"
    type: string
    required: false
  - name: mode
    description: "log (default, akhir sesi) · new (proyek baru) · close (proyek selesai → case study) · find (cari dokumentasi proyek)"
    type: string
    default: log
tools: [run_python_on_device_with_write, run_python_on_device]
---

## Overview
Satu tempat untuk semua pekerjaan: `~/Downloads/CPI-Kiro/`. Aturan terkunci ada di `CONVENTIONS.md` (baca dulu setiap kali). Tidak ada migrasi file lama — dokumentasi dimulai dari sekarang; file tetap di lokasinya, chat-log cukup menautkan path-nya. Balas dalam Bahasa Indonesia; isi dokumentasi boleh Inggris atau Indonesia mengikuti isi proyek.

## Struktur
```
CPI-Kiro/
├── project-tracker.md          ← satu baris per proyek (Project | Area | Folder | Status | Next step | Updated)
├── CONVENTIONS.md
├── areas/{cpi,ip-consulting,prototypes,career,learning}/README.md
├── projects/<area>-<slug>/README.md · chat-log.md · files/ · _archive/
├── portfolio/README.md + <year>-<slug>.md (dari _case-study-template.md)
└── projects/_project-template/
```

## Workflow

### Step 1: Baca konvensi & tracker
- **Mode**: `deterministic`
- **Tool**: `run_python_on_device`
- **Input**: `CONVENTIONS.md`, `project-tracker.md`
- **Output**: Daftar proyek yang ada + aturan penamaan
- **Validate**: Kedua file terbaca
- **On failure**: Bila hilang, buat ulang dari struktur di atas, beri tahu user

### Step 2: Tentukan proyek & area
- **Mode**: `agentic`
- **Input**: `{{project}}` atau isi percakapan sesi ini
- **Output**: Folder target `projects/<area>-<slug>/`
- **Validate**: Cocok dengan baris tracker yang ada; bila tidak ada → mode `new`
- **On failure**: Ragu antara 2 proyek atau area → tanya user (satu decision card)
Area: cpi (proyek DC, safety Kingpin, vendor, MCM, WSU) · ip-consulting (klien merek) · prototypes (Flash Merek, DiakonLine, ASSIST, app) · career (development plan, 1:1 Ade, PMP, lamaran, pmstack) · learning (kursus, AI/ML, buku). Satu sesi boleh menyentuh >1 proyek — log ke masing-masing.

### Step 3: Tulis dokumentasi sesuai `{{mode}}`
- **Mode**: `deterministic`
- **Tool**: `run_python_on_device_with_write`
- **Input**: Ringkasan sesi
- **Output**:
  - **log**: append ke `chat-log.md` → `### YYYY-MM-DD` berisi apa yang dikerjakan · keputusan · file yang dihasilkan (path lengkap) · langkah berikut. Perbarui bagian Last Updated, Current State, Key Decisions (dengan tanggal), Open Questions, Next Steps. Tambah file baru ke File inventory di README.
  - **new**: salin `_project-template/`, isi Purpose/Owner/Inventory, tambah baris tracker.
  - **close**: status tracker = Done; buat `portfolio/<year>-<slug>.md` dari template (Shareable = No), isi Situation/What I did/Decisions/Result dengan sumber; tambah baris di `portfolio/README.md`.
  - **find**: tampilkan baris tracker + Current State + Next Steps + path file.
- **Validate**: Baris tracker untuk proyek itu bertanggal hari ini; entri sesi tidak duplikat (cek tanggal + isi)
- **On failure**: Jangan menimpa — selalu append; versi lama ke `_archive/`

### Step 4: Laporkan singkat
- **Mode**: `agentic`
- **Input**: Hasil Step 3
- **Output**: 2–3 baris: proyek yang dicatat, keputusan yang terekam, tautan qw-file ke chat-log
- **Validate**: Tidak ada file yang dipindah atau dihapus

## Output
chat-log dan tracker yang selalu terkini; README per proyek dengan inventaris file; case study siap portfolio saat proyek selesai.

## Lessons Learned
### Do
- Jalankan di akhir setiap sesi yang menghasilkan keputusan atau file, tanpa diminta.
- Tautkan path asli file (Downloads, Kingpin/analysis, agent_files, repo) — jangan memindahkan.
- Pertahankan konvensi lama: Kingpin raw/analysis, WSU archive, prototype versions/.
- Tulis keputusan beserta alasan dan tanggal — itu bahan case study dan 1:1.
- Case study: setiap angka hasil wajib bersumber; konten rahasia tetap Shareable = No.

### Don't
- Jangan migrasi atau memindah 1.400+ file lama di Downloads (keputusan user 2026-12-10).
- Jangan mendokumentasikan folder keuangan pribadi (Payslip, Reimbursement, Financial position).
- Jangan menyentuh folder `.git` atau isi repo.
- Jangan pakai `sys.path` di sandbox on-device.

### Common Failures
- Nama site tidak seragam (CGK62, CGK 062) → normalisasi ke `CGK062` di nama folder/teks.
- Sesi pendek tanpa keputusan/file → cukup satu baris log, jangan bikin entri panjang.

### When to Ask the User
- Proyek atau area ambigu.
- Sebelum mengubah status proyek ke Done.
- Sebelum menandai case study Shareable = Yes.
