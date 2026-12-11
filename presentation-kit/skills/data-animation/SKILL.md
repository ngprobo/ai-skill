---
name: data-animation
display_name: "Data Animation — Chart Bergerak, Count-up & Infografis Animasi (angka akurat tiap frame)"
description: "Ubah data (CSV, Kingpin, laporan bulanan, dashboard) jadi video/GIF yang angkanya akurat di setiap frame: line/staircase reveal terhadap target, bar chart race (ranking berganti), count-up headline, infografis 3–5 kartu dengan reveal bertingkat, serta panduan presentation video (deck → video bernarasi). Adaptasi iart-ai/data-animation-skills (MIT) untuk Quick: render Python deterministik ke MP4/GIF, tanpa Remotion/Node. Gunakan saat user bilang 'animasikan data ini', 'chart bergerak', 'bar chart race', 'count-up', 'number ticker', 'infografis animasi', 'by the numbers video', 'video dari CSV', 'animated KPI untuk newsletter/LinkedIn', atau 'deck jadi video'."
icon: "📈"
trigger: animasikan data
inputs:
  - name: data
    description: "Data sumber: file CSV/XLSX, angka dari laporan, atau tabel di chat (dengan tanggal as-of dan sumber)"
    type: string
    required: true
  - name: kind
    description: "line (kumulatif vs target), race (ranking per periode), counter (satu angka), infographic (3–5 kartu), atau auto"
    type: string
    default: auto
  - name: format
    description: "16:9 (1280x720), 9:16 (720x1280), 1:1 (1080x1080); mp4 dan/atau gif"
    type: string
    default: "16:9 mp4"
tools: [run_python, run_python_with_write, file_read, file_read_image, open_in_session_tab]
---

## Overview
Aturan inti upstream (`references/upstream__*.md`): **setiap nilai yang tampil dihitung dari frame**, bukan dari timer animasi; nilai di-*ease* (bukan hanya opacity); angka dibulatkan lalu diformat; layout statis dirancang dulu, animasi hanya menentukan kapan elemen muncul. Gaya: **chart adalah filmnya** — latar dan satu warna aksen dari subjek, subjek memenuhi frame, tanpa chrome (step number, progress bar), sedikit kata (~6 per beat). Versi Quick merender dengan Python (`scripts/da_render.py`) langsung ke MP4 (codec mpeg4) + GIF, jadi tidak butuh Remotion/Node.

Pilih bentuk dari *bentuk data*:
| Data | Bentuk | Fungsi |
|---|---|---|
| Kumulatif terhadap target (MW YTD, UOR) | garis/staircase yang tumbuh, garis target, headline count-up | `line_reveal()` |
| Ranking yang berganti per periode (cluster, PM, site) | bar race, pemimpin diberi aksen | `bar_race()` |
| Satu angka utama | count-up besar + label | `counter()` |
| 3–5 KPI | kartu infografis, reveal bertingkat | `infographic()` |
| Deck → video bernarasi | ikuti `references/upstream__presentation-video__SKILL.md`; untuk narasi/rekam pakai skill explainer/recorded-demo | — |

## Workflow

### Step 1: Ambil & periksa data
- **Mode**: `agentic`
- **Tool**: `run_python`, `file_read`
- **Input**: `{{data}}`
- **Output**: tabel bersih (periode, nilai, satuan), tanggal as-of, sumber
- **Validate**: angka cocok dengan sumber resmi (Kingpin/DCCD/laporan); satuan konsisten; NO-DATA tidak diisi tebakan
- **On failure**: sumber tidak jelas → tanya user; jangan menganimasikan angka tanpa sumber

### Step 2: Tentukan bentuk & pesan
- **Mode**: `agentic`
- **Input**: `{{kind}}`, bentuk data
- **Output**: satu kalimat pesan (mis. "Target 18.8 MW terlampaui di Oktober"), bentuk chart, 1–2 anotasi pada momen penting (mis. lonjakan Agustus), warna aksen dari subjek
- **Validate**: satu pesan per video; anotasi berupa fakta dari data

### Step 3: Render
- **Mode**: `deterministic`
- **Tool**: `run_python_with_write`
- **Input**: `exec(open(f"{SKILL_DIR}/scripts/da_render.py").read())` lalu salah satu:
```python
line_reveal(points, "artifacts/x.mp4", title=..., unit=" MW", target=18.8, target_label="annual target", x_labels=[(0,"Feb"),...], annotations=[(6,"Aug: +7.03 MW")])
bar_race([("Jan",{"CGK":3,"SIN":5}), ("Feb",{...})], "artifacts/race.mp4", title=..., unit=" MW")
counter(1287, "artifacts/n.mp4", label="unsafe observations YTD")
infographic([{"value":116.21,"unit":"%","dec":1,"label":"of target"}, ...], "artifacts/cards.mp4", title=...)
```
- **Output**: MP4 (+ `gif=True` untuk GIF)
- **Validate**: frame terakhir menampilkan angka final persis sama dengan sumber
- **On failure**: sandbox kehabisan memori → render sudah streaming; libx264 tidak ada → mpeg4 (default)

### Step 4: Cek still
- **Mode**: `deterministic`
- **Tool**: `run_python_with_write`, `file_read_image`
- **Input**: baca frame tengah & akhir (`imageio.v3.imopen(...).iter()`)
- **Output**: PNG still untuk dicek
- **Validate**: tidak ada teks bertumpuk/terpotong, angka final benar, label terbaca; perbaiki lalu render ulang

### Step 5: Serahkan
- **Mode**: `agentic`
- **Tool**: `open_in_session_tab`
- **Input**: file hasil
- **Output**: link MP4/GIF + baris sumber (mis. "Source: 2026 CPI Capacity Delivery Monthly Report, as of 19 Nov 2026")
- **Validate**: untuk distribusi di luar tim, angka internal (biaya, kapasitas, revenue) hanya dengan persetujuan

## Output
`artifacts/<nama>.mp4` (+ `.gif`, still PNG) dengan angka bersumber.

## Lessons Learned
### Do
- Ease nilai saat count-up; sumbu waktu (bulan/tahun) linear.
- Bulatkan dan format angka (`fmt()`), kotak digit konsisten.
- Ukuran angka disamakan di semua kartu dan disesuaikan ke lebar kartu (sudah di `infographic()`).
- Satu aksen warna untuk pemimpin/angka utama, sisanya abu-abu.
### Don't
- Jangan dashboard generik (angka glowing + bar kecil identik + ruang kosong).
- Jangan step number, progress bar, atau kalimat caption di setiap beat.
- Jangan mempublikasikan angka kapasitas/biaya internal di luar Amazon.
### Common Failures (diuji 2026-12-11 pada data CPI Capacity Delivery Nov 2026)
- Label target menabrak garis data → label di kiri garis target (sudah diperbaiki).
- Angka kartu bertumpuk → ukuran font otomatis dari teks final terpanjang (sudah diperbaiki).
### When to Ask the User
- Sumber dan tanggal as-of bila tidak disebut.
- Audiens (internal/LinkedIn) untuk menentukan angka yang boleh tampil.
