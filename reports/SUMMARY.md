# Laporan Health Check Scraper

- Waktu: 2026-12-14 22:04 WIB (durasi 88.5 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-12 s/d 2026-12-14, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 2.24s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.82s |  |
| Detik | 🔴 http_error | 0 | -% | -% | -% | 1 (1) | 51.32s | Semua request gagal: {'ConnectionError': 1} |
| Kompas | 🟡 menurun | 20 | 100.0% | 0.0% | 100.0% | 4 (0) | 10.06s | Hanya 0.0% tanggal dalam rentang |
| Republika | 🟡 menurun | 25 | 100.0% | 48.0% | 100.0% | 4 (0) | 8.34s | Hanya 48.0% tanggal dalam rentang; 4.0% tanggal di masa depan (salah parse / zona waktu) |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 2.28s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 106 | 100.0% | 20.8% | 0.0% | 13 (0) | 8.55s | Hanya 20.8% tanggal dalam rentang; Isi artikel berhasil diambil hanya 0.0% |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.25s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.67s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
