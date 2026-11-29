# Laporan Health Check Scraper

- Waktu: 2026-11-29 10:32 WIB (durasi 84.9 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-11-27 s/d 2026-11-29, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.41s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.59s |  |
| Detik | 🔴 http_error | 0 | -% | -% | -% | 1 (1) | 51.87s | Semua request gagal: {'ConnectionError': 1} |
| Kompas | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.16s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Republika | ✅ ok | 16 | 100.0% | 100.0% | 100.0% | 4 (0) | 9.53s |  |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.88s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 123 | 100.0% | 38.2% | 100.0% | 13 (0) | 9.36s | Hanya 38.2% tanggal dalam rentang |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.66s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 3 | 100.0% | 100.0% | 0.0% | 4 (0) | 5.41s | Isi artikel berhasil diambil hanya 0.0% |
