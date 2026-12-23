"""Artikel karangan untuk menguji aplikasi monitoring."""
import random
from datetime import datetime, timedelta

from scraper_engine import SUMBER, LaporanSumber, analisis_sentimen


def buat_artikel(n=60, akhir=datetime(2026, 12, 22, 18)):
    acak = random.Random(7)
    judul = ["Rupiah menguat setelah Bank Indonesia tahan suku bunga", "Kurs rupiah melemah, pengusaha khawatir rugi",
             "Bank Indonesia jaga stabilitas rupiah", "Ekspor nikel tumbuh, neraca dagang surplus",
             "Sri Mulyani paparkan defisit anggaran", "Harga beras naik di sejumlah daerah menjelang akhir tahun"]
    hasil = []
    for i in range(n):
        media, j = acak.choice(list(SUMBER)), acak.choice(judul)
        isi = f"{j}. " + "Pelaku pasar menunggu arah kebijakan rupiah berikutnya. " * 4
        s, k = analisis_sentimen(j)
        hasil.append({"sumber": media, "sumber_grup": media, "judul": f"{j} ({i})", "link": f"https://contoh.id/{i}",
                      "tanggal": akhir - timedelta(hours=acak.randint(0, 120)), "tanggal_teks": "", "ringkasan_redaksi": None,
                      "konten": isi, "ringkasan": j, "penulis": acak.choice(["Ani", "Budi, Citra", ""]), "sentimen": s, "sentimen_skor": k})
    laporan = [LaporanSumber(m, "diblokir" if m == "Tempo.co" else "ok", 5, pesan="HTTP 403 (ditolak situs)" if m == "Tempo.co" else "")
               for m in SUMBER]
    return hasil, laporan
