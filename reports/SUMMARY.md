# Laporan Health Check Scraper

- Waktu: 2026-12-06 10:44 WIB (durasi 90.8 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-04 s/d 2026-12-06, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 2.61s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.43s |  |
| Detik | 🔴 http_error | 0 | -% | -% | -% | 1 (1) | 51.53s | Semua request gagal: {'ConnectionError': 1} |
| Kompas | 🟡 menurun | 20 | 100.0% | 5.0% | 100.0% | 4 (0) | 8.2s | Hanya 5.0% tanggal dalam rentang |
| Republika | ✅ ok | 21 | 100.0% | 100.0% | 100.0% | 4 (0) | 9.95s |  |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.75s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 118 | 100.0% | 22.0% | 100.0% | 13 (0) | 9.6s | Hanya 22.0% tanggal dalam rentang |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.4s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 1 | 100.0% | 100.0% | 0.0% | 2 (0) | 3.36s | Isi artikel berhasil diambil hanya 0.0% |
