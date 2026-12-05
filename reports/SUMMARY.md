# Laporan Health Check Scraper

- Waktu: 2026-12-05 11:08 WIB (durasi 39.9 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-03 s/d 2026-12-05, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.4s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.72s |  |
| Detik | ✅ ok | 12 | 100.0% | 100.0% | 100.0% | 4 (0) | 9.75s |  |
| Kompas | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.32s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Republika | ✅ ok | 25 | 100.0% | 100.0% | 100.0% | 4 (0) | 6.89s |  |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.88s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 70 | 100.0% | 37.1% | 100.0% | 13 (0) | 9.2s | Hanya 37.1% tanggal dalam rentang |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.54s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 3 | 100.0% | 100.0% | 0.0% | 4 (0) | 5.25s | Isi artikel berhasil diambil hanya 0.0% |
