# Laporan Health Check Scraper

- Waktu: 2026-11-30 10:59 WIB (durasi 81.9 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-11-28 s/d 2026-11-30, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.58s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.91s |  |
| Detik | 🟡 menurun | 12 | 100.0% | 100.0% | 66.7% | 4 (0) | 43.87s | Isi artikel berhasil diambil hanya 66.7% |
| Kompas | 🟡 menurun | 20 | 100.0% | 5.0% | 66.7% | 4 (0) | 10.22s | Hanya 5.0% tanggal dalam rentang; Isi artikel berhasil diambil hanya 66.7% |
| Republika | 🟡 menurun | 14 | 100.0% | 57.1% | 100.0% | 4 (0) | 8.41s | Hanya 57.1% tanggal dalam rentang |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 2.12s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 131 | 100.0% | 44.3% | 100.0% | 13 (0) | 9.52s | Hanya 44.3% tanggal dalam rentang |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.37s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.92s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
