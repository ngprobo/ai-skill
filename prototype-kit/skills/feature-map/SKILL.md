---
name: feature-map
display_name: "Feature Map — Peta Fitur Prototipe HTML"
description: "Buat, perbarui, atau pakai FEATURE_MAP.md untuk prototipe HTML single-file buatan user (Flash Merek, DiakonLine, ASSIST, dll.) supaya agent (Quick maupun Kiro/Claude Code) tahu persis di mana setiap fitur, layar, fungsi render, state, dan alur navigasinya, lalu mengedit bagian yang benar tanpa tersesat. Gunakan saat user bilang 'buat feature map', 'petakan fitur', 'agent tersesat di UI', 'update feature map', sebelum mengedit prototipe yang besar atau asing, sebelum handoff ke Kiro/Claude Code, atau setelah perubahan struktur layar."
icon: "🗺️"
trigger: buat feature map
inputs:
  - name: prototype_path
    description: "Path file HTML prototipe yang dipetakan (mis. artifacts/flash_merek/index.html atau ~/Downloads/ai_ml_learning/{proyek}/index.html)"
    type: path
    required: true
  - name: project
    description: "Nama proyek (folder di agent_files), mis. flash_merek"
    type: string
    required: true
  - name: mode
    description: "buat (peta baru), perbarui (setelah perubahan), atau pakai (baca peta sebelum mengedit)"
    type: string
    default: buat
tools: [file_read, ripgrep, run_python, file_write, file_edit, file_copy, open_in_session_tab, file_read_image]
---

## Overview
Prototipe single-file bisa mencapai ribuan baris. Agent mudah salah mengedit layar, misalnya mengubah versi mobile padahal yang dimaksud versi web, menamai fungsi yang bentrok, atau lupa bahwa satu fitur muncul di dua tempat. Skill ini membuat `agent_files/{{project}}/FEATURE_MAP.md`, yaitu peta yang menghubungkan apa yang dilihat user (layar, tombol, alur) dengan apa yang ada di kode (fungsi render, state, handler). Peta yang sama dipakai Quick dan dibawa ke Kiro/Claude Code sebagai konteks.

## Workflow

### Step 1: Baca prototipe dan inventaris kode
- **Mode**: `agentic`
- **Tool**: `run_python`, `ripgrep`
- **Input**: `{{prototype_path}}`
- **Output**: Inventaris mentah: daftar fungsi (nama + nomor baris), registry view (objek pemetaan nama layar ke fungsi untuk mobile dan web), objek state global beserta key-nya, konstanta data (daftar pertanyaan, tarif, mock data), breakpoint CSS, dan semua pemanggilan navigasi (contoh: go('nama_layar'))
- **Validate**: Setiap nama layar di registry punya fungsi; setiap target navigasi ada di registry
- **On failure**: Kalau tidak ada registry yang jelas, petakan berdasarkan fungsi yang mengembalikan HTML layar dan catat "arsitektur tanpa router"
Kenapa: peta harus berasal dari kode, bukan dari ingatan percakapan. Kode adalah sumber kebenaran, dan ingatan sering tertinggal satu versi.

### Step 2: Susun peta fitur dari sudut pandang pengguna
- **Mode**: `agentic`
- **Input**: Inventaris Step 1 + ringkasan produk (dari handoff proyek bila ada)
- **Output**: Untuk setiap fitur:
  - **Nama fitur** (bahasa user) dan **tipe pengguna** (individu / konsultan / admin)
  - **Cara sampai** (rute klik dari halaman pembuka), contoh: Landing → tile Asesmen → Mulai → 6 pertanyaan → Hasil
  - **Layar & fungsi**: nama layar, fungsi mobile, fungsi web (kalau terpisah), nomor baris
  - **State yang dibaca/ditulis**: key state (contoh: S.asm.a, S.f.docs.ttd)
  - **Aturan bisnis** yang tertanam (contoh: logo tidak mengurangi skor, siap bila skor ≥80%)
  - **Data mock / simulasi** yang dipakai
  - **Jebakan** (contoh: fitur ada di dua view, nama fungsi yang dihindari, data tersimpan di localStorage)
- **Validate**: Semua layar di registry muncul minimal di satu fitur; tidak ada fitur tanpa fungsi
- **On failure**: Fitur yang tidak bisa dijangkau dari UI ditandai "yatim" (orphan) dan dilaporkan ke user

### Step 3: Tambahkan peta navigasi dan panduan edit
- **Mode**: `agentic`
- **Input**: Hasil Step 2
- **Output**: Bagian tambahan di peta:
  - **Diagram alur teks** (layar → layar) untuk setiap tipe pengguna
  - **Tabel "mau mengubah X → edit di sini"** (contoh: harga paket → fungsi pricing dan fungsi fee; headline → fungsi welcome mobile dan web)
  - **Konvensi kode** proyek: pola dispatch klik berbasis indeks, urutan z-index, breakpoint mobile/web, nama yang dilarang (top, name, status, parent, open, close)
  - **Cara cepat menguji** setiap alur (contoh: OTP demo 123456, klik urutan tertentu)
- **Validate**: Setiap entri tabel "edit di sini" menunjuk fungsi yang benar-benar ada

### Step 4: Tulis atau perbarui FEATURE_MAP.md
- **Mode**: `deterministic`
- **Tool**: `file_write` (buat) atau `file_edit` (perbarui)
- **Input**: Hasil Step 2–3, `{{mode}}`
- **Output**: `agent_files/{{project}}/FEATURE_MAP.md` dengan header: versi prototipe, tanggal, path sumber, dan jumlah baris file. Untuk mode perbarui, sertakan bagian **Changelog peta** berisi apa yang berubah dari versi sebelumnya.
- **Validate**: File tersimpan; versi di header cocok dengan snapshot prototipe terakhir
- **On failure**: Kalau penulisan ke agent_files gagal, simpan ke artifacts/{{project}}/FEATURE_MAP.md dan beri tahu user
Untuk Kiro/Claude Code: salin juga ke folder repo lokal proyek, di samping index.html, supaya ikut terbaca coding agent. Jangan push ke repo publik bila peta memuat data sensitif.

### Step 5: Mode "pakai", yaitu baca peta sebelum mengedit
- **Mode**: `agentic`
- **Tool**: `file_read`
- **Input**: Permintaan edit user + FEATURE_MAP.md
- **Output**: Sebelum menyentuh kode, sebutkan ke user: fitur yang terdampak, fungsi dan baris yang akan diedit (mobile dan/atau web), state yang tersentuh, dan risiko jebakan
- **Validate**: Cocokkan nomor baris di peta dengan kode saat ini. Kalau bergeser jauh atau fungsinya hilang, jalankan mode perbarui dulu.
- **On failure**: Kalau peta sudah usang, katakan ke user dan perbarui peta sebelum mengedit
Kenapa: menyebut lokasi edit di depan membuat salah sasaran ketahuan sebelum kode berubah, sama dengan prinsip skill In Your Own Words.

### Step 6: Jaga peta tetap hidup
- **Mode**: `agentic`
- **Input**: Setiap selesai iterasi prototipe
- **Output**: Peta diperbarui (Step 1–4 secara inkremental) sebelum snapshot versi berikutnya; handoff proyek merujuk ke peta
- **Validate**: Versi di header peta sama dengan versi prototipe
- **On failure**: Tandai di handoff: "FEATURE_MAP tertinggal dari v{N}"

## Output
- `agent_files/{{project}}/FEATURE_MAP.md`, berisi header versi, daftar fitur per tipe pengguna, alur navigasi, tabel "mau mengubah X → edit di sini", konvensi kode, cara uji cepat, dan changelog peta
- Salinan opsional di folder repo lokal untuk Kiro/Claude Code
- Ringkasan ke user: jumlah fitur, layar, fitur yatim, dan jebakan yang ditemukan

## Lessons Learned

### Do
- Turunkan peta dari kode (registry view, state, fungsi), bukan dari ingatan.
- Pisahkan dengan jelas versi mobile dan web untuk setiap fitur. Di Flash Merek, satu fitur bisa punya tiga fungsi: mobile, web, dan pembungkus mode fokus.
- Catat aturan bisnis yang tertanam di kode, karena paling sering terlupa saat mengedit.
- Sertakan nomor baris, tapi anggap itu petunjuk. Nama fungsi adalah jangkar yang lebih stabil.
- Rujuk peta dari handoff dan dari prompt kickoff Kiro/Claude Code.

### Don't
- Jangan menyalin isi kode ke dalam peta; cukup nama, lokasi, dan fungsinya.
- Jangan menaruh tag HTML mentah di peta atau skill; tulis dalam bahasa biasa.
- Jangan biarkan peta tertinggal versi; peta usang lebih berbahaya daripada tanpa peta.

### Common Failures
- **Fitur ganda tidak terpetakan**: edit hanya di view mobile, padahal web punya fungsi sendiri. Kolom "fungsi web" wajib diisi atau ditulis "sama dengan mobile".
- **Navigasi ke layar yang tidak ada**: hasilnya layar fallback. Step 1 harus melaporkan target navigasi yang tidak ada di registry.
- **Nomor baris bergeser** setelah patch besar: cari ulang berdasarkan nama fungsi.

### When to Ask the User
- Nama fitur yang lebih tepat menurut bahasa bisnis user.
- Fitur yatim: dihapus atau dihubungkan ke navigasi?
- Apakah peta boleh ikut di-push ke repo publik.
