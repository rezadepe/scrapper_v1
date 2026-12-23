"""
Ukur durasi pencarian end-to-end (sama seperti yang dialami pengguna aplikasi).

    python -m qa.benchmark --skenario cepat default_app
"""
import argparse
import csv
import json
import os
from datetime import timedelta

from scraper_engine import SUMBER, cari, hari_ini_wib, pencarian, sekarang_wib

SKENARIO = {"cepat": (1, 1, False), "default_app": (2, 3, True), "seminggu": (7, 3, True)}   # hari, halaman, isi
KOLOM = ["waktu_wib", "label", "skenario", "tema", "total_s", "fase_pencarian_s", "fase_konten_s", "jumlah_artikel",
         "artikel_per_menit", "request_total", "request_gagal", "sumber_terlambat"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--skenario", nargs="*", default=["cepat"], choices=list(SKENARIO))
    ap.add_argument("--tema", default="indonesia")
    ap.add_argument("--label", default=os.environ.get("QA_LABEL", "lokal"))
    ap.add_argument("--out", default="reports")
    o = ap.parse_args(argv)
    os.makedirs(o.out, exist_ok=True)
    semua = []
    for nama in o.skenario:
        hari, halaman, isi = SKENARIO[nama]
        pencarian._cache_konten.clear()
        akhir = hari_ini_wib()
        h = cari(o.tema, list(SUMBER), akhir - timedelta(days=hari - 1), akhir, halaman, isi)
        lambat = max(h.laporan, key=lambda l: l.durasi_s)
        semua.append({"waktu_wib": f"{sekarang_wib():%Y-%m-%d %H:%M}", "label": o.label, "skenario": nama, "tema": o.tema,
                      "total_s": h.durasi_s, "fase_pencarian_s": lambat.durasi_s, "fase_konten_s": round(h.durasi_s - lambat.durasi_s, 1),
                      "jumlah_artikel": len(h.artikel), "artikel_per_menit": round(60 * len(h.artikel) / max(h.durasi_s, 0.1), 1),
                      "request_total": sum(l.request for l in h.laporan), "request_gagal": sum(l.request_gagal for l in h.laporan),
                      "sumber_terlambat": lambat.nama, "sumber": [{**vars(l), "log": l.log[-3:]} for l in h.laporan]})
        print({k: semua[-1][k] for k in KOLOM[2:]}, flush=True)
    with open(os.path.join(o.out, f"latest_benchmark_{o.label.replace('-', '_')}.json"), "w", encoding="utf-8") as f:
        json.dump(semua, f, ensure_ascii=False, indent=1)
    jalur = os.path.join(o.out, "benchmark_history.csv")
    ada = os.path.exists(jalur)
    with open(jalur, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, KOLOM, extrasaction="ignore")
        if not ada:
            w.writeheader()
        w.writerows(semua)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
