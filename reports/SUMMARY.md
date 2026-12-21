# Laporan Health Check Scraper

- Waktu: 2026-12-21 13:41 WIB (durasi 47.7 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-19 s/d 2026-12-21, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.72s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.9s |  |
| Detik | ✅ ok | 11 | 100.0% | 100.0% | 100.0% | 4 (0) | 8.24s |  |
| Kompas | 🟡 menurun | 20 | 100.0% | 0.0% | 100.0% | 4 (0) | 8.07s | Hanya 0.0% tanggal dalam rentang |
| Republika | 🟡 menurun | 8 | 100.0% | 62.5% | 0.0% | 4 (0) | 8.93s | Hanya 62.5% tanggal dalam rentang; Isi artikel berhasil diambil hanya 0.0% |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.93s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 117 | 100.0% | 23.9% | 0.0% | 13 (0) | 8.56s | Hanya 23.9% tanggal dalam rentang; Isi artikel berhasil diambil hanya 0.0% |
| Tempo.co | 🟡 menurun | 8 | 100.0% | 100.0% | 0.0% | 5 (4) | 6.9s | 4 request terlihat diblokir; Isi artikel berhasil diambil hanya 0.0% |
| The Conversation | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.48s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
