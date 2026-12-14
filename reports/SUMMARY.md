# Laporan Health Check Scraper

- Waktu: 2026-12-14 17:32 WIB (durasi 109.2 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-12 s/d 2026-12-14, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.94s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 2.45s |  |
| Detik | ✅ ok | 12 | 100.0% | 100.0% | 100.0% | 4 (0) | 71.98s |  |
| Kompas | 🟡 menurun | 20 | 100.0% | 0.0% | 100.0% | 4 (0) | 9.25s | Hanya 0.0% tanggal dalam rentang |
| Republika | 🟡 menurun | 22 | 100.0% | 45.5% | 100.0% | 4 (0) | 9.35s | Hanya 45.5% tanggal dalam rentang; 9.1% tanggal di masa depan (salah parse / zona waktu) |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.76s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 110 | 100.0% | 21.8% | 0.0% | 13 (1) | 8.4s | Hanya 21.8% tanggal dalam rentang; Isi artikel berhasil diambil hanya 0.0% |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.5s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.57s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
