---
name: recordly-demo
display_name: "Recordly Demo — Rekam & Poles Screen Demo (auto-zoom, cursor, frame)"
description: "Siapkan, rekam, dan poles video demo layar dengan Recordly (app desktop open-source, AGPLv3): shot list & script, persiapan layar aman (tanpa data internal), marker zoom, edit timeline (trim, zoom, speed, anotasi, webcam bubble, frame/background), ekspor MP4/GIF, lalu cek kebocoran dan kirim ke folder proyek. Agent menyiapkan rencana dan checklist; Probo yang merekam di app. Gunakan saat user bilang 'rekam layar', 'screen recording', 'demo video cepat', 'pakai Recordly', 'GIF demo', 'walkthrough tool', 'rekam demo prototipe/skill', atau butuh demo singkat tanpa slide (untuk demo dengan slide + narasi pakai recorded-demo-video)."
icon: "🎥"
trigger: rekam demo recordly
inputs:
  - name: subject
    description: "Apa yang didemokan (prototipe, skill Quick, dashboard, tool) dan untuk siapa"
    type: string
    required: true
  - name: length
    description: "Durasi target"
    type: string
    default: "60–120 detik"
  - name: format
    description: "mp4, gif, atau keduanya"
    type: string
    default: mp4
tools: [run_python_on_device, run_python_on_device_with_write, file_read, file_read_image, open_in_session_tab]
---

## Overview
Recordly (github.com/webadderallorg/Recordly) adalah perekam + editor layar desktop: auto-zoom dari aktivitas kursor, cursor polish (smoothing, motion blur, click bounce), webcam bubble, frame bergaya (wallpaper, gradient, padding, shadow), timeline (trim, zoom, speed, anotasi, audio), ekspor MP4/GIF, project `.recordly`. Karena ini app GUI, **agent tidak bisa merekam**; skill ini membagi kerja: agent merencanakan, menyiapkan, dan memeriksa; Probo merekam dan mengedit di app.

Pilih skill: demo layar singkat tanpa slide → **skill ini**; demo dengan plan/script/slide/narasi dan gate review → **recorded-demo-video**; video konsep animasi → skill explainer.

## Workflow

### Step 1: Cek instalasi
- **Mode**: `deterministic`
- **Tool**: `run_python_on_device`
- **Input**: —
- **Output**: status `/Applications/Recordly.app`, versi macOS (butuh ≥ 14 untuk ScreenCaptureKit + audio)
- **Validate**: bila belum terpasang → beri langkah: unduh build macOS dari halaman Releases, pindah ke /Applications, buka; bila diblok Gatekeeper → `xattr -rd com.apple.quarantine /Applications/Recordly.app` (hanya untuk build resmi dari Releases); beri izin Screen Recording + Microphone di System Settings → Privacy & Security
- **On failure**: laptop kantor dengan kebijakan instalasi → minta persetujuan IT dulu; jangan menyarankan bypass

### Step 2: Rencana demo (shot list)
- **Mode**: `agentic`
- **Input**: `{{subject}}`, `{{length}}`
- **Output**: `demo-plan.md`: tujuan 1 kalimat, audiens, 4–7 shot (layar/URL, aksi, kalimat narasi ≤ 15 kata, titik zoom ⌘⌥Z, durasi), pembuka (hasil dulu) dan penutup (next step)
- **Validate**: total ≈ `{{length}}`; setiap shot satu aksi
- **On failure**: subjek belum jelas → In Your Own Words

### Step 3: Persiapan layar aman
- **Mode**: `agentic`
- **Input**: rencana
- **Output**: checklist pra-rekam:
  - data dummy saja; tutup email, Slack, notifikasi (Focus/Do Not Disturb), tab lain
  - tidak ada account ID AWS, ARN, alamat email, nama vendor/customer, nilai kontrak, ID Procore internal di layar
  - resolusi layar/zoom browser tetap; bersihkan desktop
  - pilih **window** (bukan seluruh display) bila memungkinkan
  - mic & system audio sesuai kebutuhan
- **Validate**: user konfirmasi checklist

### Step 4: Rekam (user)
- **Mode**: `agentic`
- **Input**: checklist OK
- **Output**: panduan singkat: Launch → pilih window → set mic/system audio → Record → ikuti shot list → tekan ⌘⌥Z di momen penting → Stop (editor terbuka)
- **Validate**: user melaporkan selesai

### Step 5: Edit di Recordly (user, dipandu)
- **Mode**: `agentic`
- **Input**: rekaman
- **Output**: resep edit: terima/rapikan auto-zoom; trim jeda; speed-up untuk loading; anotasi teks per shot (judul pendek); cursor smoothing + click bounce; frame: padding, rounded corners, shadow, background polos/gradient netral (brand AWS bila untuk internal); webcam bubble opsional; aspect 16:9 (atau 9:16 untuk mobile/reels); simpan `.recordly`
- **Validate**: durasi ≈ target; tidak ada frame berisi data sensitif

### Step 6: Ekspor & cek
- **Mode**: `deterministic` + `agentic`
- **Tool**: `run_python_on_device`, `file_read_image`
- **Input**: file ekspor (`{{format}}`: MP4 kualitas tinggi; GIF ≤ 15 fps, loop, ukuran kecil untuk README/Slack)
- **Output**: ukuran file, durasi; beberapa frame diambil (ffmpeg bila ada) dan diperiksa untuk kebocoran (ID, email, ARN, harga)
- **Validate**: lolos cek → salin ke folder proyek (mis. `quick-plugins/<plugin>/docs/` atau `CPI-Kiro/projects/<proyek>/files/`) dan jalankan Work Documentation
- **On failure**: ada data sensitif → crop/blur di editor atau rekam ulang shot itu

## Output
`demo-plan.md`, file `.recordly`, MP4/GIF yang sudah dicek, dicatat di chat-log proyek.

## Lessons Learned
### Do
- Hasil dulu di 10 detik pertama, lalu cara kerjanya.
- Satu aksi per shot; zoom hanya di momen yang menjelaskan.
- GIF untuk README/Slack, MP4 untuk presentasi/launch.
### Don't
- Jangan merekam data internal asli (Procore, MCM, Kingpin, email) untuk video yang dibagikan di luar tim.
- Jangan membundel atau memodifikasi kode Recordly ke repo ai-skill: lisensinya **GNU AGPLv3** (memakai app gratis; mendistribusikan versi modifikasi wajib membuka source).
- Di Linux kursor asli tidak bisa disembunyikan (bisa muncul ganda) — pakai macOS.
### When to Ask the User
- Audiens dan apakah video akan dibagikan di luar Amazon.
- Pakai webcam/suara atau tanpa suara.
