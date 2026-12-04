# Laporan Health Check Scraper

- Waktu: 2026-12-04 18:28 WIB (durasi 77.7 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-02 s/d 2026-12-04, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.75s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.75s |  |
| Detik | ✅ ok | 12 | 100.0% | 100.0% | 100.0% | 4 (0) | 33.71s |  |
| Kompas | 🟡 menurun | 20 | 100.0% | 20.0% | 100.0% | 4 (0) | 12.02s | Hanya 20.0% tanggal dalam rentang |
| Republika | 🟡 menurun | 24 | 100.0% | 54.2% | 100.0% | 4 (0) | 8.91s | Hanya 54.2% tanggal dalam rentang; 41.7% tanggal di masa depan (salah parse / zona waktu) |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 2.19s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 119 | 100.0% | 31.1% | 100.0% | 13 (0) | 10.01s | Hanya 31.1% tanggal dalam rentang |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.21s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 5 | 100.0% | 100.0% | 0.0% | 4 (0) | 5.17s | Isi artikel berhasil diambil hanya 0.0% |
