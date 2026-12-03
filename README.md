# Dashboard BI 2026 : Graha Material

Dashboard Streamlit dua halaman untuk Proyek 2 Business Intelligence.
Halaman 1 (Business Overview) dan halaman 2 (Analytics & Insights) sudah berjalan dan tersambung ke CSV.

## Menjalankan

```bash
cd "/home/prayudahlah/Documents/College-Assignments/04. Semester 5/6. BI/Project/dashboard"
.venv/bin/streamlit run app.py
```

Buka `http://localhost:8501`.

Jika membuat environment baru:

```bash
/opt/miniconda3/bin/python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py
```

## Struktur

| Path | Isi |
|---|---|
| `app.py` | Navigasi dan halaman 1 |
| `lib/data.py` | Loader cache, filter, KPI, agregasi, format angka |
| `lib/tokens.py` | Token warna dan ambang status |
| `lib/theme.py` | CSS, komponen HTML, kartu, navigasi, panel |
| `lib/charts.py` | Konfigurasi Plotly dan layout dasar |
| `lib/insights.py` | Halaman 2, tab Churn dan Forecast |
| `data/` | 16 CSV hasil olahan dan 1 GeoJSON provinsi |
| `data/geo/` | Batas provinsi untuk choropleth |
| `BUILD_PLAN.md` | Rencana build lengkap dan status implementasi |

## Sumber data

Data sintetis PT Graha Material Nusantara (seed 42). Bukan data perusahaan nyata.
Dashboard memakai CSV di `dashboard/data`, bukan `data/cleaned`, karena kolom `omzet`
sudah terkoreksi dari bug parsing ribuan.

Aturan utama:

- Omzet hanya status `Selesai`, memakai kolom `omzet`.
- Pesanan memakai `nunique(nomor_pesanan)`.
- 2026 hanya Januari sampai Oktober.
- Default 2026 YTD memakai Januari-Oktober. Filter 2025 penuh dan 2024 penuh memakai
  Januari-Desember.
- Churn rate adalah potret 31 Oktober 2026 dan tidak ikut filter periode.
- Deret churn bulanan adalah churn kumulatif, bukan churn rate per bulan.
- Tren churn dan forecast adalah tingkat perusahaan.
- Choropleth memakai 13 provinsi yang ada di data. Provinsi lain ditampilkan abu-abu,
  bukan nol.
- Batas provinsi dari geoBoundaries ADM1 Indonesia, lisensi ODbL 1.0.

Catatan integritas data:

- Sebelum revisi, bar 2026 (10 bulan) dibandingkan dengan 2025 (12 bulan), sehingga
  terlihat turun 24,5%. KPI memakai Jan-Okt 2025 dan menunjukkan -8,56%. Default
  2026 YTD sekarang memakai Jan-Okt, sedangkan filter 2025 dan 2024 penuh memakai
  Jan-Des agar pilihan user tetap utuh.
- Sebelum revisi, grafik churn berjudul "bulanan" padahal `n_churn` naik monoton dari
  1 ke 30 dan denominator 45 ke 100. Nilai akhir 30/100 sama dengan snapshot 30%.

## Halaman

- **Business Overview**: lima KPI, section Penjualan (omzet bulanan, omzet per tahun mengikuti rentang, choropleth provinsi dan provinsi teratas, distribusi nilai pesanan, perubahan pesanan per jenis), section Pelanggan (churn kumulatif, churn per jenis, kurva konsentrasi, pelanggan teratas).
- **Analytics & Insights**: tab Churn (churn rate, peta risiko, pita risiko, pemicu, per segmen, 20 pelanggan prioritas) dan tab Forecast (aktual vs ramalan, WAPE, tabel 6 bulan, pola musiman, skenario retensi).

## Tampilan

- Latar abu dingin `#F4F6F9`, kartu putih `#FFFFFF`, border `#E2E6EC`.
- Biru `#2B5C8F` untuk data fokus, abu `#B6C0CE` untuk pembanding.
- Merah `#D92D20` hanya untuk status kritis, hijau `#0E8F63` untuk membaik, amber `#E8A100` untuk waspada.
- Oranye `#D4601F` hanya untuk logo.
- Inter untuk teks, Space Grotesk untuk judul dan angka.
- Navigasi halaman ada di sidebar, di atas filter, dengan tombol selebar sidebar.
- KPI seragam dan minimal, penjelasan ada di expander.
- Judul grafik berupa label singkat, tanpa teks penjelas tambahan.
- Omzet bulanan berupa satu garis pada rentang periode terpilih.
- Kartu dalam satu baris memakai tinggi yang sama.
- Semua panel putih di atas latar abu dingin, dipisah border dan shadow tipis.

## Deploy

Repo: https://github.com/prayudahlah/graha-material-bi (private).
Branch: `main`. Main file: `app.py`.

Repo sudah berisi `app.py`, `lib/`, `data/` termasuk `data/geo/`, `.streamlit/config.toml`,
`requirements.txt`, `runtime.txt`, `README.md`, `BUILD_PLAN.md`, dan screenshot.

Jangan commit `.venv/`, `__pycache__/`, `*.pyc`, atau `.streamlit/secrets.toml`.

Untuk perubahan berikutnya:

```bash
cd "/home/prayudahlah/Documents/College-Assignments/04. Semester 5/6. BI/Project/dashboard"
git add app.py lib data .streamlit requirements.txt runtime.txt README.md BUILD_PLAN.md .gitignore screenshots
git commit -S -m "feat: perbarui dashboard BI"
git push
```

Langkah Streamlit Community Cloud:

1. Buka https://share.streamlit.io dan login dengan GitHub.
2. Pilih **New app**, lalu pilih repo `prayudahlah/graha-material-bi`, branch `main`,
   dan main file `app.py`.
3. Karena repo private, setujui akses GitHub yang diminta Streamlit Cloud.
4. Python mengikuti `runtime.txt` (`python-3.13`). Jika platform belum mendukung 3.13,
   ubah isi `runtime.txt` menjadi `python-3.12` lalu push ulang.
5. Deploy dan tunggu build selesai.
6. Uji halaman 1, halaman 2, filter, peta, dan unduhan CSV.

Tidak ada secret atau API key yang dibutuhkan. Ukuran data sekitar 4,2 MB, jauh di
bawah batas GitHub dan Streamlit Cloud.
