# Scraper Berita Indonesia

Dua aplikasi Streamlit di atas satu mesin scraper.

| Bagian | Isi |
|---|---|
| `app.py` | Aplikasi utama: pencarian cepat, dashboard, PDF, watchlist |
| `app_monitoring.py` | Media monitoring: kamus topik/aktor/institusi, tier, koreksi manual, filter, ekspor Excel & PowerPoint |
| `scraper_engine/` | Mesin scraper, tidak bergantung pada Streamlit |
| `monitoring/` | Logika dan ekspor untuk `app_monitoring.py` |
| `qa/`, `tests/` | Health check live, benchmark, dan unit test |
| `mulai_mac.command` | Menjalankan `app_monitoring.py` di Mac tanpa mengatur Python sendiri |

Sumber (19): CNBC Indonesia, CNN Indonesia, Detik, Kompas, Republika, Liputan6, Kumparan, Tempo.co, The Conversation,
Antara, Tribunnews, Suara.com, Jawa Pos, TVOne, Metro TV, Media Indonesia, Katadata, Bisnis.com, Tirto.

## Menjalankan

```bash
pip install -r requirements.txt
streamlit run app.py              # atau app_monitoring.py
```

Di Streamlit Cloud, buat aplikasi kedua dari repo yang sama dengan *Main file path* `app_monitoring.py`.
Aplikasi itu tidak membutuhkan secrets.

### Di Mac sendiri

Kompas, Tempo, dan Tribunnews menolak server cloud, tapi normal dari koneksi biasa di Indonesia. Untuk ketiganya, jalankan dari Mac:

1. Unduh repo ini (**Code > Download ZIP**, lalu buka ZIP-nya) atau `git clone`.
2. Buka Terminal, ketik `bash ` (dengan spasi), seret file `mulai_mac.command` ke jendela Terminal, tekan Enter.
   Kalau repo diambil dengan `git clone`, file itu biasanya juga bisa diklik dua kali.
3. Pertama kali butuh beberapa menit untuk memasang paket ke folder `.venv`. Berikutnya langsung jalan.

Butuh Python 3.10 atau lebih baru; kalau belum ada, skrip akan memberi tahu cara memasangnya. Aplikasi hanya bisa dibuka dari Mac itu sendiri.
Untuk memeriksa semua sumber dari koneksi Mac: `bash mulai_mac.command cek`. Laporannya di `reports/SUMMARY.md`.

**Memindahkan hasil ke aplikasi cloud:** klik **Simpan proyek** di aplikasi Mac, lalu unggah file JSON-nya lewat **Buka proyek**
di aplikasi cloud. Artikel, kamus, tier, dan koreksi ikut terbawa, dan **menggantikan** isi sesi cloud yang sedang terbuka.
Pakai versi repo yang sama di keduanya.

## Cara kerja mesin

- Semua waktu adalah **WIB**, apa pun jam servernya. Tanggal yang tidak dikenali menjadi kosong, tidak pernah ditebak.
- Jeda diatur **per situs** (0,8-1,2 detik). Situs berbeda diambil bersamaan, satu situs tetap satu per satu.
- Setiap sumber melaporkan statusnya: berhasil, 0 artikel, ditolak situs, koneksi gagal, situs error, atau struktur berubah.
- Isi artikel dicari lewat tiga lapis: selector khusus, `itemprop=articleBody`, lalu tebakan wadah paragraf terbesar.
- Kegagalan dicatat sebagai status, tidak pernah masuk ke kolom isi.

## Keterbatasan yang perlu diketahui

- **Tempo.co dan Tribunnews** menolak server cloud (HTTP 403), termasuk Streamlit Cloud. Jalankan dari komputer di Indonesia.
- **Kompas** menjawab server cloud dengan tantangan bot (HTTP 202). Aplikasi tidak mencoba melewatinya, tapi membaca news sitemap yang
  tercantum di `robots.txt` Kompas kalau ada: hanya berita terbaru, dicocokkan ke judul saja, dan laporan mengatakannya.
  Kalau itu juga ditolak, laporan memuat penolakan aslinya. Pencarian lengkap tersedia dari komputer di Indonesia.
- **Kumparan, Tribunnews, Suara.com, TVOne, Metro TV, Media Indonesia, Katadata, Bisnis.com** dibaca dari news sitemap: hanya berita
  beberapa hari terakhir, dicocokkan ke judul dan kata kunci redaksi.
- **Tirto** dibaca dari sitemap biasa (sekitar 3 hari) yang hanya berisi link dan tanggal. Pencocokan memakai kata-kata di link; judul asli
  baru didapat ketika isi artikel diambil. Jam terbit tidak tersedia: 00:00 hanya pengisi, dan ditandai di kolom catatan.
- **Bisnis.com** belum pernah diperiksa langsung, baru dari `robots.txt`-nya. Lihat hasil health check sebelum mengandalkannya.
- **Jawa Pos** tidak punya filter tanggal, 20 artikel per halaman. Untuk rentang yang lebih lama, naikkan jumlah halaman.
- **Kontan** sengaja tidak disertakan: `robots.txt` dan ketentuannya melarang pengambilan otomatis tanpa izin tertulis.
- **Liputan6** dibaca dari halaman tag, jadi yang muncul adalah artikel yang diberi tag itu oleh redaksi. Kalau tag-nya tidak ada atau
  tidak punya berita di rentang yang diminta, dicari di indeks harian (judul saja, sebatas jumlah halaman).
- **Antara** terbaru dulu, 15 per halaman, tanpa filter tanggal. Untuk kata kunci umum dan rentang panjang, naikkan jumlah halaman.
- Halaman video dan foto tetap terdaftar, tapi tidak punya isi.
- Sentimen memakai kamus kata, bukan AI.

## Menambah sumber

1. Buka `robots.txt` situsnya. Kalau ada news sitemap, cukup tambah satu entri `_dari_sitemap(...)` di `SUMBER` (`scraper_engine/sumber.py`).
   Kalau alamat sitemap-nya berubah-ubah dan hanya ada di sebuah indeks, pakai `_dari_indeks(...)`. Jangan mengambil jalur yang dilarang.
2. Kalau tidak, tulis satu fungsi meniru yang sudah ada, lalu daftarkan di `SUMBER`.
3. Tambah selector isi di `scraper_engine/konten.py` dan tier usulan di `monitoring/model.py`.
4. Cek dengan `python -m qa.health_check --sumber "Nama"`.

## QA otomatis (GitHub Actions)

- **Setiap push**: unit test, tanpa internet.
- **Setiap hari sekitar 05.40 WIB**: health check live. Setiap Senin ditambah benchmark. Jadwal GitHub bisa terlambat beberapa jam.
- Laporan ada di branch `qa-reports`, folder `reports/`, dan di halaman ringkasan setiap run.
- Kalau sebuah sumber yang tadinya sehat gagal dua kali berturut-turut, run menjadi merah dan GitHub mengirim email. Cukup sekali per kejadian.
- Laporan sumber yang gagal, atau yang isinya masih memakai tebakan, memuat `sidik` struktur halamannya, sehingga selector baru bisa ditentukan dari laporan.

```bash
pip install -r qa/requirements-qa.txt
python -m pytest
python -m qa.health_check --label laptop
python -m qa.benchmark --skenario cepat default_app
```
