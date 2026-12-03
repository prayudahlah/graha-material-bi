# Build Plan Dashboard Streamlit : Graha Material BI 2026

Status: halaman 1 dan halaman 2 selesai dan tersambung ke data.
Terakhir diuji: 4 Desember 2026, Streamlit 1.68, Python 3.13.

---

## 1. Tujuan

Membangun dashboard Business Intelligence dua halaman untuk PT Graha Material Nusantara
(data sintetis) dengan Streamlit. Dashboard dipakai sebagai alat keputusan: pembaca
harus langsung tahu apa yang memburuk, seberapa parah, dan di mana. Halaman 1 menjawab
kondisi bisnis umum. Halaman 2 menjawab penyebab churn dan forecast penjualan.

Kriteria utama:

- Angka konsisten dengan CSV hasil olahan, bukan tebakan.
- Filter benar-benar mengubah komponen yang seharusnya berubah.
- Warna bermakna: biru untuk data fokus, abu untuk pembanding, merah, hijau, dan amber
  hanya untuk status.
- Judul grafik berupa label singkat. Insight tidak ditaruh di judul.
- Bisa dijalankan lokal dan siap dipindah ke Streamlit Community Cloud.

---

## 2. Prinsip desain

### Palet

| Token | Nilai | Pemakaian |
|---|---|---|
| Latar aplikasi | `#F4F6F9` | Kanvas utama |
| Surface | `#FFFFFF` | Kartu dan panel chart |
| Border | `#E2E6EC` | Kartu, garis pemisah |
| Tinta | `#0F172A` | Judul, teks utama, sidebar |
| Muted | `#5B6577` | Label, keterangan |
| Data utama | `#2B5C8F` | Seri fokus, bar utama |
| Pembanding | `#B6C0CE` | Tahun lalu, bar non-fokus |
| Baik | `#0E8F63` | Delta membaik, status aman |
| Buruk | `#D92D20` | Churn kritis, penurunan, risiko |
| Waspada | `#E8A100` | Mendekati ambang |
| Brand | `#D4601F` | Hanya logo |
| Ramp peta | `#E6EEF7` ke `#1E3A5F` | Choropleth provinsi |

Kartu memakai shadow berlapis tipis, radius 12px. Tidak ada oranye di dalam chart.

Ambang status:

- Churn: 8% waspada, 15% kritis.
- Keterlambatan: 10% waspada, 15% kritis.
- Konsentrasi omzet: 40% waspada, 50% kritis.
- Porsi satu pelanggan: 10% waspada.

### Tipografi

- Inter untuk teks dan label.
- Space Grotesk untuk judul halaman, judul kartu, dan angka KPI.
- Label KPI 11px uppercase, nilai 27px, sub 11px.

### Urutan halaman

1. Batang kiri: sidebar 252px, gelap, berisi logo, navigasi halaman, dan filter.
2. Batang atas: judul halaman dan keterangan periode.
3. Baris KPI: lima kartu seragam dan minimal.
4. Section Penjualan: omzet bulanan, omzet per tahun mengikuti rentang, peta provinsi
   dan provinsi teratas dalam satu kartu, distribusi nilai pesanan, perubahan pesanan
   per jenis.
5. Section Pelanggan: churn kumulatif, churn per jenis, konsentrasi omzet, pelanggan
   teratas.
6. Expander catatan dengan jarak vertikal yang cukup.

Lebar konten maksimum 1280px. Kartu radius 12px, border 1px, shadow tipis. KPI tetap
seragam sesuai preferensi pengguna, variasi ukuran hanya di panel chart.

---

## 3. Struktur file

```
dashboard/
  app.py                     # navigasi, halaman 1
  lib/
    __init__.py
    tokens.py                # token warna dan ambang status
    data.py                  # loader cache, filter, KPI, agregasi, format
    theme.py                 # CSS, komponen HTML, kartu, panel
    charts.py                # layout Plotly
    insights.py              # halaman 2, tab Churn dan Forecast
  data/                      # 16 CSV processed
  data/geo/                  # GeoJSON provinsi, lisensi ODbL
  .streamlit/config.toml     # tema Streamlit
  requirements.txt
  .gitignore
  BUILD_PLAN.md
  README.md
```

Data yang dipakai halaman 1:

- `transaksi_analitik.csv`
- `churn_snapshot_kpi.csv`
- `churn_rate_monthly.csv`
- `churn_scores.csv`

Data halaman 2 yang sudah tersedia: `churn_segment_risk.csv`, `churn_drivers.csv`,
`churn_model_metrics.csv`, `churn_curve_roc.csv`, `churn_curve_pr.csv`,
`forecast_values.csv`, `forecast_metrics.csv`, `forecast_scenario.csv`.

---

## 4. Aturan data

1. Hanya pakai folder `data/processed`. Jangan pakai `data/cleaned` atau `harga_satuan`.
2. Omzet hanya baris `status_pesanan = Selesai`, memakai kolom `omzet`.
3. Pesanan dihitung `nunique(nomor_pesanan)`, bukan jumlah baris.
4. 2026 hanya Januari sampai Oktober. Jangan disetahunkan.
5. Churn rate adalah potret 31 Oktober 2026, tidak ikut filter periode.
6. Tren churn bulanan dan forecast adalah tingkat perusahaan, tidak ikut filter.
7. Keterlambatan memakai basis baris Selesai dan `is_terlambat_parah`.
8. Semua loader memakai `@st.cache_data`.

---

## 5. Halaman 1 : Business Overview

### 5.1 Sidebar

| Filter | Pilihan | Default | Berlaku |
|---|---|---|---|
| Periode | 2026 YTD (Jan-Okt), 2025 penuh (Jan-Des), 2024 penuh (Jan-Des), seluruh data, kustom | 2026 YTD | KPI omzet, pesanan, AOV, keterlambatan; grafik bulanan; grafik tahunan; peta; Pareto |
| Region | Semua, Jawa, Sumatera, Kalimantan, Sulawesi | Semua | KPI, grafik bulanan, tahunan, churn per jenis |
| Jenis pelanggan | Semua, Toko Bangunan, Kontraktor, Korporat, Developer | Semua | KPI, grafik bulanan, tahunan; bukan churn per jenis |
| Segmen | Semua, Bronze, Silver, Gold, Platinum | Semua | KPI, grafik bulanan, tahunan, churn per jenis |

Penjelasan definisi dipindah ke expander "Catatan & definisi" di bawah halaman, bukan
memenuhi sidebar.

### 5.2 KPI

| Kartu | Isi | Sumber | Aturan delta |
|---|---|---|---|
| K1 Omzet | Total omzet periode | `transaksi_analitik.omzet` status Selesai | Periode sama tahun sebelumnya |
| K2 Pesanan | Pesanan unik | `nunique(nomor_pesanan)` | Periode sama tahun sebelumnya |
| K3 AOV | Omzet dibagi pesanan | turunan K1 dan K2 | Periode sama tahun sebelumnya |
| K4 Churn rate | 30,0%, sub 30 dari 100 pelanggan | `churn_scores.status` | Tidak ada delta; potret 31 Okt 2026. Tint merah karena di atas ambang 15% |
| K5 Terlambat >3 hari | Persentase baris Selesai | `is_terlambat_parah` | Selisih poin persen vs periode sama tahun sebelumnya |

Kartu KPI seragam: tinggi 128px, teks tengah, shadow tipis. Kartu churn memakai tint
merah dan label status "Kritis". Penjelasan tambahan tidak ditaruh di kartu.

Warna delta: kenaikan omzet, pesanan, AOV berwarna hijau. Penurunan omzet dan pesanan
berwarna merah. Penurunan keterlambatan berwarna hijau dan diberi kata "membaik".

Nilai default Jan-Okt 2026 tanpa filter:

| KPI | Nilai | Delta |
|---|---|---|
| Omzet | Rp4.002.926.804 (tampil Rp4,00 miliar) | −8,56% vs Jan-Okt 2025 |
| Pesanan | 640 | −16,99% |
| AOV | Rp6.254.573 (tampil Rp6,25 juta) | +10,15% |
| Churn rate | 30,0%, 30 dari 100 | tetap, potret 31 Okt 2026 |
| Terlambat >3 hari | 15,22% (175 dari 1.150 baris) | −1,41 poin vs 16,63%, membaik |

Delta memakai pembanding periode yang sama tahun sebelumnya. Untuk default 2026 YTD,
pembandingnya Jan-Okt 2025. Untuk 2025 penuh, pembandingnya 2024 penuh. Untuk 2024
penuh, pembandingnya 2023 penuh.

### 5.3 Grafik

| Grafik | Data | Filter | Catatan visual |
|---|---|---|---|
| Omzet bulanan | Omzet Selesai per bulan | Periode, region, jenis, segmen | Satu garis biru pada rentang periode terpilih |
| Omzet per tahun | Omzet Selesai per tahun pada bulan yang dipilih | Periode, region, jenis, segmen | Jan-Okt untuk 2026 YTD, Jan-Des untuk 2025/2024 penuh, tahun fokus biru |
| Peta dan provinsi teratas | Omzet Selesai per provinsi | Periode, region, jenis, segmen | Satu kartu, ramp biru, provinsi tanpa data abu-abu, label `Rp658 juta` |
| Distribusi nilai pesanan | Pesanan per rentang nilai | Periode, region, jenis, segmen | Bar periode ini biru, tahun lalu abu |
| Perubahan pesanan per jenis | Pesanan unik per jenis | Periode, region, jenis, segmen | Bar penurunan merah, kenaikan biru, label jumlah dan persen |
| Churn kumulatif | `churn_rate_monthly` | Tidak ada | Satu garis kumulatif, ambang 15%, titik terakhir merah |
| Churn per jenis | `churn_scores` per jenis | Region, segmen (bukan jenis) | Merah di atas 15%, kuning 8 sampai 15%, biru di bawah 8% |
| Konsentrasi omzet | Omzet Selesai per pelanggan | Periode, region, jenis, segmen | Kurva kumulatif biru, penanda 20% pelanggan |
| Pelanggan teratas | Omzet Selesai per pelanggan | Periode, region, jenis, segmen | Tabel dengan bar porsi dan penanda di atas 10% |

Grafik dikelompokkan dengan label section: Penjualan dan Pelanggan. Grafik kosong
menampilkan pesan, bukan sumbu aneh. Kombinasi filter yang tidak punya transaksi sudah
diuji (Sumatera + Platinum).

Batas provinsi memakai geoBoundaries ADM1 Indonesia (ODbL 1.0). GeoJSON disimpan di
`data/geo/indonesia_provinsi.geojson` dan sudah dibalik arah ringnya agar terisi benar
di Plotly.

### 5.4 Catatan halaman

Tidak ada strip alert di atas KPI. Status hanya dibedakan lewat warna, tanpa label
"Kritis", "Waspada", atau "Rekomendasi". Judul grafik berupa label singkat, bukan
temuan. Definisi lengkap ada di expander Catatan & definisi dengan jarak vertikal yang
cukup dari konten di atasnya.

---

## 6. Halaman 2 : Analytics & Insights

Halaman 2 sudah berjalan dengan tab internal **Churn** dan **Forecast**. Filter region,
jenis, segmen tetap di sidebar. Filter periode disembunyikan di halaman ini karena churn
snapshot dan forecast tidak memakainya.

### 6.1 Tab Churn

| Komponen | Berkas | Kolom | Visual | Interaksi |
|---|---|---|---|---|
| Peta risiko | `churn_scores.csv` | `recency_hari`, `omzet_12`, `prob_ensamble`, `band_kuantil` | Scatter | Hover, filter pita |
| Distribusi pita | `churn_scores.csv` | `band_kuantil` | Bar | Klik pita memfilter tabel |
| Pemicu churn | `churn_drivers.csv` | `metrik`, `selisih_relatif` | Bar horizontal | Hover nilai |
| Risiko per segmen | `churn_segment_risk.csv` | `dimensi`, `kategori`, `churn_rate_historis`, `n_risiko_tinggi` | Bar atau heatmap | Pilih dimensi |
| Tabel prioritas | `churn_scores.csv` | 20 pelanggan peringkat teratas, status Aktif | Tabel | Unduh CSV |

Aturan: hanya `status = Aktif` yang punya probabilitas. Win-back dipisahkan. Jangan
menaruh churn rate dan probabilitas di satu sumbu.

### 6.2 Tab Forecast

| Komponen | Berkas | Kolom | Visual | Interaksi |
|---|---|---|---|---|
| Aktual vs ramalan | `forecast_values.csv` | `jenis`, `nilai`, `lo80`, `hi80`, `lo95`, `hi95` | Garis dan pita | Pilih seri dan model, slider horizon 1-6 |
| Perbandingan model | `forecast_metrics.csv` | `wape`, `mae`, horizon `semua` | Bar | Urut WAPE |
| Tabel ramalan | `forecast_values.csv` | `bulan`, `nilai`, `lo95`, `hi95` | Tabel 6 bulan | Unduh CSV |
| Skenario retensi | `forecast_scenario.csv` | `skenario`, `tambahan_omzet_12_bulan` | Kartu | Pilih skenario |

Aturan: default model `is_recommended = True` (SARIMA omzet dan pesanan, ensambel volume).
Hanya 6 bulan pertama yang tayang sebagai angka utama. Jangan menjumlahkan baris aktual
dan prediksi tanpa memfilter `jenis`.

### 6.3 Layout halaman 2

```
Judul halaman + keterangan periode
Tab Churn | Forecast
[KPI churn rate 30% | 70 aktif | 14 risiko tinggi | Rp575 jt]
Baris 1: scatter risiko (60%) | distribusi pita (40%)
Baris 2: pemicu churn (53%) | risiko per segmen (47%)
Baris 3: tabel 20 pelanggan prioritas + tombol unduh
```

Untuk tab Forecast:

```
[Kartu: Rp2,42 M 6 bulan | Rp4,65 M 12 bulan | WAPE 8,56% | skenario 20%]
Baris 1: aktual vs ramalan selebar penuh
Baris 2: perbandingan WAPE (50%) | tabel 6 bulan (50%)
Baris 3: pola musiman selebar penuh
Skenario retensi 10%, 20%, 30%
```

### 6.4 Kriteria selesai halaman 2 (sudah terpenuhi)

- Dua tab bisa dibuka tanpa error.
- Scatter tidak memuat pelanggan win-back.
- Tabel prioritas bisa diunduh.
- Forecast default menampilkan SARIMA dan 6 bulan.
- Angka sama dengan CSV dan tidak mencampur versi dokumen repo.

---

## 7. Implementasi yang sudah dilakukan

- [x] Menyiapkan folder proyek dan menyalin 16 CSV processed.
- [x] Membuat loader cache dan fungsi filter/KPI di `lib/data.py`.
- [x] Membuat token warna dan ambang status di `lib/tokens.py`.
- [x] Membuat CSS, komponen kartu, navigasi, dan panel di `lib/theme.py`.
- [x] Membangun sidebar filter dan header halaman 1.
- [x] Membangun lima kartu KPI seragam dengan churn rate bertint status.
- [x] Membangun grafik Plotly untuk halaman 1 dan halaman 2 dengan judul label.
- [x] Menambahkan choropleth provinsi, Pareto pelanggan, dan pola musiman.
- [x] Menambahkan distribusi nilai pesanan dan perubahan pesanan per jenis.
- [x] Memperbaiki bar tahun menjadi Jan-Okt dan churn menjadi kumulatif.
- [x] Menangani kombinasi filter kosong.
- [x] Menyeragamkan tinggi kartu KPI dan memusatkan teks.
- [x] Memutihkan semua panel grafik dan memisahkannya dengan border.
- [x] Memindahkan penjelasan ke expander "Catatan & definisi".
- [x] Menguji filter region, segmen, periode, seluruh data, dan kustom.
- [x] Menghapus peringatan `use_container_width` (memakai `width="stretch"`).

Berikutnya:

- [x] Implementasi tab Churn dan Forecast.
- [x] Navigasi dua halaman dan section Penjualan serta Pelanggan.
- [x] Simpan tangkapan layar untuk slide.
- [ ] Push ke GitHub dan deploy Streamlit Cloud.

---

## 8. Verifikasi

Angka default yang harus tetap sama setelah perubahan:

| Pemeriksaan | Nilai |
|---|---|
| Omzet Jan-Okt 2026 | Rp4.002.926.804 |
| Pesanan | 640 |
| AOV | Rp6.254.573 |
| Delta omzet vs 2025 | −8,56% |
| Delta pesanan vs 2025 | −16,99% |
| Delta AOV vs 2025 | +10,15% |
| Churn rate | 70 aktif, 30 churn, 30,0% |
| Terlambat >3 hari | 15,22% |
| Delta keterlambatan | −1,41 poin, membaik |
| Toko Bangunan | 49,1% (27 dari 55) |
| Omzet Jan-Okt 2025 | Rp4.378.000.000 (bukan Rp5,30 miliar setahun penuh) |
| Pesanan Jan-Okt 2025 | 771 |
| Pesanan <Rp2 juta | 71 ke 41, turun 42,3% |
| 20% pelanggan teratas | 44% omzet |
| 5 pelanggan teratas | 19,9% omzet |

Temuan integritas data:

- Bar tahun sebelumnya membandingkan 2026 Jan-Okt dengan 2025 setahun penuh. Angka itu
  terlihat turun 24,5%, berbeda dari KPI -8,56%. Default 2026 YTD sekarang memakai Jan-Okt.
  Filter 2025 penuh dan 2024 penuh tetap memakai Jan-Des agar pilihan user tidak terpotong.
- Deret churn sebelumnya diberi judul "bulanan", padahal `n_churn` kumulatif dari 1 ke 30
  dan denominator 45 ke 100. Nilai akhir 30/100 sama dengan snapshot 30%.
- Penurunan pesanan terkonsentrasi di Toko Bangunan: 257 ke 198, atau 59 dari 131 pesanan
  yang hilang. Ini deskriptif, bukan bukti kausal.
- AOV naik karena pesanan kecil berkurang, bukan bukti pelanggan kecil churn.

Uji filter yang sudah dilakukan:

- Region Sulawesi: omzet Rp683,15 juta, 122 pesanan, snapshot 14 aktif 0 churn.
- Periode 2025 penuh: delta terhadap 2024 penuh, grafik bulanan Jan-Des, snapshot tetap.
- Periode 2024 penuh: delta terhadap 2023 penuh, grafik bulanan Jan-Des, snapshot tetap.
- Seluruh data: omzet Rp38,41 miliar, tanpa delta.
- Sumatera + Platinum: tidak ada transaksi, pesan kosong muncul, tidak error.

---

## 9. Menjalankan dan deploy

Lokal:

```bash
cd "/home/prayudahlah/Documents/College-Assignments/04. Semester 5/6. BI/Project/dashboard"
.venv/bin/streamlit run app.py
```

Deploy Streamlit Community Cloud:

1. Jadikan folder `dashboard/` sebagai root repo (paling aman untuk `requirements.txt`).
2. Push repo publik. Pastikan folder `data/` ikut, bukan di-gitignore.
3. New app, pilih repo dan branch, main file `app.py`, Python 3.13.
4. Deploy, uji filter, salin URL ke PPT.

Catatan: kalau dashboard dimasukkan ke repo yang root-nya bukan folder ini, letakkan
`requirements.txt` di root repo agar dependensi terbaca.

---

## 10. Risiko dan keputusan

1. **Versi CSV vs dokumen repo.** Halaman 1 memakai CSV 23 November. Metrik model
   halaman 2 nanti juga harus dari CSV yang sama. Jangan mencampur angka 0,886 dan 0,878.
2. **2026 parsial.** Filter 2026 memakai label YTD (Jan-Okt). Filter 2025 dan 2024
   memakai setahun penuh (Jan-Des), dan grafik tahunan mengikuti bulan yang dipilih.
3. **Snapshot bukan periode.** Kartu churn memakai label "Churn rate" dengan potret
   31 Oktober 2026, dan tren churn diberi keterangan tingkat perusahaan.
4. **Forecast tingkat perusahaan.** Jangan menawarkan filter region untuk forecast.
5. **Google Fonts.** Butuh internet saat memuat halaman. Fallback sans-serif tetap aman.
6. **Ukuran data.** Sekitar 4,2 MB, aman untuk GitHub dan Streamlit Cloud.
7. **Halaman 2 memakai data CSV yang sama.** Jangan mencampur metrik dari dokumen repo.
