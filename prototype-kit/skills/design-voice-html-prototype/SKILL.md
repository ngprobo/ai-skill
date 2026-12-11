---
name: design-voice-html-prototype
display_name: "Design Voice → Interactive HTML Prototype"
description: "Pilih design voice dari Design Voices Library lalu bangun prototipe HTML interaktif single-file (mobile-first + layout web terpisah) untuk ide bisnis/app baru. Gunakan setiap kali user bilang 'buat prototipe html interaktif', 'prototipe app untuk bisnis X', 'mockup web app', 'pilih design voice', 'bikin prototype mobile-first', atau ingin memvisualkan alur produk sebelum dibangun — termasuk iterasi v2, v3, dst. dari prototipe yang sudah ada."
icon: "🎨"
trigger: buat prototipe html interaktif
inputs:
  - name: business_idea
    description: "Ide bisnis/app: masalah yang diselesaikan, tipe pengguna (end-user vs operator/admin), fitur pembeda, model harga"
    type: string
    required: true
  - name: references
    description: "Referensi desain: URL pesaing/inspirasi, screenshot (Mobbin, app lain), warna/brand, atau nama voice yang diinginkan"
    type: string
    required: false
tools: [file_read_pdf, ripgrep, file_write, open_in_session_tab, file_edit, run_javascript, run_python, file_copy, run_python_on_device_with_write, fdfind, folder_list, file_move, run_python_with_write, file_read_image, url_fetch]
---

## Overview
Mengubah ide bisnis `{{business_idea}}` menjadi prototipe HTML interaktif yang punya selera desain (bukan AI slop). Alurnya: klarifikasi → pilih satu design voice dari `agent_files/design_voices/` → bangun single-file `index.html` (mobile-first, lalu layout web terpisah) → review dengan CRITIQUE → iterasi berbasis screenshot user → siap di-push ke GitHub Pages. Seluruh komunikasi dalam Bahasa Indonesia.

## Workflow

### Step 1: Klarifikasi sebelum membangun
- **Mode**: `agentic`
- **Input**: `{{business_idea}}`, `{{references}}`
- **Output**: Ringkasan pemahaman + 3–5 pertanyaan terbuka dalam satu pesan (pakai decision cards, maks. 3 pertanyaan per grup)
- **Validate**: User menjawab/menyetujui: (a) tipe pengguna & alur utama, (b) satu aksi utama di halaman pembuka (focal point), (c) model harga, (d) data apa yang boleh disimulasikan
- **On failure**: Usulkan default yang masuk akal dan minta konfirmasi singkat
Kenapa: di Flash Merek, alur yang benar (asesmen → cek kelas → ajukan) baru muncul setelah user menjelaskan; menebak di depan memakan 2–3 iterasi. Situs internal Amazon / berlogin (Pippin, Mobbin, LinkedIn) tidak bisa dibuka — minta screenshot, jangan menebak.

### Step 2: Pilih design voice
- **Mode**: `agentic`
- **Tool**: `file_read`
- **Input**: `agent_files/design_voices/README.md` (registry + quick picker), screenshot referensi dari `{{references}}` (baca dengan `file_read_image`)
- **Output**: 2–3 kandidat voice dengan alasan (cocok untuk tipe produk & audiens), lalu satu voice terpilih oleh user
- **Validate**: User memilih satu voice; spec `voices/NN_slug.md` voice itu dibaca penuh
- **On failure**: Jika referensi user tidak cocok dengan voice mana pun, ekstrak tokennya (warna, radius, tipografi) dari screenshot dan catat sebagai "voice kustom" berbasis voice terdekat
Kenapa: satu voice yang ditegakkan konsisten mencegah gaya campur-aduk (masalah v6 Flash Merek: welcome hitam-putih tebal vs. halaman dalam biru Pippin). Voice di rejected set (vibrant/neon generasional) jangan diusulkan kecuali diminta.

### Step 3: Snapshot sebelum menyentuh file
- **Mode**: `deterministic`
- **Tool**: `file_copy`
- **Input**: File prototipe yang ada (jika iterasi)
- **Output**: Salinan di `agent_files/{proyek}/v{N}_{deskripsi}_{tanggal}/`
- **Validate**: File salinan ada
- **On failure**: Jika copy folder gagal karena metadata, copy per file
Kenapa: preferensi eksplisit user — rollback selalu tersedia, dan versi bisa dibawa ke Kiro/Claude Code + Impeccable.

### Step 4: Bangun prototipe mobile-first
- **Mode**: `agentic`
- **Tool**: `file_write`
- **Input**: Keputusan Step 1, spec voice Step 2, `ANTI_SLOP.md`
- **Output**: `artifacts/{proyek}/index.html` — single-file HTML+CSS+JS tanpa dependency, data mock
- **Validate**: Cek sintaks dengan `run_python` (keseimbangan kurung kurawal, kurung biasa, dan jumlah tanda kutip di blok skrip); semua layar bisa dijangkau
- **On failure**: Perbaiki error JS yang dilaporkan, lalu buka ulang
Pola yang terbukti:
- **Halaman pembuka**: satu pesan + satu CTA dominan; hook gratis (asesmen/skor) di depan, lalu sodorkan aksi berbayar saat user "siap". Jangan tampilkan daftar proses internal.
- **Onboarding/form**: satu pertanyaan per layar, progress bar, draf auto-save, footer CTA tetap.
- **Login individu ringan**: nama + email + OTP (demo 123456).
- **Halaman dalam**: fokus pada tugas inti + tabel dengan empty state.
- **Dispatch klik berbasis indeks**: fungsi `act(fn)` menyimpan aksi ke array global dan mengembalikan pemanggil `doA(i)`; ekspos `window.doA`. Jangan sisipkan data ber-kutip di atribut klik.
- **Render setelah DOM siap** (event DOMContentLoaded) dan bungkus render dengan try/catch.
- **z-index**: toast 700 > auth 600 > sheet/dropdown 500 > modal 450 > nav 300.

### Step 5: Bangun layout web terpisah
- **Mode**: `agentic`
- **Tool**: `file_edit`
- **Input**: Prototipe mobile dari Step 4
- **Output**: View web terpisah (≥1000px) di file yang sama: sidebar/top-nav, grid multi-kolom, panel ringkasan, form 2–3 kolom; form filling dalam mode fokus (latar blur)
- **Validate**: Mobile (<1000px) tidak berubah; tampilan berganti saat resize
- **On failure**: Fallback ke view mobile untuk layar yang belum punya versi web
Kenapa: "mobile ditarik lebar + sidebar" dinilai user "jelek sekali". Web perlu komposisi sendiri, bukan sekadar media query.

### Step 6: Review terhadap CRITIQUE dan tampilkan
- **Mode**: `agentic`
- **Tool**: `open_in_session_tab`
- **Input**: `agent_files/design_voices/CRITIQUE.md`, prototipe
- **Output**: Prototipe dibuka di tab + skor PASS/WEAK/FAIL per dimensi yang bisa dinilai dari kode + daftar jujur apa yang belum dites di browser
- **Validate**: Tidak ada error runtime yang dilaporkan viewer
- **On failure**: Jika viewer melaporkan error (mis. "Error line N"), cari penyebab nyata (contoh: nama fungsi bentrok dengan global browser) sebelum menambal
Agent tidak bisa melihat hasil render. Selalu minta screenshot user untuk bagian visual, dan sebutkan dugaan titik lemah (mis. hero sintetis) supaya user bisa mengonfirmasi.

### Step 7: Iterasi berbasis masukan
- **Mode**: `agentic`
- **Input**: Masukan + screenshot user
- **Output**: Versi baru (kembali ke Step 3, snapshot dulu)
- **Validate**: Setiap masukan user dipetakan ke perubahan spesifik; perubahan yang tidak diminta disebutkan
- **On failure**: Jika user bilang "masih kurang suka" tanpa detail, jangan langsung membangun ulang — ajukan 2–3 hipotesis spesifik + minta screenshot/tandai bagian, atau tawarkan polish di Kiro/Claude Code + Impeccable

### Step 8: Siapkan publikasi GitHub (opsional)
- **Mode**: `agentic`
- **Tool**: `run_python_on_device_with_write`, `file_copy`
- **Input**: Prototipe final
- **Output**: Folder repo lokal `~/Downloads/ai_ml_learning/{proyek}/` berisi index.html, README.md, .gitignore + perintah git siap-salin + langkah GitHub Pages (Settings → Pages → branch main / root)
- **Validate**: File ada di folder lokal
- **On failure**: Git di sandbox sering gagal (Xcode CLT) — berikan perintah untuk dijalankan user di Terminal

## Intelligent UI Cards (opsional, untuk prototipe yang punya asisten/agen)
Diadaptasi dari ide "Intelligent UI" om-hui: asisten membalas dengan **kartu yang bisa diklik, diisi, dan diseret**, tidak hanya dengan teks. Pakai pola ini kalau prototipe punya chat/asisten/cockpit, misalnya ASSIST, Flash Merek ("cek merek"), atau scorecard. Detail dan kode: `references/intelligent-ui-cards.md`.
- **Satu skema kartu**: `{type, title, data, actions}`. Renderer `renderCard(card)` dipilih per `type`, jadi asisten simulasi cukup mengembalikan JSON.
- **6 tipe inti**: `timeline` (milestone bisa diseret), `form` (isi + validasi, lalu kirim balik sebagai pesan), `compare` (2–4 opsi side by side, pilih satu), `estimate` (rincian biaya dengan slider asumsi, total live), `checklist` (centang dan progres), `approve` (Setujui / Ubah / Tolak sebelum aksi keluar).
- **Aksi kartu = pesan baru** ke thread (`{action, card_id, payload}`), sehingga riwayat percakapan tetap satu sumber kebenaran.
- **Status agen** di header: Working / Needs you / Done. Kartu `approve` otomatis memberi status Needs you.
- **Aturan**: dispatch berbasis indeks (`_actions[idx]`), tanpa data asli, semua angka berlabel "simulasi", dan aksi keluar (kirim email, tulis Procore) selalu lewat kartu `approve` (draft-not-send).
- **Kapan tidak dipakai**: landing page atau alur form biasa tanpa asisten.

## Output
- index.html single-file interaktif (mobile + web), dibuka di tab session, dengan link qw-file://
- Snapshot versi di `agent_files/{proyek}/v{N}_.../`
- Ringkasan per versi: apa yang berubah, apa yang belum dites, decision card langkah berikut
- (Opsional) folder repo + perintah push + URL GitHub Pages ngprobo.github.io/{repo}
- (Opsional) `_HANDOFF_current.md` di `agent_files/{proyek}/` untuk lanjut di chat baru

## Lessons Learned

### Do
- Klarifikasi dulu, dan minta screenshot untuk referensi berlogin/internal.
- Tegakkan satu voice di seluruh layar; baca spec voice-nya penuh sebelum menulis CSS.
- Buat halaman pembuka yang "tempting, delicate, clear": hero kuat (foto asli lebih baik dari gradasi sintetis), headline tebal, pilihan berupa tile, CTA besar.
- Saat form filling, buat focal point jelas dan latar blur.
- Sebutkan semua data simulasi (OTP, pembayaran, API pemerintah) dan angka yang belum diverifikasi (tarif, biaya).
- Snapshot sebelum setiap perubahan; tawarkan handoff ke chat baru ketika chat sudah panjang atau topik bercabang.

### Don't
- Jangan namai fungsi JS dengan nama global browser (top, name, status, parent, close, open). Fungsi bernama top pernah membuat semua layar gagal render.
- Jangan membuat versi web dengan menarik layout mobile.
- Jangan menyatakan "sudah diperbaiki" atau "berhasil" tanpa bukti; katakan apa yang belum dites.
- Jangan push data sales/pribadi ke repo publik — pakai repo privat terpisah.
- Jangan scrape situs berlogin; situs pemerintah sering memakai anti-bot (Imperva) sehingga hasilnya parsial.

### Common Failures
- **Viewer melaporkan "Error (line N)"** tanpa detail: periksa bentrok nama global, akses DOM sebelum dimuat, dan elemen null saat toast/getElementById.
- **Tombol tidak berfungsi**: hampir selalu masalah escaping kutip di atribut klik — pakai dispatch berbasis indeks.
- **Patch string-replace gagal** karena teks target tidak cocok persis (baris baru): cari dulu konteks asli, lalu ganti dengan pencocokan yang lebih pendek.
- **Copy ke Agent Files gagal** karena metadata folder: copy per file.

### When to Ask the User
- Pilihan voice final dan focal point halaman pembuka.
- Harga, paket, dan angka bisnis apa pun yang tampil di UI.
- Saat user tidak puas tanpa alasan spesifik.
- Sebelum push ke GitHub atau menaruh data apa pun di repo publik.
- Apakah prototipe berikutnya lanjut di chat ini atau di chat baru (handoff).