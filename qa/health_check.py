"""
Cek kesehatan LIVE setiap sumber.

    python -m qa.health_check                          # semua sumber
    python -m qa.health_check --sumber Detik Kompas    # sebagian

Output di reports/: SUMMARY.md, latest_<label>.json, health_<label>_<waktu>.json, history.csv, peringatan.md
Kalau sebuah sumber gagal, laporan menyertakan "sidik" struktur halamannya (judul, URL akhir, nama
wadah paragraf; tanpa isi berita) sehingga selector baru bisa ditentukan dari laporan saja.
"""
import argparse
import csv
import json
import os
import platform
import re
import subprocess
from datetime import datetime, timedelta

from bs4 import BeautifulSoup

from scraper_engine import SUMBER, hari_ini_wib, parse_tanggal, pencarian, sekarang_wib
from scraper_engine.jaringan import Klien, domain_utama
from scraper_engine.konten import HALAMAN_VIDEO, SELECTOR, ambil_konten
from scraper_engine.sumber import AWALAN_CADANGAN

FILTER_TANGGAL_ASLI = {"CNBC Indonesia", "CNN Indonesia", "Detik", "Kompas", "Republika", "Tempo.co", "The Conversation"}
WAJAR_KOSONG = {"The Conversation"}
IKON = {"ok": "✅", "kosong": "⚪", "menurun": "🟡", "kosong_mencurigakan": "🟠", "struktur_berubah": "🟠",
        "diblokir": "⛔", "jaringan": "🔌", "http_error": "🔴", "error": "💥"}
KOLOM = ["waktu_wib", "label", "sumber", "status", "jumlah_artikel", "pct_tanggal_terbaca", "pct_dalam_rentang",
         "pct_tanggal_masa_depan", "pct_konten_berhasil", "durasi_s", "request_total", "request_gagal",
         "terdeteksi_blokir", "alasan"]
_terakhir = {}


class _KlienPerekam(Klien):
    """Klien biasa yang mengingat halaman sukses terakhir, untuk diagnosis."""
    def minta(self, *a, **k):
        r = super().minta(*a, **k)
        if r.ok:
            _terakhir["r"] = r
        return r


def pct(a, b):
    return round(100 * a / b, 1) if b else None


def sidik(respons):
    """Ringkasan struktur halaman tanpa isi beritanya."""
    if respons is None:
        return None
    s = BeautifulSoup(respons.teks, "html.parser")
    nama = lambda t: t.name + (f"#{t['id']}" if t.get("id") else "") + "".join("." + c for c in (t.get("class") or [])[:3]) + \
        (f"[itemprop={t['itemprop']}]" if t.get("itemprop") else "")
    wadah = {}
    for p in s.find_all("p"):
        n = len(p.get_text(strip=True))
        if n > 40 and p.parent:
            k = f"{nama(p.parent)} < {nama(p.parent.parent) if p.parent.parent else ''}"
            wadah[k] = wadah.get(k, 0) + n
    art = {}
    for t in s.find_all("article"):
        art[nama(t)] = art.get(nama(t), 0) + 1
    return {"url_akhir": respons.url, "panjang": len(respons.teks), "judul": s.title.get_text(strip=True)[:120] if s.title else None,
            "wadah_paragraf": sorted(wadah.items(), key=lambda x: -x[1])[:4], "tag_article": sorted(art.items(), key=lambda x: -x[1])[:4]}


def cek(nama, tema, halaman, mulai, akhir, n_sampel):
    _terakhir.clear()
    artikel, lap = pencarian.cari_satu_sumber(nama, tema, halaman, mulai, akhir)
    h = {"sumber": nama, "status": lap.status, "pesan": lap.pesan, "jumlah_artikel": len(artikel), "durasi_s": lap.durasi_s,
         "request_total": lap.request, "request_gagal": lap.request_gagal, "log": lap.log[-6:], "alasan": []}
    if not artikel:
        if lap.status == "kosong" and nama not in WAJAR_KOSONG:
            h["status"] = "kosong_mencurigakan"
        h["alasan"].append(lap.pesan)
        if h["status"] in ("kosong_mencurigakan", "struktur_berubah"):
            h["sidik"] = sidik(_terakhir.get("r"))
        return h

    # ---- tanggal
    tgl = [a["tanggal"] for a in artikel if a["tanggal"]]
    dari, sampai = datetime.combine(mulai, datetime.min.time()), datetime.combine(akhir, datetime.max.time())
    jam = timedelta(hours=1)
    h["pct_tanggal_terbaca"] = pct(len(tgl), len(artikel))
    h["pct_dalam_rentang"] = pct(sum(dari - jam <= t <= sampai + jam for t in tgl), len(tgl))
    h["pct_tanggal_masa_depan"] = pct(sum(t > sekarang_wib() + jam for t in tgl), len(tgl))
    h["contoh_tanggal"] = [{"teks": a["tanggal_teks"], "parse": str(a["tanggal"])} for a in artikel[:3]]
    if h["pct_tanggal_terbaca"] < 90:
        h["alasan"].append(f"Tanggal terbaca hanya {h['pct_tanggal_terbaca']}%")
    if lap.pesan.startswith(AWALAN_CADANGAN):      # jalur utama ditolak: ada hasil, tapi jangan disebut sehat
        h["alasan"].append(lap.pesan)
    elif nama in FILTER_TANGGAL_ASLI and (h["pct_dalam_rentang"] or 0) < 90:
        h["alasan"].append(f"Hanya {h['pct_dalam_rentang']}% dalam rentang")
    if h["pct_tanggal_masa_depan"]:
        h["alasan"].append(f"{h['pct_tanggal_masa_depan']}% tanggal di masa depan")
    geser = [a for a in artikel if a["tanggal"] and re.search(r"\d[:.]\d\d\s*WIB", a["tanggal_teks"] or "")
             and abs(parse_tanggal(a["tanggal_teks"]) - a["tanggal"]) > jam] if tgl else []
    if geser:
        h["alasan"].append(f"Zona waktu bergeser: '{geser[0]['tanggal_teks']}' terbaca {geser[0]['tanggal']}")

    # ---- isi
    sampel, ok, cara, gagal = [a for a in artikel if not HALAMAN_VIDEO.search(a["link"])][:n_sampel], 0, {}, []
    klien, ada_penulis = _KlienPerekam(), 0
    for a in sampel:
        if a["konten"]:
            ok, cara["dari_pencarian"] = ok + 1, cara.get("dari_pencarian", 0) + 1
            continue
        k = ambil_konten(klien, a["link"])
        ada_penulis += bool(k.penulis)
        if k.teks:
            ok, cara[k.cara] = ok + 1, cara.get(k.cara, 0) + 1
            if k.cara == "tebakan":
                h["sidik"] = sidik(_terakhir.get("r"))
            if k.tanggal and a["tanggal"] and abs(k.tanggal - a["tanggal"]) > a["_toleransi"] + jam and a["tanggal"].hour + a["tanggal"].minute:
                h["alasan"].append(f"Jam terbit beda: daftar {a['tanggal']}, halaman artikel {k.tanggal}")
        else:
            gagal.append({"link": a["link"], "status": k.status, "pesan": k.pesan,
                          "sidik": sidik(_terakhir.get("r")) if k.status == "struktur_berubah" else None})
    h.update(pct_konten_berhasil=pct(ok, len(sampel)), cara_isi=cara, penulis_terbaca=ada_penulis, contoh_gagal=gagal)
    if sampel and h["pct_konten_berhasil"] < 70:
        h["alasan"].append(f"Isi artikel berhasil hanya {h['pct_konten_berhasil']}%")
    if cara.get("tebakan"):
        kenapa = "tidak cocok lagi" if domain_utama(sampel[0]["link"]) in SELECTOR else "belum ada"
        h["alasan"].append(f"Selector isi {kenapa}, sementara memakai tebakan: perbarui SELECTOR di konten.py")
    if h["alasan"]:
        h["status"] = "menurun"
    return h


def baru_rusak(riwayat, label):
    """Sumber yang gagal di 2 run terakhir setelah sebelumnya sehat. Hanya berbunyi sekali per kejadian."""
    per = {}
    for b in riwayat:
        if b["label"] == label:
            per.setdefault(b["sumber"], []).append(b)
    sehat = ("ok", "kosong")
    return [(n, b[-1]) for n, b in per.items() if len(b) >= 3 and b[-1]["status"] not in sehat
            and b[-2]["status"] not in sehat and b[-3]["status"] in sehat]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tema", default="indonesia")
    ap.add_argument("--hari", type=int, default=3)
    ap.add_argument("--halaman", type=int, default=1)
    ap.add_argument("--sumber", nargs="*")
    ap.add_argument("--sampel", type=int, default=3)
    ap.add_argument("--label", default=os.environ.get("QA_LABEL", "lokal"))
    ap.add_argument("--out", default="reports")
    o = ap.parse_args(argv)
    os.makedirs(o.out, exist_ok=True)
    pencarian.Klien = _KlienPerekam

    akhir = hari_ini_wib()
    mulai, waktu, hasil = akhir - timedelta(days=o.hari - 1), sekarang_wib(), []
    for nama in o.sumber or SUMBER:
        try:
            h = cek(nama, o.tema, o.halaman, mulai, akhir, o.sampel)
        except Exception as e:           # satu sumber tidak boleh menggagalkan laporan
            h = {"sumber": nama, "status": "error", "jumlah_artikel": 0, "alasan": [f"{type(e).__name__}: {e}"]}
        print(f"{IKON[h['status']]} {nama}: {h['status']}, {h['jumlah_artikel']} artikel {'; '.join(h['alasan'])}", flush=True)
        hasil.append(h)

    try:
        commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], stderr=subprocess.DEVNULL, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        commit = None
    meta = {"label": o.label, "waktu_wib": f"{waktu:%Y-%m-%d %H:%M}", "tema": o.tema, "tanggal": [str(mulai), str(akhir)],
            "commit": commit, "python": platform.python_version()}
    label = re.sub(r"\W+", "_", o.label)
    for nama in (f"latest_{label}.json", f"health_{label}_{waktu:%Y%m%d_%H%M}.json"):
        with open(os.path.join(o.out, nama), "w", encoding="utf-8") as f:
            json.dump({"meta": meta, "sumber": hasil}, f, ensure_ascii=False, indent=1, default=str)

    riwayat_path = os.path.join(o.out, "history.csv")
    ada = os.path.exists(riwayat_path)
    with open(riwayat_path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, KOLOM, extrasaction="ignore")
        if not ada:
            w.writeheader()
        for h in hasil:
            w.writerow({**h, "waktu_wib": meta["waktu_wib"], "label": o.label, "alasan": "; ".join(h["alasan"]),
                        "terdeteksi_blokir": int(h["status"] == "diblokir")})
    with open(riwayat_path, encoding="utf-8") as f:
        rusak = baru_rusak(list(csv.DictReader(f)), o.label)

    sel = lambda v, s="%": "-" if v is None else f"{v:g}{s}"
    teks = ["# Laporan Health Check Scraper", "",
            f"{meta['waktu_wib']} WIB, `{o.label}`, commit `{commit}`, tema `{o.tema}`, {mulai} s/d {akhir}", "",
            "| Sumber | Status | Artikel | Tanggal terbaca | Dalam rentang | Isi berhasil | Request (gagal) | Durasi | Catatan |",
            "|---|---|---|---|---|---|---|---|---|"]
    for h in hasil:
        teks.append(f"| {h['sumber']} | {IKON[h['status']]} {h['status']} | {h['jumlah_artikel']} | {sel(h.get('pct_tanggal_terbaca'))} | "
                    f"{sel(h.get('pct_dalam_rentang'))} | {sel(h.get('pct_konten_berhasil'))} | {h.get('request_total', 0)} ({h.get('request_gagal', 0)}) | "
                    f"{sel(h.get('durasi_s'), 's')} | {'; '.join(h['alasan'])} |")
    with open(os.path.join(o.out, "SUMMARY.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(teks) + "\n")
    jalur = os.path.join(o.out, "peringatan.md")
    if rusak:
        with open(jalur, "w", encoding="utf-8") as f:
            f.writelines(f"- {n}: {b['status']} ({b['alasan']})\n" for n, b in rusak)
    elif os.path.exists(jalur):
        os.remove(jalur)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
