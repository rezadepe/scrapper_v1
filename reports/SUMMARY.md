# Laporan Health Check Scraper

- Waktu: 2026-12-21 08:52 WIB (durasi 102.9 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-19 s/d 2026-12-21, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.4s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.88s |  |
| Detik | ✅ ok | 11 | 100.0% | 100.0% | 100.0% | 4 (0) | 66.54s |  |
| Kompas | 🟡 menurun | 20 | 100.0% | 0.0% | 100.0% | 4 (0) | 8.71s | Hanya 0.0% tanggal dalam rentang |
| Republika | 🟡 menurun | 8 | 100.0% | 62.5% | 0.0% | 4 (0) | 8.64s | Hanya 62.5% tanggal dalam rentang; 12.5% tanggal di masa depan (salah parse / zona waktu); Isi artikel berhasil diambil hanya 0.0% |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 2.4s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 112 | 100.0% | 19.6% | 0.0% | 13 (0) | 8.89s | Hanya 19.6% tanggal dalam rentang; Isi artikel berhasil diambil hanya 0.0% |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.73s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.7s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
