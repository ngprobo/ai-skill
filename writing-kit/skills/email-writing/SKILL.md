---
name: email-writing
display_name: "Email Writing — Kasus Email Probo (proyek → program → org)"
description: "Tulis, balas, atau perbaiki email kerja Probo dengan pola nyata dari email masuk/keluar: sapaan per audiens, catatan +vis/reduced audience, klausul diam=setuju, MoM, battery limit, weekly update, overdue reminder, minta input hari ini, approval/deviasi, laporan bigger scope (regional/monthly goals), launch announcement, perubahan organisasi, promosi, welcome/farewell, rekognisi, forward dengan konteks, perencanaan tahunan OP1/OP2 (kalender, intake, submission, hasil approval, deferral, budget transfer, goal tahun depan), dan menanggapi atasan/director/vendor. Gunakan saat user bilang 'draft email', 'tulis email', 'balas email', 'reply ke', 'email ke Lucas/Alexia/Ade/vendor', 'launch announcement', 'announce', 'org announcement', 'welcome email', 'farewell', 'laporan bulanan ke leadership', 'monthly goals email', 'rekognisi tim', 'forward ini', 'email OP1', 'OP2', 'operating plan', 'intake CIPP', 'goal 2027', 'deferral project', 'budget transfer', atau 'perbaiki email saya'."
icon: "📧"
trigger: draft email
inputs:
  - name: request
    description: "Apa yang mau ditulis/dibalas: tujuan, penerima, bahan (catatan, angka, email yang mau dibalas)"
    type: string
    required: true
tools: [file_read, run_python_on_device]
depends-on: [3f8b98dd158b4b0994e93cbfaa8a468e]
---

## Overview
Skill khusus email, terpisah dari Technical Writing. Pola diambil dari 118 email terkirim + 150 email masuk Probo (Nov–Des 2026) dan email pemimpin yang patut ditiru: Lucas Stewart (Director DCCD APJC), Alexia Chen (CPI APJC Manager), Steven Zhu (manager sebelumnya), serta launch announcement lintas DCCD. Dirancang untuk tumbuh: dari email proyek hari ini sampai laporan dan pengumuman level program/region.

## Referensi (baca sesuai kebutuhan)
| File | Isi | Kapan dibaca |
|---|---|---|
| `references/01-audience-map.md` | Audiens → panjang, detail, sapaan, header Dist/+vis | Selalu |
| `references/02-case-types.md` | 33 tipe kasus: A operasional (11) · B lintas tim (6) · C kepemimpinan/org (10) · D menanggapi (6) | Selalu — pilih satu tipe |
| `references/03-bigger-scope-report.md` | Laporan program/regional/monthly goals | Tipe C2, atau laporan ke leadership |
| `references/04-launch-announcement.md` | Launch tool/proses/program | Tipe C1 |
| `references/05-feedback-and-pitfalls.md` | Ekspektasi manager + kesalahan yang sering muncul | Selalu, saat cek akhir |
| `references/06-op-planning.md` | 9 tipe email OP1/OP2 (E1–E9) + siklus OP + glosarium | Email apa pun tentang perencanaan tahunan, CIPP, budget, goal tahun depan |

## Gaya inti email
1. **Ask di depan** — kalimat 1–2 menyatakan apa yang dibutuhkan dari siapa, kapan.
2. **Satu email, satu tujuan** — topik lain = email lain.
3. **Tanggal absolut + zona** — `Fri, 12 Dec 2026, 17:00 WIB`; tidak \"tomorrow\".
4. **Follow-up SMART** — aksi · `@owner` · tanggal.
5. **Spesifik & berangka** — site code baku (`CGK062`), angka dengan sumber, link Procore/dashboard.
6. **Naik level = kurangi detail** — makin senior pembaca, makin banyak \"so what\", detail ke lampiran.
7. **Gaya Probo dipertahankan** — sapaan per audiens, `+X for vis` / `Reduced audience`, klausul diam = setuju (dengan tanggal), `BR, Probo`.
8. **Bahasa** — Inggris untuk email kerja; Bahasa Indonesia bila thread vendor memakai Indonesia. Penjelasan ke Probo di chat tetap Bahasa Indonesia.

## Workflow

### Step 1: Pahami permintaan
- **Mode**: `agentic`
- **Input**: `{{request}}` (+ email yang dibalas bila ada — baca thread-nya)
- **Output**: Tujuan, penerima, audiens level, tipe kasus (A1–D6, atau E1–E9 untuk OP)
- **Validate**: Penerima & ask jelas
- **On failure**: Ambigu atau berisiko tinggi (director, org-wide, legal) → muat In Your Own Words dulu

### Step 2: Baca referensi
- **Mode**: `deterministic`
- **Tool**: `file_read`
- **Input**: `references/01`, `02`, `05` + `03`/`04` bila tipe C1/C2 + `06` bila OP1/OP2
- **Output**: Struktur tipe kasus + register audiens
- **Validate**: Struktur dipilih

### Step 3: Tulis draf
- **Mode**: `agentic`
- **Input**: Bahan + struktur
- **Output**: Subject + header distribusi (bila perlu) + badan + penutup
- **Validate**: Mengikuti struktur tipe; bahan kosong ditulis `[TBD: …]`
- **On failure**: Angka tidak ada → jangan karang; tandai TBD

### Step 4: Cek sebelum diserahkan
- **Mode**: `agentic`
- **Input**: Draf
- **Output**: Checklist PASS/FAIL:
  - [ ] Ask/tujuan di 2 kalimat pertama
  - [ ] Setiap aksi punya @owner + tanggal absolut + zona
  - [ ] Panjang sesuai audiens
  - [ ] Ejaan & grammar dicek (lihat daftar typo berulang)
  - [ ] Tanggal valid di kalender
  - [ ] Subject = isi, site code baku
  - [ ] Yellow/Red punya path to green (untuk laporan)
  - [ ] Tidak ada info sensitif ke audiens yang salah (harga vendor lain, data personal, feedback kinerja)
- **Validate**: Semua PASS atau dijelaskan

### Step 5: Serahkan sebagai draf
- **Mode**: `agentic`
- **Input**: Draf terverifikasi
- **Output**: Teks paste-ready di chat; sebutkan tipe kasus yang dipakai dan 1–2 perbaikan utama vs kebiasaan lama
- **Validate**: Tidak dikirim, tidak membuat draft di Outlook tanpa persetujuan eksplisit

## Output
Draf email (subject + body) siap tempel + checklist + catatan tipe kasus.

## Lessons Learned
### Do
- Untuk email ke Director/org: tiru pola Lucas — framing tujuan org, headline angka, apresiasi bernama, penutup bernilai.
- Untuk pengumuman orang (penunjukan, welcome, farewell, promosi): pencapaian spesifik berangka, bukan pujian umum.
- Untuk launch: BLUF, get started dalam langkah, security/governance, apa yang tidak berubah, kredit, next.
- Untuk balasan ke manager: jawab pertanyaannya di kalimat pertama.

### Don't
- Jangan menjanjikan delivery untuk proyek yang belum masuk daftar OP yang disetujui; tulis "pending OP approval".
- Jangan memakai \"we will get back to you\" tanpa tanggal.
- Jangan reply-all panjang untuk apresiasi; singkat dan kredit tim.
- Jangan memasukkan isi feedback kinerja/coaching ke email ke pihak lain.
- Jangan emoji berlebihan; maksimal satu di subject launch.

### Common Failures
- Email update panjang tanpa baris ask → tambahkan `Support needed:`.
- Typo berulang (lihat referensi 05) → selalu cek ejaan.

### When to Ask the User
- Penerima/distribusi untuk email org-wide atau ke Director.
- Angka kunci yang tidak ada di bahan.
- Nada untuk situasi sensitif (eskalasi ke vendor kedua kalinya, menanggapi coaching, perpisahan).