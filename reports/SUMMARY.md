# Laporan Health Check Scraper

- Waktu: 2026-12-04 05:00 WIB (durasi 73.2 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-02 s/d 2026-12-04, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.32s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.99s |  |
| Detik | ✅ ok | 11 | 100.0% | 100.0% | 100.0% | 4 (0) | 29.99s |  |
| Kompas | 🟡 menurun | 20 | 100.0% | 15.0% | 66.7% | 4 (0) | 10.29s | Hanya 15.0% tanggal dalam rentang; Isi artikel berhasil diambil hanya 66.7% |
| Republika | 🟡 menurun | 15 | 100.0% | 33.3% | 100.0% | 4 (0) | 9.34s | Hanya 33.3% tanggal dalam rentang; 66.7% tanggal di masa depan (salah parse / zona waktu) |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 2.17s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 121 | 100.0% | 28.9% | 100.0% | 13 (0) | 10.15s | Hanya 28.9% tanggal dalam rentang |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.39s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 5 | 100.0% | 100.0% | 0.0% | 4 (0) | 5.6s | Isi artikel berhasil diambil hanya 0.0% |
