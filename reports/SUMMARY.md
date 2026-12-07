# Laporan Health Check Scraper

- Waktu: 2026-12-07 16:16 WIB (durasi 161.0 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-05 s/d 2026-12-07, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.52s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 2.18s |  |
| Detik | 🟡 menurun | 12 | 100.0% | 100.0% | 66.7% | 4 (1) | 122.78s | Isi artikel berhasil diambil hanya 66.7% |
| Kompas | 🟡 menurun | 20 | 100.0% | 0.0% | 100.0% | 4 (0) | 9.33s | Hanya 0.0% tanggal dalam rentang |
| Republika | 🟡 menurun | 18 | 100.0% | 55.6% | 100.0% | 4 (0) | 8.06s | Hanya 55.6% tanggal dalam rentang; 38.9% tanggal di masa depan (salah parse / zona waktu) |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 2.31s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 128 | 100.0% | 28.9% | 100.0% | 13 (0) | 9.79s | Hanya 28.9% tanggal dalam rentang |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.34s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 1 | 100.0% | 100.0% | 0.0% | 2 (0) | 2.65s | Isi artikel berhasil diambil hanya 0.0% |
