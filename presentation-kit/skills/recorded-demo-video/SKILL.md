---
name: recorded-demo-video
display_name: "Recorded Demo Video — PresentationKit (plan → script → slides → rekam → final)"
description: "Buat recorded demo / demo video / narrated walkthrough / screencast dengan slide + demo live, memakai PresentationKit (recorded-presentation, signature-deck, aws-icons, avoid-ai-writing) yang sudah di-install di ~/Downloads/PresentationKitSkills-all. Gunakan setiap kali user bilang 'buat recorded demo', 'demo video', 'rekam demo fitur X', 'narrated walkthrough', 'screencast dengan slide', 'video untuk launch review', 'pakai suara saya sendiri / no AI voice', atau menyebut rp.py / PresentationKit."
icon: "🎬"
trigger: buat recorded demo / demo video
inputs:
  - name: feature
    description: "Fitur/produk yang didemokan (mis. 'order-tracking feature')"
    type: string
    required: true
  - name: audience_venue
    description: "Penonton + forum + aturannya (mis. 'AnyCompany launch review')"
    type: string
    required: true
  - name: repo_path
    description: "Path repo yang didemokan (mis. ~/Projects/order-tracker)"
    type: path
    required: true
  - name: design_doc
    description: "Dokumen desain relatif ke repo (mis. docs/design.md)"
    type: path
    required: false
  - name: duration_min
    description: "Durasi target video (menit)"
    type: number
    default: 8
  - name: voice
    description: "'own' (suara user sendiri, mode guided) atau 'ai' (Polly/say, mode auto, hanya jika venue mengizinkan suara AI)"
    type: string
    default: own
tools: [run_python_on_device_with_write, run_python_on_device, folder_list, fdfind, run_python]
---

## Overview
Membuat video demo yang direkam (slide + demo live + narasi + subtitle) dengan alur 6 gate dari skill **recorded-presentation** di PresentationKit. Quick mengerjakan bagian berpikir dan menulis, yaitu plan, script, claim review, dan slide HTML. Langkah yang menjalankan program (`rp.py`, Playwright, ffmpeg, teleprompter, rekaman) tidak bisa dijalankan dari sandbox Quick. Untuk langkah-langkah itu, Quick menyiapkan perintah siap-tempel untuk Terminal di Mac atau untuk sesi Claude Code. Agent mengusulkan dan memeriksa, sedangkan user yang memutuskan di setiap gate.

**Sumber kit (baca dulu, jangan dikarang):** `~/Downloads/PresentationKitSkills-all/skills/`
- `recorded-presentation/SKILL.md` dan `references/` (`plan-guide.md`, `script-guide.md`, `recording-guide.md`, `steps-schema.md`, `troubleshooting.md`)
- `signature-deck/SKILL.md` (slide), `aws-icons/` (ikon), `avoid-ai-writing/SKILL.md` (audit narasi)

## Contoh prompt
> Make a recorded demo of the order-tracking feature for AnyCompany's launch review. The repo is ~/Projects/order-tracker, the design is docs/design.md, 8 minutes, in my own voice: the review allows no AI voice.

Hasil pemetaan inputnya: feature = order-tracking, audience_venue = AnyCompany launch review, repo_path = ~/Projects/order-tracker, design_doc = docs/design.md, duration_min = 8, voice = own. Karena voice = own, mode yang dipakai **guided**, dan suara AI hanya boleh di preview.

## Workflow

### Step 0: Cek akses & setup
- **Mode**: `agentic`
- **Tool**: `folder_list`, `run_python_on_device`
- **Input**: {{repo_path}}, folder kit
- **Output**: Konfirmasi bahwa kit, repo, dan design doc bisa dibaca, serta folder presentasi `<repo>-presentation/` tersedia di samping repo (tidak boleh di dalam repo)
- **Validate**: SKILL.md recorded-presentation terbaca, dan {{design_doc}} terbaca
- **On failure**: Jika path berada di luar allowed folders, minta user menyalinnya ke ~/Downloads atau menambah allowed folder. Berikan perintah setup untuk user jalankan sendiri:
  ```bash
  brew install python@3.13 ffmpeg
  python3.13 ~/Downloads/PresentationKitSkills-all/skills/recorded-presentation/scripts/rp.py doctor --setup
  python3.13 .../rp.py new --repo {{repo_path}} --mode guided   # 'auto' hanya jika voice=ai
  ```

### Step 1: Plan (Gate 1)
- **Mode**: `agentic`
- **Input**: {{feature}}, {{audience_venue}}, {{design_doc}}, isi repo, `plan-guide.md`
- **Output**: `plan.md` di folder presentasi
- **Validate**: Arc mendahulukan hasil: situasi singkat (siapa penontonnya, masalah bisnisnya, delta dalam angka), lalu hasil (paling lambat menit 3 atau 25% durasi), lalu cara dan bukti, lalu ringkasan dan next step beserta owner-nya. Total durasi sekitar {{duration_min}} menit. Baris `Voice:` mencatat izin suara AI di venue. Baris `Review:` berisi depth.
- **Why**: Penonton review membutuhkan hasil di awal, karena video ditonton belakangan dan sering tidak sampai selesai.
- **On failure**: Dalam mode guided, tanya satu pertanyaan per giliran dengan 2–3 opsi (decision card). Pertanyaan pertama: siapa yang menonton, apa yang dipertaruhkan, dan apa yang akan mereka lakukan setelah menonton. Gate terpenuhi setelah user menyetujui dan `rp.py check --stage plan` lolos (dijalankan oleh user).

### Step 2: Script + claim review (Gate 2)
- **Mode**: `agentic`
- **Input**: plan yang disetujui, sumber, `script-guide.md`, `avoid-ai-writing/SKILL.md`
- **Output**: `script.md` dan `claims.md`
- **Validate**: Kata-kata ditulis untuk diucapkan, bukan dibaca. Jika voice = own, script ditulis sebagai orang pertama user, dan setiap step yang memuat "I/me/my" punya baris `Preview:` netral. Setiap angka punya sumber. Langkah live hanya menyebut apa yang tampil di layar, bukan hasil yang belum terjadi. Setiap section ditutup dengan takeaway. Lakukan audit avoid-ai-writing (detect, voice casual).
- **On failure**: Klaim yang salah atau masih terbuka dihapus atau ditanyakan ke user. Jangan mengarang angka. Perintah untuk user: `rp.py sync` lalu `rp.py check --stage script`.

### Step 3: Slides (Gate 3)
- **Mode**: `agentic`
- **Input**: step slide dari plan, script, `signature-deck/SKILL.md`, `aws-icons`
- **Output**: `build_deck.py`, `deck.html`, `facts.json`
- **Validate**: Setiap slide punya `id` dan `data-section`. Setiap angka di slide tercatat di `facts.json` beserta sumbernya. Slide judul tidak memuat tanggal kecuali ada sumbernya. Urutannya: build, `deck.py verify`, `fill`, lalu `rp.py check --stage deck`.
- **On failure**: Render slide menjadi PNG untuk ditinjau. User menerima atau menolak per slide.

### Step 4: Steps demo + preview (Gate 4)
- **Mode**: `agentic`
- **Input**: script, `steps-schema.md`
- **Output**: `steps.json` dan perintah render preview untuk user
- **Validate**: Preview dirender dengan `silent` atau suara generated. Preview dengan suara wajib membuka dengan disclosure dan menampilkan badge. **Preview tidak pernah diserahkan sebagai deliverable** jika venue tidak mengizinkan suara AI. Isi `[safety.allowed_on_screen]` untuk email, ARN, atau nomor yang memang sengaja tampil. Jalankan `rp.py rehearse` sebelum merekam.
- **On failure**: User mengirim frame atau hasil check, lalu agent membaca frame dengan `file_read_image`, memperbaiki, dan render ulang range tersebut.

### Step 5: Rekam suara sendiri (Gate 5, khusus guided)
- **Mode**: `agentic`
- **Input**: `recording-guide.md`
- **Output**: Panduan rekaman: user menjalankan teleprompter (`rp.py record`), satu take per section
- **Validate**: Setiap section punya take. Satu suara per video.
- **On failure**: Baca findings yang ditinggalkan user, perbaiki, lalu rekam ulang section tersebut.

### Step 6: Final (Gate 6)
- **Mode**: `agentic`
- **Input**: semua take, `[delivery]` di `presentation.toml`
- **Output**: Perintah `rp.py final`, ringkasan `out/<render>/report.md`, dan review frame
- **Validate**: Nama file final guided tidak mengandung `generated-voice` atau `silent-preview`. Final check dan leak search bersih. Durasi sekitar {{duration_min}} menit. User menyetujui final cut.

## Output
Folder `<repo>-presentation/` berisi `plan.md`, `script.md`, `claims.md`, `deck.html`, `facts.json`, `steps.json`, dan `presentation.toml`, ditambah video final MP4 dengan subtitle dalam suara {{voice}}. Di setiap gate, Quick melaporkan status, apa yang perlu diputuskan user, dan perintah berikutnya yang harus dijalankan.

## Lessons Learned
### Do
- Baca file referensi kit untuk detail aturan. Isi SKILL ini hanya ringkasan.
- Berhenti di setiap gate dan minta persetujuan eksplisit dari user.
- Jika venue tidak jelas soal suara AI, anggap suara AI **tidak** diizinkan (pakai mode guided).
- Untuk `click`/`point`, `at_phrase` diawali kata benda yang menamai kontrolnya ("the Deploy button"), bukan kata kerja.

### Don't
- Jangan membuat slide sebelum plan disetujui, dan jangan menaruh narasi di plan.
- Jangan menarasikan hasil perintah live yang belum dijalankan.
- Jangan menyerahkan preview sebagai deliverable atau memotong disclosure-nya.
- Jangan meng-upgrade code-server, Playwright, atau browser di antara render preview dan render final.

### Common Failures
- Sandbox Quick memblokir eksekusi binary (`aim`, `rp.py`, ffmpeg). Berikan perintahnya untuk Terminal atau Claude Code, jangan klaim sudah dijalankan.
- Folder `~/.aim/...` berada di luar allowed folders. Pakai salinan di ~/Downloads.
- `check` gagal karena baris `Preview:` hilang, ada angka tanpa sumber, atau hash approval sudah basi.

### When to Ask the User
- Izin suara AI di venue, final mode (live atau offline), dan perintah mana yang dijalankan live (terutama yang berbayar).
- Fakta yang tidak tercakup sumber, serta email/ID yang boleh tampil di layar.
- Format delivery: panjang, ukuran, subtitle, dan nama file.
