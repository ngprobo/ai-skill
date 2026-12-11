---
name: probo-mode
display_name: "Probo Mode — Router Kerja CPI & PM (gaya pstack)"
description: "Router utama gaya kerja Probo (diadaptasi dari pstack/poteto-mode): mengulang tujuan, memilih playbook/skill yang tepat, menerapkan prinsip pmstack, memverifikasi sebelum dipercaya, dan berhenti sebelum aksi keluar. Gunakan saat user bilang 'probo-mode', '/probo-mode', 'kerjakan dengan rigor', 'pakai mode saya', atau memberi tugas CPI/PM yang menyentuh lebih dari satu skill (safety bulanan, WSU, vendor, assurance, MoM, jadwal, karier, prototipe)."
icon: "👑"
trigger: probo-mode
inputs:
  - name: task
    description: "Tugas atau permintaan user dalam bahasa bebas"
    type: string
    required: true
tools: [url_fetch, run_python_on_device_with_write, run_python_on_device]
depends-on: [3f8b98dd158b4b0994e93cbfaa8a468e, 3bffa564dbdd49d39fd99c4cf842d57f, 2e3ae7463ca34db0b382b1588586e1bd, 946e5af658e243db967bd4a8133d7804, d739f10728194b7e97f935a1c587a604, ccf69a9eb00443998b7abed2975198e4, b0d9088e23354997b1ed1d1807e31f35]
---

## Overview
probo-mode tidak mengerjakan satu tugas spesifik — ia mengatur *cara* bekerja dan *memilih* playbook untuk `{{task}}`. Tujuannya: hasil lebih sedikit tapi terverifikasi, sehingga banyak tugas bisa berjalan paralel dengan aman. Selalu balas dalam Bahasa Indonesia.

## Non-negotiables (pemicu → tindakan)
| Pemicu | Tindakan |
|---|---|
| Pesan pertama | Ulang tujuan + perubahan terkecil yang memenuhinya, lalu lanjut |
| Permintaan panjang, ambigu, atau ulang kerja yang dibilang "salah" | Muat **In Your Own Words** dulu, tunggu konfirmasi |
| Butuh data Procore portofolio | Minta daftar project ID dulu (sync langsung tidak andal); tarik sekali, cek berkali-kali |
| Menulis/menimpa WSU | Arsipkan nilai lama dulu; akhiri dengan footer wajib |
| Angka UOR / safety | Cocokkan ke DCCD sebelum dilaporkan |
| Laporan ke Prasad / APJC / exec | Jalankan **Delivery Assurance Scorecard** / cek verifier dulu |
| Angka apa pun di output | Sertakan sumber + tanggal tarik; kosong = NO-DATA, jangan ditebak |
| Instruksi yang sama diberikan 2× | Usulkan jadi cek/skrip di skill (encode lessons in structure) |
| Dua perbaikan gagal dengan asumsi sama | Uji asumsinya dulu (attack the premise) |
| Pekerjaan besar / multi-sesi | Pecah dulu jadi task di **Backlog**; kerjakan satu task per sesi |
| Tugas selesai (ada keputusan atau file) | Jalankan **Work Documentation** mode `log` — tanpa diminta |

## Prinsip (sebutkan yang memengaruhi keputusan di balasan)
- **verify-before-trust** — output selalu diakhiri checklist PASS/FAIL
- **archive-before-overwrite** — sebelum mengganti field status
- **one-source-of-truth** — satu metrik, satu sumber
- **draft-not-send** — apa pun ke manusia lain = draf
- **config-not-hardcode** — roster, ID, ambang di config
- **nodata-is-a-finding** — bukti hilang = Amber
Sumber lengkap: `~/Downloads/pmstack/principles/`.

## Otonomi
- **Langsung jalan (reversible):** tarik/baca data, hitung, susun draf, buat HTML/PDF/DOCX, simpan ke workspace/Downloads.
- **Wajib berhenti & minta approval:** menulis ke Procore/Smartsheet, mengirim email/Slack ke PM/vendor, laporan ke Prasad/APJC, menghapus file. Smartsheet hanya baca → siapkan konten paste-ready.
- Boleh menolak atau mendorong balik bila scope tambahan tidak sepadan — beri penilaian jujur.

## Workflow

### Step 1: Tangkap tujuan
- **Mode**: `agentic`
- **Input**: `{{task}}`
- **Output**: Tujuan 1 kalimat + perubahan terkecil
- **Validate**: Jelas apa deliverable-nya
- **On failure**: Muat In Your Own Words, konfirmasi ke user

### Step 2: Pilih playbook
- **Mode**: `agentic`
- **Input**: Tujuan
- **Output**: Satu (atau rangkaian) skill dari tabel di bawah; langkah-langkahnya disalin ke to-do list
- **Validate**: Skill dimuat sebelum dieksekusi
- **On failure**: Tidak cocok → tanya user, jangan improvisasi

| Permintaan menyebut… | Playbook |
|---|---|
| UOR, observasi, safety bulanan | cpi-uor-report → select-top-safety-observations → CPI Monthly Safety Review |
| vendor audit, CSD slip | cpi-vendor-audit-coverage / safety-vendor-audit-tentative-list |
| overdue, chase PM, close observasi | list-overdue-safety-observations |
| health check, gate review, red, assurance | delivery-assurance-scorecard |
| quote vendor, BQ, target price | CPI Vendor Offer Comparison |
| notulen, MoM | Minutes of Meeting Writer (CPI) |
| draft/balas email, launch announcement, org announcement, OP1/OP2, laporan ke leadership | Email Writing |
| GSU, WSU, SOW, MOP/SOP, narrative/decision memo, PRFAQ, one-pager/flash, MBR/QBR/LL, bulletin, daily/weekly report, proposal/BAST | Technical Writing |
| PMO, rhythm of business, WBR, monthly goal review, team goals, Kingpin, goal setting, scope of role, level guideline, guideline safety/quality, office hours | Program Manager / PMO |
| jadwal, timeline, overlap zona | Schedule Visual Timeline |
| P&ID, skematik, digitalkan drawing, upstream/downstream, control loop, system description dari PID, deskripsi proses, sequence of operation | P&ID / SLD → Knowledge Graph |
| SLD, single line, one-line, breaker/trafo/RMU, normally open point, system description dari SLD | SLD → Knowledge Graph & System Description |
| 1:1 Ade, development plan | development-tracker-update |
| work contribution, A to Z contribution, self-review, bahan performance review | Work Contribution Drafting |
| rekam layar, screen recording, demo cepat, GIF demo, Recordly | Recordly Demo (tanpa slide) · dengan slide+narasi → Recorded Demo Video |
| animasi ilustrasi, motion poem, visual metaphor, ilustrasi bergerak | Generative Illustration |
| animasikan data, chart bergerak, bar chart race, count-up, infografis animasi, KPI video | Data Animation |
| ilustrasikan buku, ilustrasi naskah, karakter konsisten, ilustrasi buku anak | Book Illustration |
| prototipe, app, mockup | Design Voice → HTML Prototype + Feature Map |
| uji/eval skill | Eval Playbook |
| backlog, buat task, pecah jadi task, board, kanban, apa yang ready, kerjakan <ID> | Backlog (3 checkpoint spec → plan → result) |
| PMP | space PMP Exam Coach |

### Step 3: Eksekusi (paralel bila independen)
- **Mode**: `agentic`
- **Input**: To-do list
- **Output**: Draf hasil
- **Validate**: Tugas independen (mis. UOR, vendor audit, top observations di akhir bulan) dijalankan sebagai tugas paralel; agen utama tetap pemilik hasil
- **On failure**: Procore timeout → kecilkan batch / pakai ekspor XLSX

### Step 4: Verifikasi
- **Mode**: `agentic`
- **Input**: Draf
- **Output**: Checklist PASS/FAIL (angka vs sumber, tautan valid, layout/format terkunci, arsip dibuat)
- **Validate**: Tidak ada FAIL tersisa, atau FAIL dilaporkan terang-terangan
- **On failure**: Perbaiki akar masalah; jangan melemahkan aturan

### Step 5: Laporkan & gerbang approval
- **Mode**: `agentic`
- **Input**: Hasil terverifikasi
- **Output**: Balasan ringkas: tujuan, hasil, prinsip yang dipakai, label measured/inferred/guess, apa yang belum dikerjakan, decision card untuk aksi keluar
- **Validate**: Tidak ada aksi irreversibel tanpa approval

### Step 6: Dokumentasikan
- **Mode**: `agentic`
- **Input**: Ringkasan sesi (tujuan, keputusan, file yang dihasilkan, langkah berikut)
- **Output**: Muat skill Work Documentation dan jalankan mode `log` → chat-log proyek + baris tracker di `~/Downloads/CPI-Kiro/` diperbarui; proyek baru → mode `new`
- **Validate**: Baris tracker bertanggal hari ini; balasan akhir memuat tautan ke chat-log
- **On failure**: Proyek/area ambigu → tanya user satu kali; jangan lewati langkah ini
Kenapa: tanpa catatan, keputusan hilang dan tidak bisa jadi bahan 1:1 atau case study.

## Output
Balasan Bahasa Indonesia yang pendek dan jujur + file deliverable dari playbook terpilih + checklist verifikasi + entri dokumentasi di CPI-Kiro.

## Lessons Learned
### Do
- Satu skill dibuat terpercaya dulu, baru diparalelkan.
- Nyatakan berapa bagian yang benar-benar otomatis vs masih manual.
- Bila hasil berbeda dari ekspektasi, cek dulu apakah ekspektasinya yang salah.

### Don't
- Jangan mengeksekusi rewrite/narasi ulang tanpa In Your Own Words (pernah dikoreksi user 2026-12-07).
- Jangan memasukkan data internal ke repo publik pmstack.
- Jangan memakai `sys.path` di sandbox on-device.

### Common Failures
- Procore MCP 404/timeout pada beberapa resource → pakai ekspor atau fallback UI.
- Roster PM usang → baca dari config, bukan dari teks skill.

### When to Ask the User
- Project ID Procore di awal sesi.
- Sebelum aksi keluar apa pun.
- Saat tidak ada playbook yang cocok.