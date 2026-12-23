# Laporan Health Check Scraper

- Waktu: 2026-12-23 10:08 WIB (durasi 40.8 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-21 s/d 2026-12-23, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.44s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.66s |  |
| Detik | ✅ ok | 12 | 100.0% | 100.0% | 100.0% | 4 (0) | 9.41s |  |
| Kompas | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.21s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Republika | 🟡 menurun | 17 | 100.0% | 41.2% | 0.0% | 4 (0) | 9.02s | Hanya 41.2% tanggal dalam rentang; Isi artikel berhasil diambil hanya 0.0% |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.81s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 112 | 100.0% | 25.0% | 0.0% | 13 (0) | 9.23s | Hanya 25.0% tanggal dalam rentang; Isi artikel berhasil diambil hanya 0.0% |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 1.97s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 5 | 100.0% | 100.0% | 0.0% | 4 (0) | 5.07s | Isi artikel berhasil diambil hanya 0.0% |
