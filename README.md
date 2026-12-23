# Scraper Berita Indonesia

Dua aplikasi Streamlit di atas satu mesin scraper.

| Bagian | Isi |
|---|---|
| `app.py` | Aplikasi utama: pencarian cepat, dashboard, PDF, watchlist |
| `app_monitoring.py` | Media monitoring: kamus topik/aktor/institusi, tier, koreksi manual, filter, ekspor Excel & PowerPoint |
| `scraper_engine/` | Mesin scraper, tidak bergantung pada Streamlit |
| `monitoring/` | Logika dan ekspor untuk `app_monitoring.py` |
| `qa/`, `tests/` | Health check live, benchmark, dan unit test |

## Menjalankan

```bash
pip install -r requirements.txt
streamlit run app.py              # atau app_monitoring.py
```

Di Streamlit Cloud, buat aplikasi kedua dari repo yang sama dengan *Main file path* `app_monitoring.py`.
Aplikasi itu tidak membutuhkan secrets.

## Cara kerja mesin

- Semua waktu adalah **WIB**, apa pun jam servernya. Tanggal yang tidak dikenali menjadi kosong, tidak pernah ditebak.
- Jeda diatur **per situs** (0,8-1,2 detik). Situs berbeda diambil bersamaan, satu situs tetap satu per satu.
- Setiap sumber melaporkan statusnya: berhasil, 0 artikel, ditolak situs, koneksi gagal, situs error, atau struktur berubah.
- Isi artikel dicari lewat tiga lapis: selector khusus, `itemprop=articleBody`, lalu tebakan wadah paragraf terbesar.
- Kegagalan dicatat sebagai status, tidak pernah masuk ke kolom isi.

## Keterbatasan yang perlu diketahui

- **Tempo.co** hampir selalu menolak server luar negeri (HTTP 403), termasuk Streamlit Cloud.
- **Kompas** sesekali menjawab dengan tantangan bot (HTTP 202). Coba lagi beberapa menit kemudian.
- **Kumparan, Tribunnews, Suara.com** dibaca dari news sitemap: hanya berita beberapa hari terakhir, dicocokkan ke judul dan kata kunci redaksi.
- **Liputan6** dibaca dari halaman tag, jadi yang muncul adalah artikel yang diberi tag itu oleh redaksi.
- **Antara** terbaru dulu, 15 per halaman, tanpa filter tanggal. Untuk kata kunci umum dan rentang panjang, naikkan jumlah halaman.
- Halaman video dan foto tetap terdaftar, tapi tidak punya isi.
- Sentimen memakai kamus kata, bukan AI.

## Menambah sumber

1. Buka `robots.txt` situsnya. Kalau ada news sitemap, cukup tambah satu entri `_dari_sitemap(...)` di `SUMBER` (`scraper_engine/sumber.py`).
2. Kalau tidak, tulis satu fungsi meniru yang sudah ada, lalu daftarkan di `SUMBER`.
3. Tambah selector isi di `scraper_engine/konten.py` dan tier usulan di `monitoring/model.py`.
4. Cek dengan `python -m qa.health_check --sumber "Nama"`.

## QA otomatis (GitHub Actions)

- **Setiap push**: unit test, tanpa internet.
- **Setiap hari sekitar 05.40 WIB**: health check live. Setiap Senin ditambah benchmark. Jadwal GitHub bisa terlambat beberapa jam.
- Laporan ada di branch `qa-reports`, folder `reports/`, dan di halaman ringkasan setiap run.
- Kalau sebuah sumber yang tadinya sehat gagal dua kali berturut-turut, run menjadi merah dan GitHub mengirim email. Cukup sekali per kejadian.
- Laporan sumber yang gagal memuat `sidik` struktur halamannya, sehingga selector baru bisa ditentukan dari laporan.

```bash
pip install -r qa/requirements-qa.txt
python -m pytest
python -m qa.health_check --label laptop
python -m qa.benchmark --skenario cepat default_app
```
