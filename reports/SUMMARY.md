# Laporan Health Check Scraper

- Waktu: 2026-12-08 15:02 WIB (durasi 120.3 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-06 s/d 2026-12-08, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.22s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 2.3s |  |
| Detik | 🟡 menurun | 12 | 100.0% | 100.0% | 33.3% | 4 (1) | 82.51s | Isi artikel berhasil diambil hanya 33.3% |
| Kompas | 🟡 menurun | 20 | 100.0% | 0.0% | 100.0% | 4 (0) | 8.18s | Hanya 0.0% tanggal dalam rentang |
| Republika | 🟡 menurun | 20 | 100.0% | 70.0% | 100.0% | 4 (0) | 7.89s | Hanya 70.0% tanggal dalam rentang; 25.0% tanggal di masa depan (salah parse / zona waktu) |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.97s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 126 | 100.0% | 28.6% | 100.0% | 13 (0) | 10.71s | Hanya 28.6% tanggal dalam rentang |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.61s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 1 | 100.0% | 100.0% | 0.0% | 2 (0) | 2.94s | Isi artikel berhasil diambil hanya 0.0% |
