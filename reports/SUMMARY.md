# Laporan Health Check Scraper

- Waktu: 2026-12-01 18:34 WIB (durasi 92.9 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-11-29 s/d 2026-12-01, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.64s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.59s |  |
| Detik | 🔴 http_error | 0 | -% | -% | -% | 1 (1) | 51.56s | Semua request gagal: {'ConnectionError': 1} |
| Kompas | 🟡 menurun | 20 | 100.0% | 15.0% | 66.7% | 4 (0) | 10.34s | Hanya 15.0% tanggal dalam rentang; Isi artikel berhasil diambil hanya 66.7% |
| Republika | 🟡 menurun | 21 | 100.0% | 47.6% | 100.0% | 4 (0) | 8.9s | Hanya 47.6% tanggal dalam rentang; 52.4% tanggal di masa depan (salah parse / zona waktu) |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 3.65s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 126 | 100.0% | 38.1% | 100.0% | 13 (0) | 8.88s | Hanya 38.1% tanggal dalam rentang |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.48s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 2 | 100.0% | 100.0% | 0.0% | 3 (0) | 3.84s | Isi artikel berhasil diambil hanya 0.0% |
