# Laporan Health Check Scraper

- Waktu: 2026-12-22 10:43 WIB (durasi 93.1 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-20 s/d 2026-12-22, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.52s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 2.04s |  |
| Detik | 🔴 http_error | 0 | -% | -% | -% | 1 (1) | 51.28s | Semua request gagal: {'ConnectionError': 1} |
| Kompas | 🟡 menurun | 20 | 100.0% | 10.0% | 100.0% | 4 (0) | 10.77s | Hanya 10.0% tanggal dalam rentang |
| Republika | 🟡 menurun | 6 | 100.0% | 50.0% | 0.0% | 4 (0) | 8.39s | Hanya 50.0% tanggal dalam rentang; Isi artikel berhasil diambil hanya 0.0% |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 2.3s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 114 | 100.0% | 23.7% | 0.0% | 13 (0) | 8.79s | Hanya 23.7% tanggal dalam rentang; Isi artikel berhasil diambil hanya 0.0% |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.08s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 3 | 100.0% | 100.0% | 0.0% | 4 (0) | 5.94s | Isi artikel berhasil diambil hanya 0.0% |
