---
name: technical-writing
display_name: "Technical Writing — 14 Format Dokumen Kerja (Amazon way)"
description: "Tulis atau re-create dokumen kerja Probo dengan format baku dari template di folder Downloads: GSU, WSU, email stakeholder, email RFP/vendor, eskalasi, SOW, MOP/SOP, narrative/decision memo, PRFAQ, one-pager/flash/project update, MBR/QBR/lessons learned, bulletin/newsletter, laporan lapangan (daily/weekly/site walk), proposal klien/BAST. Gunakan saat user bilang 'tulis GSU', 'goal update', 'tulis WSU', 'weekly status', 'draft email', 'email RFP', 'undang vendor', 'eskalasi', 'buat SOW', 'scope of work', 'buat MOP', 'SOP', 'narrative', 'decision memo', '6-pager', 'PRFAQ', 'one pager', 'flash', 'project update', 'MBR', 'QBR', 'lessons learned', 'bulletin', 'newsletter', 'daily report', 'weekly report', 'site walk', 'proposal klien', 'BAST', atau 're-create dokumen ini'. Bukan untuk MoM (pakai Minutes of Meeting Writer)."
icon: "✍️"
trigger: tulis dokumen
inputs:
  - name: format
    description: "Jenis dokumen (keyword dari tabel router) — boleh kosong, agent menebak dari permintaan"
    type: string
    required: false
  - name: content
    description: "Bahan mentah: catatan, data, angka, file referensi, atau dokumen lama yang mau di-re-create"
    type: string
    required: true
tools: [run_python_on_device, file_read_docx, file_read_pdf, file_read, run_python_with_write, open_in_session_tab]
depends-on: [3f8b98dd158b4b0994e93cbfaa8a468e]
---

## Overview
Satu skill induk untuk semua tulisan kerja. Aturan gaya ada di SATU tempat (bagian Gaya Inti di bawah); struktur tiap dokumen ada di `formats/<nama>.md`. Setiap format menunjuk template asli di `~/Downloads/` — baca template itu bila perlu struktur persis (mis. SOW, MOP). Menambah format = tambah satu file di `formats/` + satu baris router.

## Router (keyword → format)
| Keyword | File format | Template sumber utama |
|---|---|---|
| GSU, goal update, Kingpin update, path to green | `formats/01-gsu.md` | Goal Status Updates SOP and Guidelines.docx; Kingpin/analysis/GSU *.md |
| WSU, weekly status, CPIWSU | `formats/02-wsu.md` | CPI Weekly Status Update (CPIWSU) Template Revision.docx; MCP/reference/wsu-templates.md |
| draft email, balas email, announcement, launch, org announcement | → skill **Email Writing** (utama). `formats/03-email.md` + `15-email-casebook.md` hanya cadangan | Aza How to write communication email.docx; Sent Items Probo Nov–Des 2026 |
| email RFP, undang vendor, successful/unsuccessful bidder | `formats/04-rfp-email.md` | RFP Email Guidance Templates.docx |
| eskalasi, escalation, decision needed | `formats/05-escalation.md` | Aza escalation template.docx |
| SOW, scope of work | `formats/06-sow.md` | SOW Template/ (Construct Only, Design, Design-Build ANZ) |
| MOP, method of procedure, SOP | `formats/07-mop-sop.md` | CPI Method Of Procedure Template .docx; A2Z/SOP_Template.docx |
| narrative, decision memo, 6-pager | `formats/08-narrative.md` | A2Z/Narrative_Template.docx; Decision_Memo_Hydrant_Narrative.docx |
| PRFAQ | `formats/09-prfaq.md` | A2Z/PRFAQ_*.docx |
| one pager, flash, project update | `formats/10-onepager-flash.md` | Kingpin 2026 One Pager v3; A2Z/Flash_Template; template_projectupdate |
| MBR, QBR, lessons learned | `formats/11-mbr-qbr-ll.md` | A2Z/MBR_Template, QBR_Template, Lessons_Learned_Template |
| bulletin, newsletter | `formats/12-bulletin-newsletter.md` | CPI Safety Kingpin Bulletin Aug 2026; Monthly project newsletter.docx |
| daily report, weekly report, site walk | `formats/13-field-report.md` | Daily_Report_Formatted.docx; Format weekly meeting.docx; Site walk Update.pdf |
| proposal klien, BAST, berita acara | `formats/14-proposal-bast.md` | Proposal Writing/*.docx; Berita Acara/BAST_*.pdf |
| MoM, notulen | → skill **Minutes of Meeting Writer (CPI)** | — |

## Gaya Inti (berlaku untuk semua format — A2Z Write the Amazon Way)
1. **Ringkas** — tujuan di 1–2 kalimat pertama; buang filler ("basically", "actually", "pada dasarnya"); ganti hidden verb ("carry out a review of" → "review").
2. **Spesifik** — sebut siapa (nama/alias/tim), kapan (DD-MMM-YYYY), berapa (angka + satuan + sumber). Hapus weasel words ("significantly", "cukup besar").
3. **Kalimat aktif** — pelaku di depan ("CPI menutup 10 audit", bukan "10 audit telah ditutup").
4. **Kata sederhana, kalimat pendek** — satu ide per kalimat, ±20 kata maksimum.
5. **Untuk pembaca** — tulis apa yang pembaca perlu putuskan/lakukan; dokumen harus bisa dibaca tanpa penulis menjelaskan.
6. **Angka bersumber** — setiap angka punya sumber + tanggal tarik; data kosong ditulis `[TBD]`/NO-DATA, jangan ditebak.
7. **Bahasa** — ikuti bahasa format/pembaca (Kingpin, email APJC, SOW, MOP = Inggris; klien IP/BAST = Indonesia). Balasan chat ke Probo tetap Bahasa Indonesia.

## Workflow

### Step 1: Tentukan format
- **Mode**: `agentic`
- **Input**: `{{format}}`, `{{content}}`
- **Output**: Satu file format dari router
- **Validate**: Keyword cocok; kalau dua format mungkin (mis. "update" = WSU atau flash) → tanya satu kali
- **On failure**: Permintaan panjang/ambigu → muat In Your Own Words dulu

### Step 2: Baca format + template sumber
- **Mode**: `deterministic`
- **Tool**: `file_read`, `file_read_docx`, `file_read_pdf`
- **Input**: `formats/<nama>.md` dari skill ini (untuk email apa pun, baca juga `formats/15-email-casebook.md` dan pilih tipe kasus 1–14); template asli di `~/Downloads/` bila butuh struktur persis atau user minta "re-create"
- **Output**: Struktur bagian + aturan wajib
- **Validate**: Semua bagian wajib terdaftar
- **On failure**: Template tidak ditemukan → pakai struktur di file format, sebutkan ke user

### Step 3: Isi dari bahan
- **Mode**: `agentic`
- **Input**: `{{content}}` + struktur
- **Output**: Draf lengkap
- **Validate**: Tidak ada angka tanpa sumber; tidak ada placeholder tersisa kecuali `[TBD]` yang disengaja
- **On failure**: Bahan kurang → tulis `[TBD: apa yang dibutuhkan]`, daftar di akhir

### Step 4: Cek gaya (verify before trust)
- **Mode**: `agentic`
- **Input**: Draf
- **Output**: Checklist PASS/FAIL: (1) tujuan di awal, (2) tanpa filler/weasel, (3) kalimat aktif, (4) angka bersumber + tanggal, (5) panjang sesuai batas format, (6) aturan khusus format terpenuhi
- **Validate**: Semua PASS, atau FAIL dijelaskan
- **On failure**: Perbaiki, cek ulang

### Step 5: Serahkan
- **Mode**: `agentic`
- **Tool**: `run_python_with_write`, `open_in_session_tab`
- **Input**: Draf terverifikasi
- **Output**: Teks paste-ready di chat (GSU, WSU, email, eskalasi) ATAU file .docx di `artifacts/` (SOW, MOP, narrative, one-pager, laporan) — ikuti gaya template asli
- **Validate**: Tidak ada yang dikirim/ditulis ke Procore/Kingpin/email tanpa approval (draft-not-send)

## Output
Draf dokumen dalam format baku + checklist gaya + daftar `[TBD]`.

## Lessons Learned
### Do
- Mulai dari template asli bila user bilang "re-create" — struktur dan urutan bagian harus sama.
- GSU dan WSU: ikuti template kalimat persis; ini yang dibaca leadership dan diekspor sistem.
- Email: pertahankan gaya Probo (sapaan per audiens, `+X for vis` / `Reduced audience`, klausul diam = setuju, `BR, Probo`).
- Satu angka, satu sumber — sama dengan dashboard resmi (mis. DCCD untuk UOR).

### Don't
- Jangan emoji di dokumen formal (SOW, MOP, narrative, GSU, eskalasi). Newsletter boleh secukupnya.
- Jangan menyalin teks instruksi template ("How to use this template", highlight oranye) ke hasil.
- Jangan memakai skill ini untuk MoM.

### Common Failures
- Email: typo, tanggal relatif ("Friday this week"), ask tanpa tanggal, tanggal tidak valid ("31 June") — lihat casebook bagian D.
- GSU terlalu panjang → batas 5–6 kalimat, hanya bulan berjalan.
- "Update" ambigu → WSU (Procore mingguan) vs flash (email program) vs project update (tim).

### When to Ask the User
- Pembaca/penerima tidak jelas.
- Angka kunci tidak ada di bahan.
- Sebelum mengirim atau menempel ke sistem resmi.