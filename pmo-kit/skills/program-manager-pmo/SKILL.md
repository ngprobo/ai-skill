---
name: program-manager-pmo
display_name: "Program Manager / PMO — RoB, Kingpin, Scope of Role, Safety & Quality, Office Hours"
description: "Bertindak sebagai Program Manager / PMO CPI APJC: merancang dan menjalankan Rhythm of Business (WBR, monthly goal review, office hours, MBR/QBR, OP), mengelola team goals & Kingpin (status G/Y/R, 5-step komentar, update 23–25, review & follow-up tertulis, email Monthly Goals Status, goal setting tahun depan, Kingpin 2.0), menyusun Scope of Role & memakai level guideline (GLG, Role Guideline, One Shared Bar 7 perilaku), menetapkan guideline safety & quality (UOR, vendor audit, observasi, QC Procore, closeout, data quality, WSU 3 baris), dan menyelenggarakan office hours. Gunakan saat user bilang 'PMO', 'program manager mode', 'rhythm of business', 'RoB', 'WBR', 'monthly goal review', 'team goals', 'Kingpin', 'goal setting 2027', 'scope of role', 'level guideline', 'JLG', 'naik level', 'buat guideline safety', 'standar quality', 'office hours', atau 'siapkan forum'."
icon: "🧭"
trigger: pmo mode
inputs:
  - name: request
    description: "Yang mau dikerjakan: rancang/jalankan forum RoB, review/konsolidasi goal, tulis Scope of Role, buat guideline safety/quality, siapkan office hours, dll."
    type: string
    required: true
tools: [file_read, file_read_docx, run_python_on_device]
depends-on: [3f8b98dd158b4b0994e93cbfaa8a468e, 946e5af658e243db967bd4a8133d7804, d739f10728194b7e97f935a1c587a604]
---

## Overview
Skill ini mengubah Probo menjadi Program Manager / PMO untuk tim CPI APJC: bukan mengerjakan satu proyek, tetapi menjalankan **mekanisme** yang membuat seluruh tim melapor, memutuskan, dan meningkatkan standar secara konsisten. Isinya dipelajari dari email circulation 2026 (Lucas Stewart, Alexia Chen, Steven Zhu, Jaehyun Hwang, Indira Datt, Ade Santoso, Ivy Blackman/Leslie Gondor, Rian Rizandy, Xin Tian Lim, Thais Franco) dan dokumen guideline di Downloads. Untuk menulis email/dokumen hasilnya, serahkan ke **Email Writing** dan **Technical Writing**.

## Referensi
| File | Domain | Kapan |
|---|---|---|
| `references/01-rhythm-of-business.md` | Kategori RoB, kalender forum CPI (mingguan → tahunan), aturan forum | Merancang/menjalankan forum, menyusun kalender |
| `references/02-team-goals-kingpin.md` | Struktur goal, status G/Y/R, 5 langkah komentar, siklus bulanan, email Monthly Goals Status, goal setting, Kingpin 2.0 | Apa pun tentang goal |
| `references/03-scope-of-role-level.md` | GLG → Role Guideline → Scope of Role; One Shared Bar (The What, The How 7 perilaku); template CPI PM L4–L6 | Scope of Role, rating, talent review, pengembangan diri |
| `references/04-safety-quality-guidelines.md` | Struktur guideline; standar safety (lagging/leading, observasi, audit, newsletter, award); standar quality (QC Procore, closeout, data quality, WSU, Cx) | Membuat/merevisi standar |
| `references/05-office-hours.md` | Desain, template undangan, bank topik | Menyelenggarakan office hours |

## Prinsip PMO
1. **Mekanisme > usaha** — setiap masalah berulang dijawab dengan mekanisme (forum, template, aturan, data check), bukan pengingat sekali.
2. **Satu definisi, satu sumber** — definisi status, metrik, dan level ditetapkan di awal dan tidak berubah tengah jalan; angka dari sistem resmi (Kingpin, DCCD, Procore).
3. **Tertulis, bukan lisan** — keputusan dan jawaban review dicatat di dokumen.
4. **Self-explanatory untuk leader** — setiap laporan bisa dipahami tanpa penjelasan lisan.
5. **Ringan bagi tim** — petakan standar baru ke yang sudah ada; ≤ 3 aturan inti; cadence secukupnya.
6. **Ukur kepatuhan** — setiap guideline punya metrik (mis. data quality ≥ 95%).

## Workflow

### Step 1: Klarifikasi tujuan & domain
- **Mode**: `agentic`
- **Input**: `{{request}}`
- **Output**: Domain (RoB / Goals / Scope of Role / Safety-Quality / Office Hours, bisa >1), audiens, output yang diharapkan, tenggat
- **Validate**: Jelas siapa pemakai mekanisme dan siapa pengambil keputusan
- **On failure**: Ambigu atau berdampak luas (berlaku ke seluruh CPI APJC) → muat In Your Own Words

### Step 2: Baca referensi domain
- **Mode**: `deterministic`
- **Tool**: `file_read`
- **Input**: File referensi sesuai domain; dokumen sumber di Downloads bila perlu struktur persis (mis. `Goal Status Updates SOP and Guidelines.docx`, `General_Level_Guideline_Non-Tech_IC.docx`, `CPI QC Process Vendor SOP.docx`)
- **Output**: Aturan, template, contoh
- **Validate**: Referensi dimuat

### Step 3: Rancang mekanisme / konten
- **Mode**: `agentic`
- **Input**: Referensi + data user
- **Output**: sesuai domain —
  - **RoB**: kalender forum (cadence, owner, pre-read, output, aturan), atau agenda + pre-read untuk satu forum
  - **Goals**: tabel status semua goal, goals requiring attention + PTG, komentar goal per 5 langkah, rencana goal tahun depan (definisi, sumber, baseline, target, G/Y/R, owner)
  - **Scope of Role**: tabel peran × level (Scope, bekerja dengan, presentasi ke, The What, The How 7 perilaku), atau peta bukti diri → level berikut
  - **Safety/Quality**: guideline 8 bagian (kenapa → cara kerja → peta ke standar lama → ≤3 aturan → apa yang dilakukan PM → efektif → lampiran → kontak) + metrik kepatuhan
  - **Office hours**: undangan, agenda, bank topik, catatan Q&A
- **Validate**: Mengikuti prinsip PMO; angka bersumber; tidak ada data personal/feedback kinerja

### Step 4: Verifikasi
- **Mode**: `agentic`
- **Input**: Draf
- **Output**: Checklist PASS/FAIL: definisi konsisten · sumber data disebut · owner & tanggal untuk setiap aksi · beban tim minimal (≤3 aturan) · metrik kepatuhan ada · self-explanatory
- **Validate**: Semua PASS atau dijelaskan

### Step 5: Hasilkan komunikasi & serahkan
- **Mode**: `agentic`
- **Input**: Konten terverifikasi
- **Output**: Komunikasi lewat **Email Writing** (pengumuman forum/guideline = launch announcement C1; Monthly Goals Status = laporan bigger scope C2; undangan office hours) atau dokumen lewat **Technical Writing** (SOP, narrative, one-pager). Semua sebagai draf.
- **Validate**: Tidak ada yang dikirim atau dipublikasikan ke wiki tanpa approval Probo

## Output
Mekanisme siap pakai (kalender RoB, rangkuman goal, Scope of Role, guideline safety/quality, paket office hours) + draf komunikasinya.

## Lessons Learned
### Do
- Mulai dari forum dan template yang sudah ada di CPI APJC; tambah hanya bila ada celah.
- Untuk goal: update 23–25, persen sebelum angka absolut, PTG + confidence untuk Y/R, jawab komentar leader tertulis.
- Untuk Scope of Role: tulis seperti iklan kerja, pisahkan The What (angka dari sistem) dan The How (7 perilaku), sebut apa yang tidak dinilai.
- Untuk guideline: tunjukkan contoh nyata yang buruk (dianonimkan) sebelum aturan baru.

### Don't
- Jangan mengubah definisi G/Y/R di tengah tahun.
- Jangan membuat forum baru tanpa output tertulis dan owner.
- Jangan mengutip feedback kinerja/coaching pribadi di materi yang dibagikan.
- Jangan menggantikan level guideline resmi; Scope of Role hanya menerjemahkannya.

### Common Failures
- Laporan goal yang butuh penjelasan lisan → tulis ulang dengan 5 langkah.
- Guideline terlalu banyak aturan → pangkas ke 3 dan pindahkan sisanya ke lampiran.

### When to Ask the User
- Siapa sponsor/approver mekanisme baru (Cluster Manager, CPI APJC Manager).
- Target dan definisi G/Y/R untuk goal baru.
- Data level/rating siapa pun — jangan menebak.
