---
name: explainer-video-html-tts
display_name: "Explainer Video — Animasi HTML + Narasi TTS Lokal (eisbaw/mped-skills)"
description: "Buat video explainer animasi bernarasi 1080p dengan cara HTML: manuscript → suara TTS lokal (Kokoro) → scene HTML seekable (virtual clock) → mp4. Diadaptasi dari github.com/eisbaw/mped-skills/skills/explainer-video. Gunakan saat user bilang 'buat explainer video', 'video animasi konsep X', 'turn X into a narrated video', 'animate this concept', 'video penjelasan dengan narasi AI', atau butuh video explainer (bukan rekaman demo layar — untuk itu pakai recorded-demo-video)."
icon: "🎞️"
trigger: buat explainer video
inputs:
  - name: topic
    description: "Topik/konsep yang dijelaskan"
    type: string
    required: true
  - name: audience
    description: "Penonton dan tujuan video"
    type: string
    required: false
  - name: duration_min
    description: "Durasi target (menit)"
    type: number
    default: 3
  - name: theme
    description: "light (default) atau dark"
    type: string
    default: light
tools: [run_python, file_write, file_read, file_get_page_raster, file_read_image, open_in_session_tab, run_python_on_device_with_write]
---

## Overview
Membuat video explainer animasi dengan narasi suara AI lokal (Kokoro-82M, offline). Satu sumber kebenaran adalah `script/script.json`, yang memuat urutan scene, narasi, dan visual. Setiap scene adalah halaman HTML yang merupakan **fungsi murni dari `?t=<ms>`**. Frame diambil secara deterministik lalu digabung dengan narasi.

**Batasan penting:**
- Pipeline asli butuh **Nix di x86_64-linux**. Mac (termasuk Apple Silicon) tidak bisa menjalankannya langsung, jadi butuh Linux VM/cloud desktop x86_64. Quick juga tidak bisa menjalankan Nix, Chromium, atau ffmpeg di sandbox-nya.
- Pembagian kerja: Quick menulis manuscript dan scene HTML serta memeriksa visualnya. User menjalankan perintah `just ...` di mesin Linux.
- Suaranya AI. Jangan dipakai untuk venue yang melarang suara AI. Untuk kasus itu, pakai skill **recorded-demo-video** (mode guided).

**Sumber lokal (baca langsung, jangan dikarang):** `~/Downloads/mped-skills/skills/explainer-video/` — `SKILL.md`, `bootstrap.sh`, `scaffold/` (flake.nix, Justfile, `shared/clock.js`, `tracks/html/scenes/common.js`, `tracks/html/templates/scene.html`, `script/script.json`, `themes/`). Baca `common.js` dan `scene.html` sebelum menulis scene. Asal: https://github.com/eisbaw/mped-skills. Di mesin Linux, salin folder ini atau clone repo-nya.

## Workflow

### Step 0: Setup (oleh user, di Linux x86_64)
- **Mode**: `agentic`
- **Input**: mesin Linux dengan Nix
- **Output**: folder proyek video
- **Validate**: `just check` lolos
- **On failure**: Jika user hanya punya Mac, jelaskan bahwa perlu VM Linux x86_64. Perintahnya:
  ```bash
  cd mped-skills/skills/explainer-video   # salinan dari ~/Downloads/mped-skills, atau git clone https://github.com/eisbaw/mped-skills
  bash bootstrap.sh ~/my-video && cd ~/my-video
  nix develop path:. --command just check
  nix develop path:. --command just fetch-kokoro
  nix develop path:. --command just theme {{theme}}   # hanya jika dark
  ```

### Step 1: Manuscript (gate: user setuju)
- **Mode**: `agentic`
- **Tool**: `file_write`
- **Input**: {{topic}}, {{audience}}, {{duration_min}}
- **Output**: `script/script.json`, berisi `meta` (title, voice `af_heart`, fps, resolution [1920,1080]) dan `scenes[]` dengan field `{id: "s<n>_slug", title, seconds, narration, tts_text?, visual}`
- **Validate**: Narasi sekitar 2,5 kata/detik dengan 15–25 detik per scene, dan total sekitar {{duration_min}} menit. `visual` berisi storyboard per beat. Gunakan `tts_text` hanya untuk ejaan pelafalan. Audit dengan avoid-ai-writing jika tersedia.
- **On failure**: Revisi bersama user sebelum lanjut, karena manuscript menentukan seluruh pipeline.

### Step 2: Suara (oleh user) + audisi (gate)
- **Mode**: `agentic`
- **Input**: manuscript yang dibekukan
- **Output**: `out/audio/<id>.wav/.dur/.tts.json`
- **Validate**: User menjalankan `just audio` lalu `just audition` dan **menyetujui pelafalan dan tempo secara eksplisit**. Panjang scene diambil dari `shared/scene_len.sh <id>` (durasi narasi + 0,8 detik), bukan dari tebakan `seconds`.
- **On failure**: Ubah `tts_text`, lalu jalankan `just audio <id>` dan audisi ulang.

### Step 3: Scene HTML
- **Mode**: `agentic`
- **Tool**: `file_write`, `file_read_image`
- **Input**: field `visual` tiap scene dan `tracks/html/templates/scene.html`
- **Output**: `tracks/html/scenes/<id>.html`
- **Validate**: Dua tag pertama di `<head>` adalah `../../../shared/brand.css` lalu `../../../shared/clock.js`, diikuti `common.css` dan `common.js`. Pakai `<div class="stage">` 1920×1080 dengan posisi px. Semua mutasi yang bergantung pada T ada di dalam `window.render()` yang idempoten, lalu panggil `window.render()` sekali. **Jangan pakai** `Date.now`, `setInterval`, atau `requestAnimationFrame` untuk state animasi. Pakai helper `enter`, `pop`, `fadeIn/Out`, `showWin`, `pulse`, `draw`, `typeCmd`, `revealLines`, `caretOn`, dan variabel tema (`--accent`, `--panel`, `--ink`).
- **On failure**: User menjalankan screenshot di t=0/8000/16000 serta `just verify-html <id>`, lalu mengirim PNG-nya. Agent memeriksa overlap, anchor wire, elemen di luar layar, dan beat yang meleset, lalu memperbaikinya.

### Step 4: Render + gabung (oleh user)
- **Mode**: `agentic`
- **Input**: scene final
- **Output**: `out/html.mp4`
- **Validate**: Jalankan `just html`, lalu `just review` (agent membaca `out/review/contact-sheet.png`), `just assemble`, dan `just validate`. User menonton seluruh video lalu menyetujuinya.
- **On failure**: Setelah ada perubahan visual, jalankan ulang `just html <ids>` sebelum review dan assemble. Render satu video dalam satu waktu.

## Output
`out/html.mp4` 1080p dengan narasi, beserta `script/script.json` dan scene HTML yang bisa dirender ulang secara deterministik.

## Lessons Learned
### Do
- Bekukan manuscript sebelum membuat suara, dan buat suara sebelum membuat scene.
- Gunakan loop screenshot per beat saat membangun scene.
- Jika anchor wire (`M x y`) bergeser karena panel dipindah, perbaiki anchor-nya.

### Don't
- Jangan memakai `white-space: pre` untuk alignment terminal. Pakai span atau margin.
- Jangan mengklaim sudah merender. Quick hanya menyiapkan file dan perintahnya.
- Jangan memakai skill ini untuk venue yang melarang suara AI.

### Common Failures
- Receipt audio basi (teks atau voice berubah) membuat render dan assemble ditolak. Jalankan ulang `just audio`.
- Mac atau ARM tidak didukung, sehingga butuh Linux x86_64.

### When to Ask the User
- Izin suara AI, tema, durasi, dan voice selain `af_heart`.
- Persetujuan manuscript, audisi, dan final cut.
