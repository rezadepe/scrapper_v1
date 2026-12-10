# Laporan Health Check Scraper

- Waktu: 2026-12-10 18:08 WIB (durasi 107.0 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-08 s/d 2026-12-10, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.63s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 2.3s |  |
| Detik | ✅ ok | 12 | 100.0% | 100.0% | 100.0% | 4 (0) | 70.18s |  |
| Kompas | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.08s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Republika | 🟡 menurun | 24 | 100.0% | 75.0% | 100.0% | 4 (0) | 10.14s | Hanya 75.0% tanggal dalam rentang; 16.7% tanggal di masa depan (salah parse / zona waktu) |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.88s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 119 | 100.0% | 23.5% | 0.0% | 13 (0) | 11.07s | Hanya 23.5% tanggal dalam rentang; Isi artikel berhasil diambil hanya 0.0% |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.91s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 4 | 100.0% | 100.0% | 0.0% | 4 (0) | 5.85s | Isi artikel berhasil diambil hanya 0.0% |
