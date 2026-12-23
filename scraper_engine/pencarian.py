"""Orkestrasi: cari di semua sumber, saring, ambil isi, ringkas, dan laporkan kondisinya."""
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from .analisis import analisis_sentimen, ringkas_ekstraktif
from .jaringan import Klien, domain_utama
from .konten import PANJANG_MINIMAL, ambil_konten as _ambil_konten
from .sumber import SUMBER, StrukturBerubah
from .teks import cocok_frasa_persis, cocok_semua_kata

PEKERJA_SUMBER, PEKERJA_KONTEN = 20, 12
UMUR_KONTEN, MAKS_CACHE = 3600, 1500
_cache_konten, _kunci_cache = {}, threading.Lock()

LABEL_STATUS = {
    "ok": "✅ Berhasil",
    "kosong": "⚪ 0 artikel",
    "diblokir": "⛔ Ditolak situs",
    "jaringan": "🔌 Koneksi gagal",
    "http_error": "🔴 Situs error",
    "struktur_berubah": "🟠 Struktur situs berubah",
    "error": "💥 Error program",
}


@dataclass
class LaporanSumber:
    nama: str
    status: str = "ok"
    ditemukan: int = 0          # dari situs, sebelum disaring
    dipakai: int = 0            # masuk hasil akhir
    isi_ok: int = 0
    isi_gagal: int = 0
    durasi_s: float = 0.0
    request: int = 0
    request_gagal: int = 0
    pesan: str = ""
    log: List[str] = field(default_factory=list)

    @property
    def bermasalah(self):
        return self.status not in ("ok", "kosong")


@dataclass
class HasilPencarian:
    artikel: list
    laporan: List[LaporanSumber]
    durasi_s: float = 0.0

    @property
    def ada_masalah(self):
        return any(l.bermasalah for l in self.laporan)


def rapikan_link(link):
    """Buang fragmen & parameter pelacak supaya artikel yang sama tidak dihitung dua kali."""
    p = urlsplit(link)
    q = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
         if not k.lower().startswith("utm_") and k.lower() not in ("source", "ref", "fbclid", "gclid")
         and (k, v) != ("page", "all")]
    return urlunsplit((p.scheme, p.netloc, p.path, urlencode(q), ""))


def cari_satu_sumber(nama, tema, halaman, mulai=None, akhir=None):
    """Return (artikel, LaporanSumber). Tidak pernah melempar exception."""
    lap = LaporanSumber(nama)
    klien = Klien(log=lap.log.append)
    t0, artikel = time.monotonic(), []
    try:
        artikel = SUMBER[nama].ambil(klien, tema.strip(), halaman, mulai, akhir)
    except StrukturBerubah as e:
        lap.status, lap.pesan = "struktur_berubah", str(e)
    except Exception as e:
        lap.status, lap.pesan = "error", f"{type(e).__name__}: {e}"
    unik = {}
    for a in artikel:
        a["link"] = rapikan_link(a["link"])
        unik.setdefault(a["link"], a)
    artikel = list(unik.values())

    buruk = [c for c in klien.catatan if c["status"] != "ok"]
    lap.request, lap.request_gagal = len(klien.catatan), len(buruk)
    lap.ditemukan, lap.durasi_s = len(artikel), round(time.monotonic() - t0, 1)
    if not artikel and lap.status == "ok":
        if buruk:
            utama = next((c for c in buruk if c["status"] == "diblokir"), buruk[-1])
            lap.status = "jaringan" if utama["status"] == "dilewati" else utama["status"]
            lap.pesan = utama["pesan"]
            if lap.status == "diblokir":
                lap.pesan = ". ".join(filter(None, [lap.pesan, klien.keterangan, SUMBER[nama].saat_ditolak]))
        else:
            lap.status = "kosong"
            lap.pesan = "Situs menjawab normal, tidak ada artikel yang cocok"
    elif klien.keterangan and not lap.pesan:
        lap.pesan = ". ".join(filter(None, [klien.keterangan, SUMBER[nama].saat_ditolak]))
    elif buruk and not lap.pesan:
        lap.pesan = f"{len(buruk)} dari {lap.request} permintaan gagal, hasil mungkin tidak lengkap"
    return artikel, lap


def _dalam_rentang(a, mulai, akhir, longgar=True):
    if not (mulai and akhir):
        return True
    if a["tanggal"] is None:
        return True                       # ditandai "cek manual", jangan dibuang diam-diam
    tol = a.get("_toleransi", timedelta(0)) if longgar else timedelta(0)
    return (datetime.combine(mulai, datetime.min.time()) - tol <= a["tanggal"]
            <= datetime.combine(akhir, datetime.max.time()) + tol)


def _konten_dengan_cache(klien, link):
    with _kunci_cache:
        ada = _cache_konten.get(link)
    if ada and time.monotonic() - ada[0] < UMUR_KONTEN:
        return ada[1]
    hasil = _ambil_konten(klien, link)
    if hasil.teks or hasil.status == "video":       # kegagalan tidak disimpan, supaya bisa dicoba lagi
        with _kunci_cache:
            if len(_cache_konten) >= MAKS_CACHE:
                for k in sorted(_cache_konten, key=lambda k: _cache_konten[k][0])[:MAKS_CACHE // 4]:
                    del _cache_konten[k]
            _cache_konten[link] = (time.monotonic(), hasil)
    return hasil


def _isi_semua(artikel, laporan, kabari):
    """Ambil isi artikel paralel. Jeda diatur per domain di jaringan.py, jadi tetap sopan."""
    perlu = [a for a in artikel if not a["konten"]]
    klien = {}
    for a in perlu:
        klien.setdefault(domain_utama(a["link"]), Klien())
    # Selang-seling antar domain, supaya pekerja tidak semuanya antre di satu situs
    antrean, urut = {}, []
    for a in perlu:
        antrean.setdefault(domain_utama(a["link"]), []).append(a)
    while any(antrean.values()):
        urut += [d.pop(0) for d in antrean.values() if d]
    with ThreadPoolExecutor(max_workers=PEKERJA_KONTEN) as ex:
        tugas = {ex.submit(_konten_dengan_cache, klien[domain_utama(a["link"])], a["link"]): a for a in urut}
        for i, t in enumerate(as_completed(tugas), 1):
            a = tugas[t]
            try:
                h = t.result()
            except Exception as e:
                a["catatan"] = f"Isi artikel tidak terambil ({type(e).__name__})"
                continue
            a["penulis"] = h.penulis or a["penulis"]
            if h.judul and a.pop("_judul_sementara", False):
                a["judul"] = h.judul
            if h.tanggal and (a["tanggal"] is None or a["_toleransi"]):
                a["tanggal"], a["_toleransi"] = h.tanggal, timedelta(0)
            if h.teks:
                a["konten"] = h.teks
            else:
                a["catatan"] = f"Isi artikel tidak terambil: {h.pesan}"
            if i % 5 == 0 or i == len(tugas):
                kabari(f"Mengambil isi artikel {i}/{len(tugas)}")
    for a in artikel:
        lap = laporan.get(a["sumber_grup"])
        if lap:
            lap.isi_ok += bool(a["konten"])
            lap.isi_gagal += not a["konten"]


def cari(tema, sumber_dipilih, tanggal_mulai=None, tanggal_akhir=None, max_halaman=3, ambil_konten=True,
         match_persis=False, match_semua_kata=False, progress_callback=None):
    """Pencarian lengkap. `progress_callback` hanya dipanggil dari thread pemanggil (aman untuk Streamlit)."""
    kabari = progress_callback or (lambda pesan: None)
    t0 = time.monotonic()
    if not tema.strip():
        return HasilPencarian([], [])

    semua, laporan = {}, {}
    with ThreadPoolExecutor(max_workers=PEKERJA_SUMBER) as ex:
        tugas = [ex.submit(cari_satu_sumber, n, tema, max_halaman, tanggal_mulai, tanggal_akhir)
                 for n in sumber_dipilih if n in SUMBER]
        for t in as_completed(tugas):
            artikel, lap = t.result()
            laporan[lap.nama] = lap
            for a in artikel:
                semua.setdefault(a["link"], a)
            kabari(f"{LABEL_STATUS[lap.status]} · {lap.nama}: {lap.ditemukan} artikel" +
                   (f" ({lap.pesan})" if lap.bermasalah else ""))

    hasil = [a for a in semua.values() if _dalam_rentang(a, tanggal_mulai, tanggal_akhir)]
    if match_persis:      # disaring sebelum ambil isi, supaya hemat
        hasil = [a for a in hasil if cocok_frasa_persis(f"{a['judul']} . {a['ringkasan_redaksi'] or ''}", tema)]

    if ambil_konten:
        _isi_semua(hasil, laporan, kabari)
        # Waktu terbit kini presisi: buang yang ternyata di luar rentang
        hasil = [a for a in hasil if _dalam_rentang(a, tanggal_mulai, tanggal_akhir, longgar=False)]
        kabari("Meringkas artikel")
        for a in hasil:
            if a["konten"] and len(a["konten"]) >= PANJANG_MINIMAL:
                a["ringkasan"] = ringkas_ekstraktif(a["konten"])
    if match_semua_kata:
        hasil = [a for a in hasil if cocok_semua_kata(
            f"{a['judul']} {a['ringkasan_redaksi'] or ''} {a['konten'] or ''}", tema)]

    for a in hasil:
        a["sentimen"], a["sentimen_skor"] = analisis_sentimen(a["konten"] or a["ringkasan_redaksi"] or a["judul"])
        catatan = [a.get("catatan")]
        if a["tanggal"] is None:
            catatan.insert(0, "Tanggal tidak terbaca, cek manual")
        elif not (a["tanggal"].hour or a["tanggal"].minute or re.search(r"\d[:.]\d\d", a["tanggal_teks"] or "")):
            catatan.append("Jam terbit tidak tersedia, 00:00 hanya pengisi")
        if a.pop("_judul_sementara", False):
            catatan.append("Judul disusun dari link, bukan judul asli")
        if any(catatan):
            a["catatan"] = "; ".join(filter(None, catatan))
        a.pop("_toleransi", None)
        lap = laporan.get(a["sumber_grup"])
        if lap:
            lap.dipakai += 1
    hasil.sort(key=lambda a: a["tanggal"] or datetime.min, reverse=True)
    urut = [laporan[n] for n in sumber_dipilih if n in laporan]
    return HasilPencarian(hasil, urut, round(time.monotonic() - t0, 1))
