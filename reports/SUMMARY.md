# Laporan Health Check Scraper

- Waktu: 2026-12-13 16:55 WIB (durasi 85.5 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-11 s/d 2026-12-13, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.91s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.57s |  |
| Detik | ✅ ok | 11 | 100.0% | 100.0% | 100.0% | 4 (0) | 42.93s |  |
| Kompas | 🟡 menurun | 20 | 100.0% | 0.0% | 100.0% | 4 (0) | 9.12s | Hanya 0.0% tanggal dalam rentang |
| Republika | ✅ ok | 19 | 100.0% | 100.0% | 100.0% | 4 (0) | 9.95s |  |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 2.35s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 120 | 100.0% | 28.3% | 0.0% | 13 (0) | 8.44s | Hanya 28.3% tanggal dalam rentang; Isi artikel berhasil diambil hanya 0.0% |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.83s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 4 | 100.0% | 100.0% | 0.0% | 4 (0) | 6.37s | Isi artikel berhasil diambil hanya 0.0% |
