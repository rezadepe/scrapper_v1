# Laporan Health Check Scraper

- Waktu: 2026-12-09 14:31 WIB (durasi 123.4 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-07 s/d 2026-12-09, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.75s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.52s |  |
| Detik | 🟡 menurun | 12 | 100.0% | 100.0% | 66.7% | 4 (1) | 82.01s | Isi artikel berhasil diambil hanya 66.7% |
| Kompas | 🟡 menurun | 20 | 100.0% | 5.0% | 100.0% | 4 (0) | 10.6s | Hanya 5.0% tanggal dalam rentang |
| Republika | 🟡 menurun | 25 | 100.0% | 60.0% | 100.0% | 4 (0) | 7.5s | Hanya 60.0% tanggal dalam rentang; 12.0% tanggal di masa depan (salah parse / zona waktu) |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 2.07s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 119 | 100.0% | 25.2% | 0.0% | 13 (0) | 9.47s | Hanya 25.2% tanggal dalam rentang; Isi artikel berhasil diambil hanya 0.0% |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.85s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 3 | 100.0% | 100.0% | 0.0% | 4 (0) | 5.6s | Isi artikel berhasil diambil hanya 0.0% |
