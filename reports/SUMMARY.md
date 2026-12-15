# Laporan Health Check Scraper

- Waktu: 2026-12-15 23:27 WIB (durasi 154.6 detik)
- Lingkungan: `github-actions` | GitHub Actions: True | commit app: `daeb81c`
- Parameter: tema `indonesia`, 2026-12-13 s/d 2026-12-15, 1 halaman, sampel isi 3 artikel/sumber

| Sumber | Status | Artikel | Tgl terbaca | Dlm rentang | Isi OK | Req (gagal) | Durasi | Catatan |
|---|---|---|---|---|---|---|---|---|
| CNBC Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 1.93s |  |
| CNN Indonesia | ✅ ok | 10 | 100.0% | 100.0% | 100.0% | 1 (0) | 2.03s |  |
| Detik | ✅ ok | 12 | 100.0% | 100.0% | 100.0% | 4 (0) | 111.59s |  |
| Kompas | 🟡 menurun | 20 | 100.0% | 5.0% | 100.0% | 4 (0) | 10.7s | Hanya 5.0% tanggal dalam rentang |
| Republika | 🟡 menurun | 25 | 100.0% | 56.0% | 100.0% | 4 (0) | 9.2s | Hanya 56.0% tanggal dalam rentang; 4.0% tanggal di masa depan (salah parse / zona waktu) |
| Liputan6 | 🟠 kosong_mencurigakan | 0 | -% | -% | -% | 1 (0) | 1.62s | Request berhasil tapi 0 artikel -- kemungkinan selector/format respons berubah |
| Kumparan | 🟡 menurun | 111 | 100.0% | 26.1% | 0.0% | 13 (0) | 9.5s | Hanya 26.1% tanggal dalam rentang; Isi artikel berhasil diambil hanya 0.0% |
| Tempo.co | ⛔ diblokir | 0 | -% | -% | -% | 2 (2) | 2.81s | 2 respons terlihat diblokir (403/429/503/Cloudflare) |
| The Conversation | 🟡 menurun | 2 | 100.0% | 100.0% | 0.0% | 3 (0) | 5.25s | Isi artikel berhasil diambil hanya 0.0% |
