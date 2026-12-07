# Laporan Health Check Scraper

- Waktu: 2026-12-07 11:04 WIB (durasi 73.2 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-05 s/d 2026-12-07, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 2.01s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 2.22s |  |
| Detik | ✅ ok | 12 | 100.0% | 100.0% | 100.0% | 4 (0) | 32.18s |  |
| Kompas | 🟡 menurun | 20 | 100.0% | 0.0% | 100.0% | 4 (0) | 10.11s | Hanya 0.0% tanggal dalam rentang |
| Republika | 🟡 menurun | 14 | 100.0% | 42.9% | 100.0% | 4 (0) | 8.38s | Hanya 42.9% tanggal dalam rentang; 35.7% tanggal di masa depan (salah parse / zona waktu) |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 2.08s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 128 | 100.0% | 28.1% | 100.0% | 13 (0) | 10.51s | Hanya 28.1% tanggal dalam rentang |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.2s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 1 | 100.0% | 100.0% | 0.0% | 2 (0) | 3.49s | Isi artikel berhasil diambil hanya 0.0% |
