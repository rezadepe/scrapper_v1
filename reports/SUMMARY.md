# Laporan Health Check Scraper

- Waktu: 2026-11-30 16:17 WIB (durasi 49.9 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-11-28 s/d 2026-11-30, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.97s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.82s |  |
| Detik | ✅ ok | 12 | 100.0% | 100.0% | 100.0% | 4 (0) | 11.22s |  |
| Kompas | 🟡 menurun | 20 | 100.0% | 5.0% | 66.7% | 4 (0) | 10.97s | Hanya 5.0% tanggal dalam rentang; Isi artikel berhasil diambil hanya 66.7% |
| Republika | 🟡 menurun | 16 | 100.0% | 56.2% | 100.0% | 4 (0) | 8.49s | Hanya 56.2% tanggal dalam rentang |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 2.12s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 130 | 100.0% | 43.8% | 100.0% | 13 (0) | 8.88s | Hanya 43.8% tanggal dalam rentang |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.61s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.84s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
