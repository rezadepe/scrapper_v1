# Laporan Health Check Scraper

- Waktu: 2026-12-20 08:43 WIB (durasi 49.5 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-18 s/d 2026-12-20, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.35s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.91s |  |
| Detik | ✅ ok | 11 | 100.0% | 100.0% | 100.0% | 4 (0) | 8.55s |  |
| Kompas | 🟡 menurun | 20 | 100.0% | 5.0% | 100.0% | 4 (0) | 10.36s | Hanya 5.0% tanggal dalam rentang |
| Republika | ✅ ok | 11 | 100.0% | 100.0% | 100.0% | 4 (0) | 8.34s |  |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 2.25s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 112 | 100.0% | 21.4% | 0.0% | 13 (0) | 11.05s | Hanya 21.4% tanggal dalam rentang; Isi artikel berhasil diambil hanya 0.0% |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.15s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 1 | 100.0% | 100.0% | 0.0% | 2 (0) | 3.58s | Isi artikel berhasil diambil hanya 0.0% |
