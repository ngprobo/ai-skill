---
name: explainer-video-hyperframes
display_name: "Explainer Video Motion / Illustrated — HyperFrames ~60 detik (philipkang-io)"
description: "Buat video explainer ~60 detik (1080p 16:9 atau 9:16) dengan narasi Kokoro lokal, caption per kata, BGM + SFX, gaya Motion Graphics (gelap, kinetic typography, data/chart, Architecture Flow diagram) atau Illustrated (sketchbook kertas), dirender di HyperFrames. Jalan di Mac (Node 22 + ffmpeg), tanpa API key. Diadaptasi dari github.com/philipkang-io/explainer-video. Gunakan saat user bilang 'motion explainer', 'explainer 60 detik', 'video explainer singkat', 'motion graphics video', 'video arsitektur/demo flow', 'reels/shorts explainer 9:16', atau '/explainer-video'. Untuk video panjang bergaya HTML-virtual-clock pakai explainer-video (mped); untuk rekaman demo suara sendiri pakai recorded-demo-video."
icon: "⚡"
trigger: buat motion explainer
inputs:
  - name: topic
    description: "Topik, artikel, URL, atau codebase sumber"
    type: string
    required: true
  - name: style
    description: "motion (default) atau illustrated"
    type: string
    default: motion
  - name: aspect
    description: "16:9 (default) atau 9:16"
    type: string
    default: "16:9"
  - name: slug
    description: "Nama folder proyek video (kebab-case)"
    type: string
    required: false
tools: [file_read, file_write, run_python, file_read_image, open_in_session_tab, run_python_on_device_with_write]
---

## Overview
Membuat video explainer singkat (~60 detik, maksimal 75 detik) yang deterministik di **HyperFrames** (GSAP timeline). Urutannya: brief, script 6 beat, audio dulu (sebagai satu-satunya clock), komposisi HTML, QA (contact sheet), lalu render final.

**Sumber lokal:** `~/Downloads/explainer-video-motion/skills/explainer-video/` (disebut `<SKILL_DIR>`), berisi `SKILL.md`, `reference.md` (spine 6 beat, 7 shot archetype, aturan HyperFrames, rubrik QA), `scripts/` (setup.sh, audio.mjs, sfx.mjs, qa.mjs, render.mjs), dan `templates/` (motion.html, illustrated.html/.js, captions.js, brand.example.json). **Baca `reference.md` dan template pilihan sebelum menulis.** Sumber asal: https://github.com/philipkang-io/explainer-video (MIT). Aset demo mp4 berukuran besar tidak ikut disalin.

**Pembagian kerja:** Quick menulis `script.md`, `audio_request.json`, dan `index.html`, lalu memeriksa contact sheet. Sandbox Quick tidak bisa menjalankan node, ffmpeg, atau hyperframes, jadi user yang menjalankan perintah `node ...` di Terminal Mac. Jangan mengklaim sudah merender. Suaranya AI (Kokoro), jadi skill ini tidak cocok untuk venue yang melarang suara AI. Untuk venue seperti itu, pakai recorded-demo-video.

Proyek ditempatkan di `~/Downloads/explainer-video-motion/videos/{{slug}}/`.

## Workflow

### Step 1: Brief & setup
- **Mode**: `agentic`
- **Input**: {{topic}}, {{style}}, {{aspect}}
- **Output**: Gaya terkonfirmasi dan environment siap
- **Validate**: User menjalankan `bash <SKILL_DIR>/scripts/setup.sh` sampai muncul "Environment ready". Jika gaya belum disebut, tanyakan Motion atau Illustrated dengan decision card.
- **On failure**: Berikan perintah install: `brew install node ffmpeg`, `npx --yes hyperframes --version`, lalu `python3 -m venv .venv && .venv/bin/pip install kokoro-onnx soundfile` (dijalankan dari root repo).

### Step 2: Script (gate: user setuju)
- **Mode**: `agentic`
- **Tool**: `file_write`
- **Input**: sumber {{topic}}, `reference.md` §1
- **Output**: `videos/{{slug}}/script.md` dan `audio_request.json` (6 item `{id: b01..b06, text, bgm?}`)
- **Validate**: 140–160 kata yang diucapkan (maksimal 185). Beat: Hook, Problem, Core Idea, Walkthrough, Payoff, Takeaway. Pakai satu contoh konkret yang sama dari b02 sampai b05. Klausa pendek (8–14 kata). Setiap beat punya hero visual yang diberi nama. Setiap fakta atau angka diverifikasi ke sumber. Lakukan audit avoid-ai-writing jika tersedia.
- **On failure**: Revisi sebelum masuk ke tahap audio.

### Step 3: Audio + SFX (oleh user)
- **Mode**: `agentic`
- **Input**: audio_request.json
- **Output**: `audio_meta.json`, `sfx_manifest.json`, `word_timings.js`, `captions.srt`
- **Validate**: Keempat file ada. Perintahnya:
  ```bash
  cd ~/Downloads/explainer-video-motion
  node skills/explainer-video/scripts/audio.mjs --request videos/{{slug}}/audio_request.json --out-dir videos/{{slug}} --provider kokoro --voice af_heart --bgm auto --intro-offset 2.6 --outro-pad 3.4
  node skills/explainer-video/scripts/sfx.mjs --out-dir videos/{{slug}} --mode {{style}}
  ```

### Step 4: Komposisi `index.html`
- **Mode**: `agentic`
- **Tool**: `file_read`, `file_write`
- **Input**: template {{style}}, `captions.js`, `audio_meta.json`, `sfx_manifest.json`
- **Output**: `videos/{{slug}}/index.html` (beserta captions.js, dan illustrated.js jika gaya illustrated)
- **Validate**: Susunannya: intro slate (0–2,6 detik), 6 beat dengan offset +2,6 detik sesuai audio_meta, lalu outro card (+3,0–3,5 detik). Patuhi aturan HyperFrames:
  - Satu timeline yang di-pause, `window.__timelines["main"]`, tanpa `Math.random` atau `Date.now`.
  - Pakai `gsap.fromTo` dan jangan mencampur CSS transform dengan tween.
  - Elemen SVG memakai `svgOrigin`.
  - Beri gap 0,01 detik antar `.clip` di track yang sama.
  - Setiap elemen audio punya id unik dan `data-track-index` sendiri, tanpa atribut crossorigin. Volume BGM 0.14.
  - Grafik berada di atas y=860 (16:9) atau y=1400 (9:16).

  Untuk gaya Motion, jangan mengulang archetype shot yang sama berturut-turut. Untuk demo end-to-end, pakai Architecture Flow. User menjalankan `npx hyperframes lint` sampai 0 error.

### Step 5: QA
- **Mode**: `agentic`
- **Tool**: `file_read_image`
- **Input**: hasil `node skills/explainer-video/scripts/qa.mjs --project videos/{{slug}} --draft`
- **Output**: Daftar perbaikan
- **Validate**: Baca `work/contact-sheet.png` (bisa dibaca karena ada di Downloads). Cek: hero visual mengisi 60–85% frame dan berubah tiap 2–3 detik; tidak ada label yang terpotong, bertumpuk, atau lebih kecil dari 28px; caption tidak menabrak diagram; layout tiap beat beragam; ada intro dan outro. Tidak ada freeze lebih dari 3 detik.
- **On failure**: Perbaiki index.html lalu jalankan QA ulang.

### Step 6: Render final (oleh user)
- **Mode**: `agentic`
- **Input**: index.html yang sudah lolos QA
- **Output**: `videos/{{slug}}/renders/video.mp4`, `captions.srt`, dan `work/contact-sheet.png`
- **Validate**: User menjalankan `node skills/explainer-video/scripts/render.mjs --project videos/{{slug}} --quality delivery`, menonton hasilnya, lalu menyetujui. Buka mp4 di tab.

## Output
MP4 1080p berdurasi sekitar 60 detik dengan narasi, caption per kata, BGM, dan SFX, ditambah file SRT dan contact sheet.

## Lessons Learned
### Do
- Buat audio terlebih dulu. Seluruh timing HTML mengikuti `audio_meta.json`.
- Pertahankan satu contoh konkret yang sama dari awal sampai akhir.

### Don't
- Jangan membuat video yang terasa seperti slideshow statis.
- Jangan mengarang angka.
- Jangan menulis file proyek di root repo.

### Common Failures
- Error lint karena konflik transform atau gap clip. Perbaiki sesuai aturan §4 di `reference.md`.
- Kokoro tidak ditemukan. Buat venv di root repo.

### When to Ask the User
- Gaya (motion atau illustrated), aspect ratio, brand.json, dan izin suara AI.
- Persetujuan script dan video final.
