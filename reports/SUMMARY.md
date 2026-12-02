# Laporan Health Check Scraper

- Waktu: 2026-12-03 01:03 WIB (durasi 86.3 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-01 s/d 2026-12-03, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.27s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 2.91s |  |
| Detik | 🔴 http_error | 0 | -% | -% | -% | 1 (1) | 51.22s | Semua request gagal: {'ConnectionError': 1} |
| Kompas | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.21s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Republika | 🟡 menurun | 13 | 100.0% | 69.2% | 100.0% | 4 (0) | 9.42s | Hanya 69.2% tanggal dalam rentang; 30.8% tanggal di masa depan (salah parse / zona waktu) |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 2.16s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 118 | 100.0% | 28.8% | 100.0% | 13 (0) | 10.21s | Hanya 28.8% tanggal dalam rentang |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.2s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 4 | 100.0% | 100.0% | 0.0% | 4 (0) | 5.75s | Isi artikel berhasil diambil hanya 0.0% |
