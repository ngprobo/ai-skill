---
name: generative-illustration
display_name: "Generative Illustration — Ilustrasi AI + Animasi Kode (motion poem, visual metaphor)"
description: "Buat ilustrasi bergerak yang konseptual (motion poem, visual metaphor, ambient brand art / 动态平面): AI membuat elemen-elemen kecil terpisah, kode menyusun dan menganimasikannya frame-akurat, ekspor MP4/GIF. Adaptasi iart-ai/generative-illustration-skills (MIT) untuk Quick: aset dari image generation Quick atau gambar sendiri (tanpa API key), render Python deterministik. Gunakan saat user bilang 'animasi ilustrasi', 'ilustrasi bergerak', 'motion poem', 'visual metaphor', 'generative motion', 'animated illustration', 'buat visual bergerak untuk LinkedIn/presentasi', atau ingin menggabungkan gambar AI dengan gerak kode. Bukan untuk grafik data, teks kinetik saja, atau explainer naratif (pakai skill explainer/blueprint)."
icon: "🌸"
trigger: animasi ilustrasi
inputs:
  - name: concept
    description: "Satu ide/metafora yang ingin disampaikan (mis. 'hal kecil yang menggandakan diri', 'safety observation yang menyebar ke semua cluster')"
    type: string
    required: true
  - name: seconds
    description: "Durasi"
    type: string
    default: "6–10 detik"
  - name: format
    description: "16:9 (1280x720), 9:16 (720x1280), atau 1:1 (1080x1080)"
    type: string
    default: "16:9"
tools: [run_python, run_python_with_write, file_read, file_read_image, open_in_session_tab]
depends-on: [image_generation]
---

## Overview
Satu aturan yang mencegah 90% kegagalan (dari upstream): **jangan menganimasikan satu ilustrasi AI besar.** Model gambar menghasilkan satu tumpukan piksel/path tanpa grup, jadi tidak bisa di-rig. Buat **banyak elemen kecil yang berdiri sendiri** (satu file per elemen, latar polos), lalu kode menggerakkan setiap elemen secara utuh: struktur ada *di antara* aset, bukan di dalam satu gambar. Detail craft upstream ada di `references/upstream-*.md` (SKILL, asset-pipeline, craft, render-harness).

**Perbedaan dengan upstream (supaya jalan di Quick):**
| Upstream | Quick |
|---|---|
| OpenRouter API key (Recraft vector, Gemini image, Lyria music) | Skill **image_generation** Quick untuk aset (ilustrasi stylized; tanpa orang fotorealistis), atau gambar milik user; musik opsional dari file user |
| Node + Playwright + ffmpeg seek harness | `scripts/gi_render.py`: Python/Pillow, setiap nilai = f(t), grain seeded, streaming ke MP4 (codec `mpeg4`) + GIF |
| SVG Recraft → hapus path latar | PNG → `load_sprite(strip_white=True)` (atau background removal dari image_generation) |

## Workflow

### Step 1: Konsep
- **Mode**: `agentic`
- **Input**: `{{concept}}`
- **Output**: satu metafora, 2–4 elemen, satu "gerak utama" yang diturunkan dari ide (menggandakan, membanjiri, terbelah, menyebar, mengunci), teks penutup ≤ 6 kata
- **Validate**: jangan default ke perangkat yang sama untuk ide berbeda (mis. selalu "tumbuh dari tanah"); restraint — satu ide per karya
- **On failure**: ide kabur → In Your Own Words

### Step 2: Buat aset terpisah
- **Mode**: `agentic`
- **Tool**: skill `image_generation` (atau file user)
- **Input**: daftar elemen
- **Output**: satu gambar per elemen: subjek spesifik dan berkarakter, "single isolated element, plain solid white background, flat vector illustration, no text"
- **Validate**: tidak ada teks di gambar (semua teks ditulis di kode); tidak ada orang fotorealistis / tokoh nyata; elemen bisa dipotong bersih
- **On failure**: hasil generik → perjelas subjek (nama bunga/benda spesifik, warna, bentuk)

### Step 3: Potong jadi sprite
- **Mode**: `deterministic`
- **Tool**: `run_python_with_write`
- **Input**: PNG aset
- **Output**: sprite RGBA transparan (`load_sprite(path, strip_white=True, max_side=600)`) atau background removal dari image_generation
- **Validate**: cek visual 1 sprite di atas latar gelap

### Step 4: Kode gerak
- **Mode**: `agentic`
- **Tool**: `run_python_with_write`
- **Input**: `exec(open(f"{SKILL_DIR}/scripts/gi_render.py").read())`; fungsi `scene(t, canvas)` memakai `place()` (anchor di titik pivot gerak: bottom untuk tumbuh, center untuk putar), `text()`, `ease()`, `seeded(i)`
- **Output**: `still(scene, t, "artifacts/x_tN.png")` di 3–4 titik waktu untuk review
- **Validate**: semua nilai fungsi murni dari t (tanpa random tak ber-seed); gerak idle halus `sin(t)`; masuk sesuai makna, bukan refleks "grow"; ritme: diam → aksi → jeda → teks

### Step 5: Render
- **Mode**: `deterministic`
- **Tool**: `run_python_with_write`, `open_in_session_tab`
- **Input**: `render_video(scene, "artifacts/<nama>.mp4", seconds=…, size=(1280,720), gif=True)`
- **Output**: MP4 (+ GIF opsional untuk Slack/README)
- **Validate**: dimensi genap; durasi sesuai; buka dan periksa still
- **On failure**: memori sandbox penuh → render streaming (default) atau kecilkan ukuran; libx264 tidak tersedia di sandbox → pakai mpeg4 (default), re-encode di Mac bila perlu ukuran kecil

### Step 6: Serahkan
- **Mode**: `agentic`
- **Input**: file hasil
- **Output**: link file + 1 kalimat konsep; opsional musik (file user) digabung di Mac dengan ffmpeg
- **Validate**: Work Documentation dijalankan bila untuk proyek

## Output
`artifacts/<nama>.mp4` (+ `.gif`, still PNG), sprite di `artifacts/<nama>_assets/`.

## Lessons Learned
### Do
- Banyak elemen kecil > satu gambar besar.
- Teks selalu di kode, bukan di gambar AI.
- Uji dengan still di beberapa t sebelum render penuh.
### Don't
- Jangan menggunakan logo/merek pihak lain atau orang nyata dalam aset.
- Jangan membuat semua elemen bergoyang tanpa alasan (uncanny).
- Jangan menyimpan semua frame di memori (sandbox bisa kehabisan memori) — pakai streaming.
### Common Failures (diuji 2026-12-11)
- `libx264` gagal di sandbox Quick → `mpeg4` berhasil (contoh 7 detik 1280x720 ≈ 420 KB).
- Grain overflow uint8 → hitung di int16 lalu clip (sudah di harness).
### When to Ask the User
- Gaya visual (flat vector, watercolor, monoline) dan palet.
- Untuk audiens mana (LinkedIn, presentasi internal, Slack).
