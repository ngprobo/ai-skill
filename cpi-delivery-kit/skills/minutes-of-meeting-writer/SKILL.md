---
name: minutes-of-meeting-writer
display_name: "Minutes of Meeting Writer (CPI)"
description: "Menulis Minutes of Meeting (MoM .docx) dan body email MoM untuk meeting proyek CPI, seperti bid clarification, battery limit, kick-off, atau progress. Inputnya bisa catatan tangan, foto/whiteboard, Amazon Meetings summary, atau transkrip. Jika ada SOW, kontrak, spec, BOQ, atau drawing, skill ini juga membandingkan pernyataan lawan diskusi dengan referensi tersebut dan menandai gap atau deviasi. Gunakan setiap kali user bilang 'buat minutes of meeting', 'buat MoM', 'rapikan catatan meeting', 'notulen', 'MoM dari Amazon summary', 'bandingkan jawaban vendor dengan SOW', atau melampirkan catatan meeting untuk diformalkan."
icon: "📝"
trigger: buat minutes of meeting
inputs:
  - name: meeting_notes
    description: "Sumber isi meeting: catatan tangan user (teks atau foto), Amazon Meetings summary, transkrip, atau poin brain dump. Bisa lebih dari satu."
    type: string
    required: true
  - name: references
    description: "Dokumen acuan untuk pembanding, misalnya SOW, kontrak, spec, BOQ/bid template, drawing, manpower plan, atau proposal vendor. Opsional. Jika kosong, MoM dibuat hanya dari catatan."
    type: string
    required: false
  - name: mom_template
    description: "MoM sebelumnya atau template yang formatnya ingin diikuti. Jika kosong, pakai format standar CPI di bawah."
    type: path
    required: false
tools: [file_read_docx, run_python_with_write, open_in_session_tab]
depends-on: [3f8b98dd158b4b0994e93cbfaa8a468e]
---

## Overview
Skill ini mengubah catatan meeting yang belum rapi menjadi MoM formal (.docx) dan body email MoM yang siap dikirim, dengan pembagian tanggung jawab antar pihak yang tegas. Jika ada dokumen referensi (SOW, kontrak, spec), skill ini juga mengecek apakah jawaban atau komitmen lawan diskusi sesuai dengan referensi, lalu menandai gap, deviasi, atau scope yang hilang. Tujuan utamanya: tidak ada asumsi diam-diam. Semua tafsiran dikonfirmasi ke user sebelum masuk dokumen resmi.

## Workflow

### Step 1: Serap semua input
- **Mode**: `agentic`
- **Tool**: `file_read_docx` (plus pembaca PDF, gambar, atau Excel yang tersedia)
- **Input**: `{{meeting_notes}}`, `{{references}}`, `{{mom_template}}`
- **Output**: Catatan internal berisi poin per pihak, angka/kuantitas, keputusan, pertanyaan terbuka, dan rujukan dokumen
- **Validate**: Setiap lampiran sudah dibaca, termasuk gambar mark-up. Jika ada yang tidak terbaca, sebutkan.
- **On failure**: Untuk foto catatan tangan yang tidak terbaca, kutip bagian yang ragu dan minta konfirmasi. Jangan menebak angka.
Kenapa: MoM menjadi rekam jejak kontraktual. Satu angka atau nama valve yang salah bisa memicu klaim di kemudian hari.

### Step 2: Bandingkan dengan referensi (jika ada `{{references}}`)
- **Mode**: `agentic`
- **Input**: Catatan Step 1 dan `{{references}}`
- **Output**: Tabel gap internal berisi kolom: item, isi referensi (dokumen + halaman/sheet), yang disampaikan lawan diskusi, status (Sesuai / Deviasi / Tidak tercakup / Perlu konfirmasi)
- **Validate**: Setiap klaim lawan diskusi yang menyangkut kuantitas, spesifikasi material, metode, lead time, atau eksklusi sudah dicocokkan ke minimal satu referensi
- **On failure**: Jika referensi tidak memuat item tersebut, tulis "tidak ditemukan di referensi". Jangan diisi sendiri.
Kenapa: nilai MoM bid clarification terletak pada gap yang tertangkap, seperti scope yang tidak dipricing, eksklusi tersembunyi, atau perbedaan kuantitas dari take-off.

### Step 3: Klarifikasi intent (In Your Own Words)
- **Mode**: `agentic`
- **Input**: Hasil Step 1–2
- **Output**: Pesan berbahasa Indonesia dengan isi: Intinya → Yang saya tangkap (per pihak) → Asumsi saya → Yang belum jelas (maksimal 3, masing-masing dengan 2 tafsiran) → Gap vs referensi → Di luar scope. Ditutup dengan decision card.
- **Validate**: User mengonfirmasi atau mengoreksi. Jangan menulis file di turn ini.
- **On failure**: Ulangi hanya bagian yang dikoreksi.
Fokus pertanyaan pada titik interface: siapa yang **menyediakan** material, siapa yang **memasang/menarik**, siapa yang **commissioning**, dan apakah sebuah item masih **usulan** atau sudah **keputusan**. Di area inilah salah tangkap paling sering terjadi.

### Step 4: Susun MoM .docx
- **Mode**: `agentic`
- **Tool**: `run_python_with_write` (python-docx)
- **Input**: Keputusan terkunci dari Step 3 dan format `{{mom_template}}` (jika ada)
- **Output**: `artifacts/MoM_<topik>_<proyek>.docx` dengan struktur standar:
  1. Judul, subjudul proyek, dan status DRAFT
  2. Meeting Information: project, FBN, jenis meeting, tanggal/waktu, venue, chair, minutes by
  3. Attendance: organisasi, nama, peran, hadir (☐ jika belum pasti)
  4. Purpose, beserta daftar dokumen referensi
  5. Isi per pihak (A, B, ...) dan bagian **Interface / Shared** (C). Bagian ini **informasi saja, tanpa kolom due date**. Untuk bid clarification, pakai tabel log: No / Query (reference) / Response / Agreement-status.
  6. Gambar mark-up, jika ada
  7. **Action Items**: satu-satunya tempat kolom Owner dan Due
  8. Disclaimer: "These minutes are a record of clarifications only and do not change the RFP documents unless confirmed in writing by AWS…"
  9. Tabel sign-off per organisasi
- **Validate**: Tidak ada due date di bagian informasi. Setiap action punya owner. Jika belum diketahui, isi [TBC].
- **On failure**: Jika file terkunci atau tidak bisa disimpan, simpan dengan nama versi baru.

### Step 5: Tulis body email MoM
- **Mode**: `agentic`
- **Input**: Isi MoM final
- **Output**: Email naratif dalam bahasa Inggris (karena penerimanya vendor atau tim regional): Subject → pembuka → paragraf per pihak → Interface & shared responsibilities → tabel Action Items → disclaimer → tanda tangan "Probo Nogoya, CPI Project Manager – AWS"
- **Validate**: Pembagian tanggung jawab di email sama persis dengan di .docx
- **On failure**: Jika ada perbedaan, .docx menjadi acuan. Perbaiki email.

### Step 6: Buka dan serahkan
- **Mode**: `deterministic`
- **Tool**: `open_in_session_tab`
- **Input**: Path .docx
- **Output**: File terbuka, ringkasan perubahan, daftar [TBC] yang perlu diisi user, dan decision card langkah lanjut (misalnya samakan email, isi due date, draft di Outlook)
- **Validate**: User bisa membuka file
- **On failure**: Berikan link file

## Output
- MoM .docx (DRAFT) dengan scope per pihak sebagai informasi dan Action Items yang memuat owner serta due date
- Body email MoM berbahasa Inggris yang konsisten dengan .docx
- Jika ada referensi: daftar gap atau deviasi terhadap SOW/kontrak/spec yang sudah masuk ke MoM sebagai query atau action

## Lessons Learned

### Do
- Jalankan klarifikasi (Step 3) **sebelum** menulis, terutama untuk pembagian kabel/material, crossing, commissioning, dan status usulan vs keputusan.
- Pisahkan tiga peran di interface: supply, install/pull, commissioning. Masing-masing bisa dipegang pihak yang berbeda.
- Taruh due date hanya di Action Items. Bagian scope hanya berisi informasi.
- Rapikan typo teknis dan sebutkan yang diubah (misalnya "duct bang" menjadi "duct bank", "pooled" menjadi "pulled").
- Ikuti gaya MoM sebelumnya jika user memberikannya, termasuk penomoran A1/B1 dan kolom Agreement/status.
- Cantumkan rujukan dokumen (nomor drawing, revisi) di bagian Purpose.

### Don't
- Jangan mengisi tafsiran sendiri tanpa ditandai. Contoh: "tamper switch" awalnya diasumsikan Omexom yang menarik kabel, ternyata hanya supply dan penarikan dilakukan oleh Ops GC.
- Jangan menulis "Agreed" untuk item yang belum dikonfirmasi user.
- Jangan mengarang due date, nama peserta, tanggal, atau venue. Isi dengan [TBC].
- Jangan mengirim email tanpa perintah eksplisit.

### Common Failures
- **Mencampur supply dan install:** satu kalimat seperti "Omexom supply and pull" menyembunyikan pembagian yang sebenarnya. Tanyakan secara terpisah.
- **Usulan dianggap keputusan, atau sebaliknya:** contohnya "loop inside fencing" yang ternyata sudah keputusan final. Tanyakan statusnya.
- **Email dan .docx tidak sinkron setelah revisi:** setiap kali .docx diubah, tawarkan untuk menyamakan email.
- **Klaim vendor tidak dicek ke referensi:** misalnya kuantitas pipa, tidak adanya flushing, atau penggantian material. Selalu catat sebagai gap atau query.

### When to Ask the User
- Ada lebih dari satu tafsiran tentang siapa yang menyediakan, memasang, atau commissioning.
- Jawaban lawan diskusi berbeda dengan SOW, kontrak, atau spec dan perlu diputuskan apakah diterima sebagai exception.
- Status item tidak jelas (open atau close, usulan atau keputusan).
- Owner sebuah action belum disebut.
