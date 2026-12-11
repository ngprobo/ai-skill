---
name: book-illustration
display_name: "Book Illustration — Ilustrasi Buku Konsisten dari Naskah (Quick edition, tanpa biaya API)"
description: "Ubah naskah buku (.docx/.pdf/.md) yang berisi penanda 'Illustration:' / 'Ilustrasi:' menjadi set ilustrasi dengan gaya terkunci dan karakter konsisten: parse brief, character bible, prompt terkunci + seed tetap, generate via image generation Quick, nilai 5 kriteria, ulang maks 2x, upscale, transparan opsional, proof sheet, manifest yang bisa dilanjutkan. Diadaptasi dari ayushnagvanshi101098-ship-it/book-illustration-engine (MIT) tanpa FAL/Gemini/Anthropic API berbayar. Gunakan saat user bilang 'ilustrasikan buku saya', 'ilustrasi naskah', 'ilustrasi buku anak', 'karakter konsisten di semua halaman', 'ilustrasi untuk Gear Up / buku karier', atau melampirkan naskah dengan penanda ilustrasi."
icon: "📚"
trigger: ilustrasikan buku
inputs:
  - name: manuscript
    description: "Path naskah .docx/.pdf/.md/.txt dengan baris 'Illustration: …' atau 'Ilustrasi: …'"
    type: path
    required: true
  - name: style
    description: "Gaya tetap (mis. 'soft watercolor children's storybook, warm light, cream paper') — dipakai di setiap prompt"
    type: string
    required: true
  - name: characters
    description: "Karakter berulang + deskripsi visual tetap (identity lock), mis. {'Fox': 'slender red fox, white-tipped tail, green neckerchief'}"
    type: string
tools: [run_python, run_python_with_write, file_read, file_read_image, open_in_session_tab]
depends-on: [image_generation]
---

## Overview
Masalah yang diselesaikan: satu ilustrasi AI bagus itu mudah, 30 ilustrasi yang konsisten itu sulit, karena gaya dan karakter bergeser antar scene. Engine asli mengunci gaya dengan gambar referensi (Nano Banana Pro edit-mode), mengunci karakter dengan LoRA FLUX per karakter (FAL), menilai dengan Claude Vision, dan memberi batas biaya; **semuanya API berbayar** (± $1,70–8,50 per buku). Edisi Quick mengganti itu dengan **image generation bawaan Quick (Stability di Bedrock, tanpa biaya tambahan ke user)** dan mengunci konsistensi lewat **character bible + style string + seed tetap + negative prompt** yang identik di setiap scene; penilaian dilakukan agent melihat gambar.

| Engine asli (berbayar) | Quick edition |
|---|---|
| Style ref image → edit-mode | Style string tetap + seed tetap (Quick tidak bisa edit/restyle gambar) |
| LoRA per karakter (FAL, ~$2) | Character bible: deskripsi visual identik di setiap prompt |
| Claude Vision auto-judge | Agent menilai 5 kriteria via `file_read_image` |
| FAL ESRGAN 4K | Upscale Lanczos (bukan super-resolution) |
| FAL birefnet | `remove_background` Quick |
| Budget cap | Tidak ada biaya API; batas = jumlah scene per sesi |

Batasan jujur: konsistensi karakter lebih lemah dari LoRA untuk karakter yang rumit; tidak bisa memakai gambar referensi gaya; tidak ada orang fotorealistis (stylized OK); upscale tidak menambah detail.

## Workflow

### Step 1: Parse & briefs
- **Mode**: `deterministic`
- **Tool**: `run_python_with_write`
- **Input**: `{{manuscript}}`
- **Output**: daftar brief (id, baris, teks, konteks 3 baris sebelumnya, jenis hero/icon_grid/xref)
```python
exec(open(f"{SKILL_DIR}/scripts/bie_quick.py").read())
briefs = extract_briefs(parse_manuscript(path))
```
- **Validate**: jumlah penanda = jumlah brief; tunjukkan ringkasan ke user
- **On failure**: tidak ada penanda → minta user menandai, atau usulkan titik ilustrasi per bab

### Step 2: Character bible & style lock
- **Mode**: `agentic`
- **Input**: briefs, `{{style}}`, `{{characters}}`
- **Output**: `init_book(W, title, style, characters, seed=…)` → `bible.json`; karakter berulang terdeteksi dari nama di brief
- **Validate**: setiap karakter berulang punya deskripsi visual konkret (warna, bentuk, aksesori khas) — itulah pengunci identitas
- **On failure**: user tidak memberi deskripsi → usulkan, minta konfirmasi

### Step 3: Plan (checkpoint)
- **Mode**: `deterministic` + `agentic`
- **Tool**: `run_python_with_write`
- **Input**: `plan(W, briefs)` → `manifest.json`
- **Output**: tabel scene → prompt (≤ 512 karakter), karakter, seed; icon grid / cross-reference ditandai skipped
- **Validate**: **user setuju sebelum generate**
- **On failure**: prompt > 512 → ringkas konteks

### Step 4: Generate & judge
- **Mode**: `agentic`
- **Tool**: skill `image_generation` (`generate_image`, prompt dari manifest, `negative_prompt` dari bible, `seed` tetap), `file_read_image`
- **Input**: `todo(W)`
- **Output**: gambar per scene; nilai 1–5 untuk style match, subject coverage, character identity, composition, technical (tanpa tangan/kaki ganjil, tanpa teks); `record(W, sid, judge=..., status=...)`
- **Validate**: lulus bila semua ≥ 4; bila gagal ulang maks 2x dengan prompt diperjelas (pertahankan bible & seed); tetap gagal → `status="flagged"`
- **On failure**: content filter → ubah frasa (jangan ulang persis)

### Step 5: Finish
- **Mode**: `deterministic`
- **Tool**: `run_python_with_write`, `remove_background` (opsional)
- **Input**: scene lulus
- **Output**: `finish(W, sid, src, scale_to=2048 atau 4096, transparent_src=…)` → `final/ILxx.png`; `proof_sheet(W)`
- **Validate**: manifest status done; resumable (`todo()` hanya yang belum)

### Step 6: Laporkan
- **Mode**: `agentic`
- **Tool**: `open_in_session_tab`
- **Input**: manifest + proof sheet
- **Output**: jumlah scene done/flagged/skipped, nilai, catatan konsistensi, link folder `final/`
- **Validate**: Work Documentation untuk proyek buku

## Output
`artifacts/book_<slug>/` → `bible.json`, `manifest.json`, `final/IL01.png…`, `proof_sheet.png`.

## Lessons Learned
### Do
- Satu aksesori khas per karakter (syal, topi, warna) menaikkan konsistensi lebih dari deskripsi panjang.
- Seed dan style string jangan diubah antar scene; yang berubah hanya aksi/komposisi.
- Uji 2 scene dulu sebelum seluruh buku.
### Don't
- Jangan memasukkan teks ke gambar (judul/dialog ditambahkan saat layout).
- Jangan mengklaim upscale = 4K detail; itu resize.
- Jangan memakai karakter berhak cipta/merek pihak lain.
### Common Failures (diuji 2026-12-11, Aesop "Fox and the Grapes", 2 scene)
- Ekor/kaki terpotong di tepi pada pose dinamis → tambahkan "full body in frame, centred" lalu ulang.
- Brief tanpa nama karakter tidak memicu bible → sebut nama karakter di brief atau konteks.
### When to Ask the User
- Gaya dan deskripsi karakter sebelum generate.
- Persetujuan plan (jumlah scene) sebelum generate massal.
- Untuk konsistensi tingkat produksi (cetak komersial): pertimbangkan engine asli dengan API berbayar.
