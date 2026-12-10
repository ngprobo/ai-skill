---
name: schedule-visual-timeline
display_name: "Schedule Visual Timeline (HTML) – Zona & Milestone Kritis"
description: "Buat timeline visual HTML satu halaman dari satu atau lebih jadwal proyek/vendor (PDF, gambar, Excel, MS Project, Smartsheet): fase tingkat tinggi per zona, pita overlap antar zona, dan milestone kritis (◆ merah). Gunakan setiap kali user bilang 'get visual', 'buat visual timeline', 'timeline html', 'tampilkan overlap zona', 'gabungkan jadwal dalam satu halaman', 'milestone kritis visual', atau melampirkan jadwal vendor dan ingin melihatnya secara visual."
icon: "📅"
trigger: get visual
inputs:
  - name: schedule_files
    description: "Satu atau lebih file jadwal (PDF/PNG dari vendor, Excel/Smartsheet export, MS Project PDF) atau tab jadwal yang sudah ada di workspace"
    type: path
    required: true
  - name: project_names
    description: "Nama proyek/area untuk tiap jadwal (mis. 'SHLP02, HVSS'); dipakai sebagai label grup di timeline"
    type: string
    required: false
tools: [open_in_session_tab, file_write, run_python, file_edit, file_read, file_read_image, file_read_pdf, file_get_page_raster, file_copy, folder_list]
depends-on: [html_design, highcharts]
---

## Overview
Ubah satu atau lebih jadwal proyek, misalnya jadwal vendor hydrant SHLP02 dan HVSS, menjadi **satu halaman HTML timeline**. Halaman itu menampilkan:
- fase tingkat tinggi per zona/area
- **pita overlap** di periode saat dua zona dikerjakan bersamaan
- **milestone kritis** (◆ merah, yaitu yang menentukan tanggal selesai)
- tabel milestone dan catatan temuan

Tujuannya supaya PM bisa melihat dalam satu layar zona mana yang kritis, kapan zona tumpang tindih, dan bagaimana proyek-proyek berurutan. Gunakan skill ini setelah menerima jadwal vendor, atau saat menyiapkan bahan review untuk manajer.

## Workflow

### Step 1: Baca semua jadwal
- **Mode**: `agentic`
- **Tool**: `file_read_pdf`, `file_get_page_raster`, `file_read_image`, `run_python` (untuk Excel)
- **Input**: {{schedule_files}}
- **Output**: Daftar aktivitas per jadwal (nama, zona/area, tanggal mulai, tanggal selesai, milestone)
- **Validate**: Setiap jadwal punya tanggal mulai/selesai dan pembagian zona yang jelas
- **On failure**: Kalau PDF tidak punya lapisan teks (hasil `file_read_pdf` kosong, misalnya ekspor MS Project), render halaman dengan `file_get_page_raster` scale 2.5, lalu baca tanggal dari gambar. Kalau tanggal tetap tidak terbaca, tanyakan ke user.

Jadwal vendor sering memakai kalender sendiri (7 hari seminggu, atau Senin–Sabtu). Catat kalendernya, karena akan disebut di catatan halaman.

### Step 2: Ringkas ke fase tingkat tinggi dan milestone kritis
- **Mode**: `agentic`
- **Input**: Aktivitas dari Step 1, {{project_names}}
- **Output**: Untuk tiap proyek:
  - baris fase per zona: satu bar dari awal sampai akhir zona, atau gabungan fase umum (manhole + valve, T&C + handover)
  - periode overlap: irisan rentang tanggal antar zona yang berurutan
  - 5–7 milestone, ditandai kritis/tidak
- **Validate**:
  - **Zona kritis** = zona yang selesai paling akhir dan menentukan Mechanical Completion / Construction Completed
  - **Milestone kritis** = milestone di rantai zona kritis sampai handover. Contoh: hydrotest zona terakhir → Mech. completion → Cx → handover
  - Material yang tiba setelah zona terkait mulai juga ditandai kritis
- **On failure**: Kalau dua zona selesai di hari yang sama, tandai keduanya dan sebutkan di catatan.

Ambil level tinggi saja. Satu halaman harus bisa dibaca dalam 30 detik, jadi lebih baik 6 baris per proyek daripada 20.

### Step 3: Bangun HTML dari template
- **Mode**: `agentic`
- **Tool**: `file_read`, `file_write`
- **Input**: Data dari Step 2; template `templates/program_timeline.html` (di folder skill ini)
- **Output**: `artifacts/<Nama>_Program_Timeline.html`
- **Validate**: Ganti isi `ROWS`, `MS`, judul `<h1>`, `.sub`, judul tabel, catatan, baris sumber, garis transisi antar proyek (`plotLines`), serta `min/max` sumbu x.
  - `ROWS` = `[proyek, label, warna, start, finish, kritis]`. Untuk kolom warna: angka indeks = warna zona, `'n'` = netral, `'o'` = baris overlap (kolom ke-4 berisi daftar `[start, finish, label]`), `'m'` = baris milestone
  - `MS[proyek]` = `[tanggal, nama, kritis]`
  - Kalau hanya ada 1 proyek, hapus band/pemisah proyek kedua dan tabel `t2`
- **On failure**: Pastikan modul `xrange` dimuat. Tanpa modul itu Highcharts memberi error #17.

Muat skill `html_design` dan `highcharts` sebelum mengubah HTML. Aturan yang dipakai template:
- Pakai token tema `var(--color-*)` dan `--qs-data-cat-*` untuk warna zona. **Jangan pakai warna hardcode**
- Judul halaman harus berupa temuan, bukan topik. Contoh: "SHLP02 selesai 28 Feb, 4 hari sebelum HVSS mulai galian"
- Zona kritis diberi garis tepi merah, overlap memakai warna `--color-warning`, milestone memakai diamond scatter, dan garis putus-putus dipakai untuk transisi antar proyek
- Tambahkan tabel milestone per proyek, 3–4 catatan, dan baris sumber dokumen

### Step 4: Buka dan cek
- **Mode**: `deterministic`
- **Tool**: `open_in_session_tab`
- **Input**: File HTML dari Step 3
- **Output**: Tab preview
- **Validate**: Minta user mengecek label milestone miring yang mungkin bertumpuk. Atur `rotation`/`y` di dataLabels kalau perlu
- **On failure**: Kalau grafik kosong, biasanya path `/vendor/highcharts/` salah atau ada modul yang kurang.

### Step 5: Simpan ke folder paket (opsional)
- **Mode**: `agentic`
- **Tool**: `file_copy`
- **Input**: File HTML; folder paket proyek user, misalnya `Downloads/Career Journey/hydrant PMP/`
- **Output**: Salinan bernomor di folder paket
- **Validate**: Beri tahu user bahwa file yang memakai `/vendor/` **hanya tampil di Quick**
- **On failure**: Kalau user ingin membuka di browser atau mengirim ke orang lain, buat versi standalone:
  - ganti script ke `https://cdn.jsdelivr.net/npm/highcharts@12.1.2/...` (jangan pakai `code.highcharts.com`)
  - tambahkan blok `:root` berisi nilai token

## Output
Satu halaman HTML (Highcharts xrange) berisi:
- sumbu waktu bersama untuk semua proyek, dengan pemisah antar proyek
- baris fase per zona (zona kritis bergaris tepi merah)
- baris "Zone overlap" kuning dengan label (A3×A4, W×N, dst.)
- baris ◆ milestone (merah = kritis)
- tabel milestone per proyek, catatan temuan, dan baris sumber

Opsional: salinan di folder paket user.

## Lessons Learned

### Do
- Pakai satu halaman dengan sumbu waktu bersama. User lebih suka melihat semua jadwal sekaligus daripada membuka tab per proyek.
- Hitung overlap sebagai irisan rentang zona yang berurutan, lalu tulis periodenya di label dan catatan.
- Sebutkan di catatan kalender kerja vendor (7 hari / Senin–Sabtu) dan risiko material yang tiba setelah zona mulai.
- Kalau ada lebih dari satu proyek, sebutkan juga hubungan antar proyek, misalnya selisih hari antara Cx proyek A dan galian proyek B.

### Don't
- Jangan menampilkan semua aktivitas detail. Level tinggi (zona + 5–7 milestone) sudah cukup.
- Jangan pakai legenda Highcharts default atau palet pelangi. Beri label langsung dan gunakan satu warna sorotan (merah) untuk yang kritis.
- Jangan membuat kunci data yang bisa bentrok. Contoh nyata: kunci `'ST'` untuk Start tertimpa oleh `'S'+'T'` (trench South Area). Pakai kunci yang unik.

### Common Failures
- PDF ekspor MS Project tidak punya teks → baca dari gambar hasil render.
- Error #17 → modul `xrange` belum dimuat.
- Grafik kosong saat dibuka dari Mac → file memakai path `/vendor/`, jadi perlu versi standalone dengan CDN.

### When to Ask the User
- Jika tanggal di gambar tidak terbaca jelas.
- Jika pembagian zona vendor berbeda dengan WBS (mis. 4 area vendor vs 2 zona CPI): tanyakan pemetaannya.
- Apakah perlu versi standalone untuk dibagikan.
