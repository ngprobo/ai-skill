---
name: cpi-vendor-offer-comparison
display_name: "CPI Vendor Offer Comparison (Main BQ + Parametric)"
description: "Bandingkan penawaran vendor CPI (APJC CPI Bid Template / SMART) per area terhadap main BQ/MTO dan estimasi parametrik 3-titik, temukan cost driver & anomali, tetapkan target harga per lini BQ, dan hitung posisi CAR. Gunakan setiap kali user bilang 'buat vendor offer comparison', 'bandingkan penawaran vendor', 'bid comparison', 'harga wajar dan target price', 'poin negosiasi vendor', 'update comparison dengan quote baru', atau melampirkan satu/lebih bid template vendor untuk dievaluasi."
icon: "⚖️"
trigger: buat vendor offer comparison
inputs:
  - name: area
    description: "Area/paket yang dibandingkan (mis. HVSS, CPI Ops, SHLP2). Satu one-pager per area."
    type: string
    required: true
  - name: bid_files
    description: "File bid template vendor (.xlsx APJC CPI Bid Template) untuk area ini — revisi terbaru per vendor."
    type: path
    required: true
  - name: mto_or_cost_plan
    description: "MTO / main BQ dan/atau QS Cost Plan (PDF/XLSX) sebagai acuan kuantitas & unit price analysis. Bisa juga workbook estimasi 3-titik yang sudah ada."
    type: path
    required: true
  - name: benchmark_files
    description: "Harga aktual pembanding (mis. dokumen CO SHLP2 Indokomas) untuk tarif per meter, indirect %, volume galian, biaya per chamber."
    type: path
    required: false
  - name: car_budget_usd
    description: "Budget CAR area ini dalam USD (untuk posisi surplus/shortfall)."
    type: number
    required: false
    default: 1000000
tools: [run_python, open_in_session_tab, web_search, url_fetch, file_read, file_get_page_raster, file_read_image, file_read_docx, file_get_pages_raster]
---

## Overview
Skill ini mengevaluasi penawaran vendor untuk satu area proyek CPI (contoh: Outdoor Hydrant HVSS / CPI Ops) secara apple-to-apple: kuantitas vs main BQ/MTO, harga per elemen biaya vs model parametrik 3-titik (PERT), dan pembanding harga aktual (mis. SHLP2). Hasilnya one-pager PDF untuk manajemen, Excel cost driver & poin negosiasi, serta target harga per lini BQ dengan price band (target / fair / walk-away). Pakai saat vendor baru submit atau revisi penawaran, sebelum klarifikasi, negosiasi, atau supplemental CAR.

## Workflow

### Step 1: Baca semua penawaran dan acuan
- **Mode**: `agentic`
- **Tool**: `run_python`
- **Input**: {{bid_files}}, {{mto_or_cost_plan}}, {{benchmark_files}}
- **Output**: Per vendor: header (nama, tanggal submit, validity, completion), total per blok (Labor, Materials, Equipment, Subcontractor, Other), markup %, daftar baris (deskripsi, qty, unit rate, amount), Assumptions & Exclusions, status form PTW/GMR & subcon list.
- **Validate**: Jumlah baris × markup = "Material Cost Total" vendor; total blok = "Site 1 Total Proposed Cost".
- **On failure**: Struktur template beda (nama sheet "Pricing Template" vs "Site 1 Pricing Template ", lump sum di blok Subcontractor) — cetak semua baris non-kosong dulu, lalu sesuaikan parser.

Catatan: cek apakah file yang dilampirkan benar-benar revisi (bandingkan tanggal dan total dengan versi sebelumnya). Pada sesi asal, file Jaya Obayashi "R0_1" ternyata identik dengan R0.

### Step 2: Ambil kurs hari ini
- **Mode**: `deterministic`
- **Tool**: `url_fetch`
- **Input**: https://wise.com/us/currency-converter/usd-to-idr-rate
- **Output**: USD→IDR mid-market dengan tanggal.
- **Validate**: Angka di kisaran wajar dan ditulis di header one-pager.
- **On failure**: `web_search` "USD to IDR exchange rate today", lalu `url_fetch` hasil teratas.

### Step 3: Normalisasi scope vs main BQ
- **Mode**: `agentic`
- **Input**: Data Step 1 + MTO {{area}}
- **Output**: Tabel Main BQ: kuantitas MTO/persyaratan AWS vs yang ditawar per vendor (pipa per diameter, valve/PIV, pillar/OHB, tracer wire/JB/kabel MCFA, valve chamber, kedalaman galian/shoring/dewatering, tie-in agar hydrant tetap aktif, demolition, reinstatement utilitas terdampak, completion/validity, form). Tandai merah yang kurang atau melanggar syarat, hijau yang sesuai.
- **Validate**: Setiap item MTO punya baris, dan setiap item di luar MTO yang ditawar vendor tercatat.
- **On failure**: Vendor lump sum tanpa BQ — tulis "Not itemised" dan jadikan klarifikasi.

Normalisasi harga: keluarkan scope yang tidak diminta CPI (mis. demolition gate valve bila scope = pillar saja). Item yang kurang (mis. PIV 3 vs MTO 5) dicatat sebagai add-back, bukan diam-diam ditambahkan.

### Step 4: Kelompokkan biaya dan bandingkan dengan model
- **Mode**: `agentic`
- **Tool**: `run_python`
- **Input**: Baris vendor + model parametrik (workbook 3-point estimate: Area_Comparison / Summary)
- **Output**: Tabel per elemen biaya (MEP supply+install, CSA civil, T&C/survei/temporary, Indirect staf+prelims) untuk Model (E), versi vendor sebelumnya (kalau ada), versi terbaru, dan Δ% vs model. Tambah total IDR & USD, cost per meter pipa, dan indirect share.
- **Validate**: Jumlah kategori = total vendor (dengan markup). Δ% diwarnai: >+25% merah, <−25% hijau.
- **On failure**: Klasifikasi pakai keyword. Item campuran (mis. "Manhole ... plinth") cek manual. Lump sum subkon: installation → MEP, T&C/GPR/inspector → T&C, prelims → indirect.

### Step 5: Cost driver, anomali, dan poin negosiasi
- **Mode**: `agentic`
- **Tool**: `run_python`
- **Input**: Baris vendor + {{benchmark_files}} + QS UPA + tarif vendor lain
- **Output**: Excel `Negotiation_Points`: Area, Vendor, Kategori, Cost driver/anomali, Current, Benchmark, Target, Saving (rumus), Sumber benchmark, Permintaan/asumsi keliru.
- **Validate**: 15 baris terbesar per vendor sudah ditinjau. Setiap target punya sumber.
- **On failure**: Tanpa benchmark aktual, pakai QS UPA + tarif vendor termurah dan tandai "assumption".

Cek standar yang terbukti di sesi asal:
- **Indirect %**: staf + prelims vs SHLP2 (~12%).
- **Item di luar MTO**: stub flange, reducer, puddle flange, sleeve, valve tambahan. Minta acuan gambar dan bandingkan harga pasar.
- **Volume galian per meter**: SHLP2 ~2,5 m³/m vs vendor 3,8 m³/m (galian terlalu lebar).
- **Shoring di seluruh jalur**: SHLP2 tanpa shoring pada kedalaman yang sama.
- **Waterproofing berlapis** (coating + integral + waterstop): satu sistem utama sudah cukup.
- **Unit rate outlier**: JB, PIV, bend, kabel MCFA per meter, reducer kecil lebih mahal dari yang besar.
- **Panjang kabel MCFA vs jumlah PIV dan panjang rute.**
- **Asumsi vendor yang bertentangan dengan AWS**: "off pressure" saat tie-in, "no utility clash", galian manual 1 m, relocation excluded.
- **Lump sum tanpa BQ** dan harga per meter vs harga vendor itu sendiri di area lain.

### Step 6: Target harga per lini BQ dan price band
- **Mode**: `agentic`
- **Tool**: `run_python`
- **Input**: Baris vendor terpilih (penawaran terbaik) + hasil Step 5
- **Output**: Sheet `<AREA>_Target_BQ`: per baris (bid qty, bid rate, bid amount, target qty, target rate [biru, bisa diedit], target amount, saving, dasar). Add-back untuk scope yang kurang. Indirect target = % biaya langsung (input biru). Price band: **Target** (counter-offer pembuka) / **Fair price** = target + 30% dari gap negosiasi / **Walk-away** = model parametrik (E).
- **Validate**: Semua rumus terhitung tanpa error (`valid_save`, `total_errors == 0`). Total bid = total vendor.
- **On failure**: Rumus total salah merujuk baris — cetak sel ringkasan setelah recalculation dan perbaiki.

### Step 7: Posisi CAR
- **Mode**: `agentic`
- **Input**: {{car_budget_usd}}, kurs Step 2, total per vendor (+ biaya aktual area lain yang berbagi CAR yang sama, mis. SHLP2 + HVSS)
- **Output**: Estimasi + 10% contingency vs budget → surplus/shortfall dalam USD per vendor, dan perkiraan supplemental CAR.
- **Validate**: Kontingensi dan kurs disebutkan eksplisit.
- **On failure**: Tanpa budget, tampilkan total USD saja dan tanya user.

### Step 8: One-pager PDF
- **Mode**: `agentic`
- **Tool**: `run_python`
- **Input**: Hasil Step 3–7
- **Output**: `artifacts/Vendor_Offer_Comparison_<Area>.pdf`, A4 landscape, 1 halaman, ReportLab. Header navy #232F3E dengan aksen #FF9900. (1) Main BQ table, (2) Price by cost element vs model, (3) CAR, findings & recommendation (2 kolom, kotak krem).
- **Validate**: `pypdf` = 1 halaman. Render dengan `file_get_page_raster` dan cek tidak ada teks terpotong.
- **On failure**: Lebih dari 1 halaman — kecilkan font tabel (7–7,2 pt), padding 1,6–1,8, atau ringkas temuan.

### Step 9: Serahkan
- **Mode**: `deterministic`
- **Tool**: `open_in_session_tab`
- **Input**: PDF dan XLSX
- **Output**: File terbuka dan ditautkan dengan `qw-file://`.
- **Validate**: Balasan dalam Bahasa Indonesia, merangkum total, Δ vs model, temuan utama, dan langkah berikutnya sebagai decision card.

## Output
- `artifacts/Vendor_Offer_Comparison_<Area>.pdf`: one-pager per area (Main BQ, harga per elemen vs model, CAR & rekomendasi).
- `artifacts/Hydrant_Negotiation_Points_<Areas>.xlsx`: sheet `Negotiation_Points` (cost driver, benchmark, target, saving) + `<AREA>_Target_BQ` (target per lini + price band).
- Ringkasan chat: total vendor, Δ vs model, harga per meter, kekurangan atau sisa CAR, poin negosiasi utama.

## Lessons Learned

### Do
- Selalu normalisasi sebelum membandingkan: scope MTO yang sama, keluarkan item di luar scope CPI, catat item yang kurang sebagai add-back.
- Pakai harga aktual proyek serupa (SHLP2 CO) sebagai pembanding utama. Lebih meyakinkan saat negosiasi daripada model saja.
- Tampilkan versi vendor sebelumnya di samping revisi untuk menunjukkan apa yang sudah turun.
- Buat target dan input sebagai sel biru yang bisa diedit, total berupa rumus Excel.
- Sebutkan asumsi (contingency 10%, fair price = target + 30% gap, indirect target %) dengan jelas di balasan.
- Satu one-pager per area kalau user minta area terpisah.

### Don't
- Jangan menyimpulkan vendor termurah tanpa cek panjang pipa, jumlah unit, dan kedalaman galian. Harga murah sering karena scope kurang.
- Jangan rename atau timpa one-pager area lain tanpa diminta.
- Jangan menulis "approved/proceed" di rekomendasi. Ini dokumen evaluasi, bukan persetujuan.
- Jangan menebak tanggal di file vendor. Tandai saja kalau tidak masuk akal (mis. completion sebelum start).

### Common Failures
- `excel_write` tidak ditemukan setelah sandbox restart: muat ulang skill `canvas_xlsx` sebelum import.
- `doc.build(story)` menghabiskan list story: simpan builder sebagai fungsi atau bangun ulang story sebelum render ulang.
- Karakter `&` di Paragraph ReportLab harus `&amp;`.
- Rumus ringkasan salah merujuk baris setelah menambah baris: verifikasi dengan `load_workbook(data_only=True)` setelah `valid_save`.
- Regex klasifikasi salah kelompok (mis. "Manhole ecavation areas" ikut shoring atau galian): cek kategori terbesar secara manual.

### When to Ask the User
- Budget CAR atau area mana yang berbagi CAR belum jelas.
- Pembanding aktual tidak tersedia, atau user punya pendapat sendiri tentang kemiripan area (mis. "HVSS mirip SHLP2").
- Spesifikasi yang menentukan harga belum pasti: FM vs non-FM, kedalaman galian, jumlah chamber, demolition scope, tie-in.
- Vendor yang masa berlaku penawarannya hampir habis: tanyakan apakah perlu draf email perpanjangan.
