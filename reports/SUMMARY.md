# Laporan Health Check Scraper

- Waktu: 2026-12-12 19:12 WIB (durasi 48.0 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-10 s/d 2026-12-12, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.44s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 2.02s |  |
| Detik | 🟡 menurun | 11 | 100.0% | 100.0% | 66.7% | 4 (0) | 8.82s | Isi artikel berhasil diambil hanya 66.7% |
| Kompas | 🟡 menurun | 20 | 100.0% | 0.0% | 100.0% | 4 (0) | 9.36s | Hanya 0.0% tanggal dalam rentang |
| Republika | ✅ ok | 21 | 100.0% | 100.0% | 100.0% | 4 (0) | 7.02s |  |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 2.38s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 123 | 100.0% | 31.7% | 0.0% | 13 (0) | 9.66s | Hanya 31.7% tanggal dalam rentang; Isi artikel berhasil diambil hanya 0.0% |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.13s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 5 | 100.0% | 100.0% | 0.0% | 4 (0) | 5.17s | Isi artikel berhasil diambil hanya 0.0% |
