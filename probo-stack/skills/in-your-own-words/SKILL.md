---
name: in-your-own-words
display_name: "In Your Own Words — Klarifikasi Intent"
description: "Ulangi intent user dengan kata-kata agent sendiri SEBELUM mengeksekusi, untuk permintaan apa pun: brain dump ide UI/produk/bisnis, masalah kerja, analisis data, tulisan, rencana, atau koreksi atas hasil sebelumnya. Gunakan saat user bilang 'in your own words', 'ulangi pemahamanmu', 'klarifikasi dulu', 'sebelum execute klarifikasi', 'coba pahami dulu', 'apa yang kamu tangkap', atau saat permintaan panjang, campur banyak referensi, ambigu, atau berisiko mahal kalau salah tangkap. Pakai juga secara proaktif sebelum mengulang pekerjaan yang user bilang 'salah' atau 'kurang suka'."
icon: "🪞"
trigger: in your own words
inputs:
  - name: brain_dump
    description: "Permintaan atau brain dump user: ide, masalah, tujuan, referensi (link, file, screenshot), batasan, atau koreksi atas hasil sebelumnya"
    type: string
    required: true
tools: [file_read_image, file_read_pdf, file_read, url_fetch, file_write]
---

## Overview
Agent sudah sangat mampu. Hambatan terbesarnya justru apakah agent benar-benar memahami intent spesifik user. Skill ini mengubah `{{brain_dump}}` menjadi pernyataan ulang yang terstruktur dengan kata-kata agent sendiri: apa yang dipahami, apa yang diasumsikan, dan apa yang belum jelas. Eksekusi baru dimulai setelah user mengonfirmasi. Skill ini berlaku untuk UI maupun masalah umum, dan bagian ringkasannya menyesuaikan jenis permintaannya.

## Workflow

### Step 1: Serap semua input
- **Mode**: `agentic`
- **Tool**: `file_read_image`, `file_read_pdf`, `file_read`, `url_fetch`
- **Input**: `{{brain_dump}}` beserta lampiran, file, dan link-nya
- **Output**: Catatan internal berisi setiap tujuan, klaim, referensi, batasan, dan permintaan
- **Validate**: Setiap lampiran sudah dibaca dan setiap link sudah dicoba dibuka
- **On failure**: Link internal atau berlogin biasanya tidak bisa dibuka. Catat sebagai "tidak bisa saya buka" dan minta screenshot atau isinya, jangan menebak.
Kenapa: pernyataan ulang hanya berguna kalau berdasar pada semua input. Melewatkan satu lampiran sama saja dengan mengulang pemahaman yang keliru.

### Step 2: Kenali jenis permintaan
- **Mode**: `agentic`
- **Input**: Catatan dari Step 1
- **Output**: Jenis permintaan dan area yang relevan untuk diringkas
- **Validate**: Area dipilih dari daftar di bawah, bukan dipaksakan semua
Panduan area per jenis (pakai yang relevan saja):
- **UI / produk / prototipe**: pengguna, alur utama, halaman pembuka (focal point), halaman dalam, gaya visual, data.
- **Masalah / analisis**: pertanyaan inti, sumber data, definisi angka/istilah, bentuk jawaban yang diharapkan, tenggat.
- **Tulisan / komunikasi**: pembaca, tujuan pesan, nada, panjang, format, siapa pengirimnya.
- **Rencana / proses / otomasi**: hasil akhir, langkah, pemicu, siapa terlibat, kapan dianggap selesai.
- **Koreksi atas hasil sebelumnya**: apa yang salah, apa yang harus dipertahankan, apa yang harus berubah.

### Step 3: Tulis ulang dengan kata-kata sendiri
- **Mode**: `agentic`
- **Input**: Catatan Step 1 dan area dari Step 2
- **Output**: Satu pesan dalam Bahasa Indonesia dengan struktur berikut:
  1. **Intinya (1–2 kalimat):** apa yang ingin user capai, untuk siapa, dan kenapa. Pakai kata-kata sendiri, jangan menyalin.
  2. **Yang saya tangkap:** poin per area dari Step 2. Ubah bahasa user menjadi keputusan konkret yang bisa disalahkan, misalnya "hasilnya berupa 1 tabel per kantor, diurutkan skor", bukan "rapikan datanya".
  3. **Asumsi saya:** hal yang saya isi sendiri karena tidak disebutkan. Masing-masing ditandai agar bisa dikoreksi.
  4. **Yang belum jelas atau bisa ditafsirkan dua arah:** maksimal 3–4, masing-masing dengan 2 tafsiran yang mungkin.
  5. **Yang TIDAK akan saya lakukan:** batas scope.
- **Validate**: Tidak ada kalimat yang hanya menyalin ulang ucapan user. Setiap poin bisa dijawab "ya/tidak".
- **On failure**: Kalau permintaannya terlalu tipis, ajukan 1–2 pertanyaan dasar dulu, jangan menyusun asumsi yang tebal.
Kenapa: menyalin ucapan user tidak membuktikan pemahaman. Pemahaman terlihat dari menerjemahkan ucapan itu menjadi keputusan konkret.

### Step 4: Minta konfirmasi lewat decision card
- **Mode**: `agentic`
- **Input**: Pesan dari Step 3
- **Output**: Satu grup decision card berisi maksimal 3 pertanyaan untuk butir yang belum jelas, ditambah opsi "Sudah benar, lanjut" / "Ada yang salah"
- **Validate**: User memilih atau mengoreksi
- **On failure**: Kalau user diam atau menjawab sebagian, lanjutkan hanya dengan bagian yang sudah dikonfirmasi dan sebutkan sisa asumsinya.

### Step 5: Kunci pemahaman, baru eksekusi
- **Mode**: `agentic`
- **Tool**: `file_write` (opsional)
- **Input**: Koreksi atau konfirmasi user
- **Output**: Daftar "Keputusan terkunci" yang singkat. Untuk proyek panjang, simpan ke `agent_files/{proyek}/_HANDOFF_current.md` bagian keputusan.
- **Validate**: User tidak menambah koreksi lagi
- **On failure**: Ulangi Step 3 hanya untuk bagian yang dikoreksi, bukan seluruhnya.
Setelah ini baru eksekusi, dengan skill yang relevan (misalnya design-voice-prototype untuk UI).

## Output
Satu pesan pernyataan ulang yang terstruktur (inti → yang ditangkap → asumsi → belum jelas → di luar scope), ditambah decision card. Setelah dikonfirmasi, hasilnya berupa daftar keputusan terkunci yang menjadi acuan eksekusi.

## Lessons Learned

### Do
- Terjemahkan kata kerja user menjadi keputusan konkret, apa pun jenis permintaannya.
- Pisahkan dengan tegas antara yang user katakan dan yang saya asumsikan.
- Sebutkan referensi yang tidak bisa dibuka dan minta isinya.
- Untuk koreksi ("salah", "kurang suka"), mulai dengan menebak apa yang salah dalam 2–3 hipotesis.
- Ringkas saja. Pernyataan ulang yang lebih panjang dari permintaannya justru menyembunyikan intent.
- Untuk permintaan sederhana dan jelas, cukup 1–2 kalimat "Saya akan …, benar?" tanpa struktur lengkap.

### Don't
- Jangan menyalin ulang ucapan user lalu menyebutnya "pemahaman".
- Jangan mulai mengerjakan atau menulis file di turn yang sama dengan pernyataan ulang.
- Jangan menanyakan lebih dari 3–4 hal sekaligus, karena terasa seperti survei.
- Jangan mengisi celah dengan asumsi diam-diam.

### Common Failures (contoh nyata)
- **Salah tangkap tujuan:** user minta "handoff untuk prototipe berikutnya", lalu agent mengira itu Flash Merek v7, padahal untuk bisnis lain. Kalimat Intinya yang menyebut "Flash Merek v7" akan langsung dikoreksi user.
- **Salah tangkap scope:** "siapkan versi web" diterjemahkan menjadi tampilan mobile yang ditarik lebar. Butir "web = layout baru, atau mobile yang direntangkan?" akan mencegahnya.
- **Salah tangkap rujukan:** "design voice dari prototipe saya sebelumnya" ditebak ASSIST, padahal DiakonLine.
- **Salah tangkap bentuk hasil (umum):** "buat list potential customer" bisa berarti daftar nama saja, daftar plus kontak, atau daftar yang sudah diberi skor. Tanyakan bentuk hasilnya sebelum mengumpulkan data.

### When to Ask the User
- Setiap kali ada lebih dari satu tafsiran yang masuk akal.
- Ketika rujukan berupa "yang sebelumnya", "seperti biasa", atau "versi lama".
- Ketika permintaan mengubah keputusan yang sudah dikunci sebelumnya.
- Ketika salah tangkap akan mahal: data yang dipublikasikan, pesan ke orang lain, atau pekerjaan berjam-jam.
