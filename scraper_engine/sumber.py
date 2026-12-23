"""
Satu fungsi per sumber berita.

Kontrak: fungsi(klien, tema, halaman, mulai, akhir) -> list[dict], dibuat lewat _artikel().
Fungsi TIDAK mengurus: filter tanggal akhir, dedup, retry, jeda, atau isi artikel.

Menambah sumber baru:
1. Paling mudah: kalau situsnya punya Google News sitemap (cari "Sitemap:" di robots.txt),
   cukup tambah satu baris _dari_sitemap(...) di SUMBER. Kalau nama sitemap-nya berubah-ubah
   dan hanya tercantum di sebuah indeks, pakai _dari_indeks(...).
2. Kalau tidak: tulis fungsi baru meniru salah satu di bawah, lalu daftarkan di SUMBER.
3. Kalau isi artikelnya tidak terambil: tambah selector di konten.py.

Struktur semua sumber kecuali CNBC, CNN, Detik, dan Bisnis.com diperiksa ulang langsung
di situsnya pada 23 Desember 2026. Bisnis.com baru diketahui dari robots.txt-nya saja.
"""
import html
import json
import re
import threading
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime, timedelta
from itertools import zip_longest
from typing import Callable
from urllib.parse import unquote, urlencode, urljoin, urlsplit
from urllib.robotparser import RobotFileParser

from bs4 import BeautifulSoup

from .jaringan import domain_utama
from .tanggal import (batas_hari_unix, daftar_hari, dari_iso, dari_unix, parse_tanggal,
                      parse_tanggal_toleransi)
from .teks import bersihkan_isi_html, cocok_semua_kata, rapikan, slug


class StrukturBerubah(Exception):
    """Halaman berhasil diambil, tapi jelas bukan halaman/format yang diharapkan."""


def _artikel(sumber, judul, link, tanggal=None, tanggal_teks=None, ringkasan=None,
             konten=None, grup=None, toleransi=timedelta(0), penulis=""):
    return {
        "sumber": sumber, "sumber_grup": grup or sumber, "judul": rapikan(judul), "link": link,
        "tanggal": tanggal, "tanggal_teks": tanggal_teks, "ringkasan_redaksi": rapikan(ringkasan) or None,
        "konten": konten or None, "penulis": penulis, "_toleransi": toleransi,
    }


def _sup(teks):
    return BeautifulSoup(teks, "html.parser")


def _teks(tag):
    return rapikan(tag.get_text(" ", strip=True)) if tag else None


def _terlalu_lama(artikel, mulai):
    """True kalau seluruh halaman (urut terbaru) sudah lebih tua dari tanggal mulai."""
    tgl = [a["tanggal"] for a in artikel if a["tanggal"]]
    return bool(mulai and tgl and max(tgl).date() < mulai)


# ------------------------------------------------------------------ CNBC & CNN
def _transmedia_api(nama, url_api, idtype):
    """CNBC & CNN memakai CMS yang sama. API-nya sudah memuat isi artikel lengkap."""
    def ambil(klien, tema, halaman, mulai, akhir):
        hasil, limit = [], 10
        for p in range(halaman):
            q = {"query": tema, "idtype": idtype, "start": p * limit, "limit": limit, "isrelevance": 1}
            if mulai and akhir:
                q.update(fromdate=mulai.strftime("%Y/%m/%d"), todate=akhir.strftime("%Y/%m/%d"))
            r = klien.ambil(f"{url_api}?{urlencode(q)}")
            if not r.ok:
                break
            try:
                data = json.loads(r.teks)
                baris = data.get("data") or []
            except (ValueError, AttributeError):
                raise StrukturBerubah("API tidak lagi mengembalikan JSON yang dikenal")
            if data.get("status") != "success":
                klien.log(f"⚠️ API menjawab status {data.get('status')!r}")
                break
            for a in baris:
                if a.get("strjudul") and a.get("url"):
                    hasil.append(_artikel(nama, a["strjudul"], a["url"], parse_tanggal(a.get("dtnewsdate")),
                                          a.get("dtnewsdate"), a.get("strringkasan"),
                                          bersihkan_isi_html(a.get("strisi"))))
            if len(baris) < limit:
                break
        return hasil
    return ambil


# ----------------------------------------------------------------------- Detik
def detik(klien, tema, halaman, mulai, akhir):
    hasil = []
    for p in range(1, halaman + 1):
        q = {"query": tema, "result_type": "latest", "page": p}
        if mulai and akhir:
            q.update(fromdatex=mulai.strftime("%d/%m/%Y"), todatex=akhir.strftime("%d/%m/%Y"))
        r = klien.ambil(f"https://www.detik.com/search/searchall?{urlencode(q)}")
        if not r.ok:
            break
        item = _sup(r.teks).select("article.list-content__item")
        for art in item:
            a = art.select_one("h3.media__title a[href]")
            if not a:
                continue
            waktu = art.select_one("div.media__date span")
            teks = (waktu.get("title") or _teks(waktu)) if waktu else None
            tgl = dari_unix(waktu.get("d-time")) if waktu and waktu.get("d-time") else None
            kanal = _teks(art.select_one("h2.media__subtitle")) or "-"
            hasil.append(_artikel(f"Detik ({kanal})", _teks(a), a["href"], tgl or parse_tanggal(teks), teks,
                                  _teks(art.select_one("div.media__desc")), grup="Detik"))
        if not item:
            break
    return hasil


# ---------------------------------------------------------------------- Kompas
_RE_WAKTU_KOMPAS = re.compile(r"/read/(\d{4})/(\d{2})/(\d{2})/([01]\d|2[0-3])([0-5]\d)([0-5]\d)\d*/")


def _waktu_kompas(link):
    """Jam terbit ada di URL: /read/2026/12/22/071000426/... = 22 Des 2026 07:10 WIB."""
    m = _RE_WAKTU_KOMPAS.search(link)
    try:
        return datetime(*map(int, m.groups())) if m else None
    except ValueError:
        return None


AWALAN_CADANGAN = "Pencarian situs ditolak"      # dikenali juga oleh health check


def _kompas_dari_sitemap(klien, tema, kode):
    """
    Pencarian ditolak: baca news sitemap yang diumumkan Kompas sendiri di robots.txt, sekali saja.
    Kalau itu juga ditolak atau tidak ada, berhenti; laporan memuat penolakan aslinya.
    """
    robots = _unduh_simpan(klien, "https://www.kompas.com/robots.txt", str)
    if not robots:
        return []
    aturan = RobotFileParser()
    aturan.parse(robots.splitlines())
    peta = [(u, "") for u in re.findall(r"^\s*sitemap\s*:\s*(\S+)", robots, re.I | re.M) if aturan.can_fetch("*", u)]
    try:
        baris = _telusuri_sitemap(klien, _pilih_sitemap(peta, "kompas.com"))
    except StrukturBerubah:
        return []
    hasil = [_artikel("Kompas", judul, link, _waktu_kompas(link) or tgl, teks)
             for judul, link, tgl, teks, _ in baris if cocok_semua_kata(judul, tema)]
    if hasil:
        klien.keterangan = (f"{AWALAN_CADANGAN} (HTTP {kode}), hasil diambil dari sitemap resminya: "
                            "hanya berita terbaru, dicocokkan ke judul saja")
    elif baris:
        klien.keterangan = "Sitemap beritanya terbaca, tapi tidak ada judul terbaru yang cocok"
    return hasil


def kompas(klien, tema, halaman, mulai, akhir):
    hasil = []
    for p in range(1, halaman + 1):
        q = {"q": tema, "sort": "latest", "site_id": "all"}
        if mulai and akhir:
            q.update(start_date=mulai.isoformat(), end_date=akhir.isoformat())
        if p > 1:
            q["page"] = p
        r = klien.ambil(f"https://search.kompas.com/search?{urlencode(q)}")
        if not r.ok:
            if r.status == "diblokir" and not hasil:
                return _kompas_dari_sitemap(klien, tema, r.kode)
            break
        item = _sup(r.teks).select("div.articleItem")
        for art in item:
            a = art.find("a", href=True)
            judul = _teks(art.select_one("h2.articleTitle") or art.find("h2"))
            if not a or not judul:
                continue
            teks = _teks(art.select_one("div.articlePost-date"))
            hasil.append(_artikel("Kompas", judul, a["href"], _waktu_kompas(a["href"]) or parse_tanggal(teks), teks))
        if not item:
            break
    return hasil


# ------------------------------------------------------------------- Republika
def republika(klien, tema, halaman, mulai, akhir):
    """
    Parameter page diabaikan situsnya (halaman 2 = halaman 1), dan satu permintaan memuat
    maksimal 25 artikel. Jadi "halaman" diterjemahkan menjadi potongan rentang tanggal.
    """
    if mulai and akhir:
        hari = daftar_hari(mulai, akhir)
        n = min(halaman, len(hari))
        potongan = [hari[i * len(hari) // n:(i + 1) * len(hari) // n] for i in range(n)]
        rentang = [(p[-1], p[0]) for p in potongan]
    else:
        rentang = [None]
    hasil = []
    for bagian in rentang:
        q = {"q": tema, "search_type": "latest"}
        if bagian:
            q.update(latest_date="custom", startdate=bagian[0].isoformat(), enddate=bagian[1].isoformat())
        r = klien.ambil(f"https://republika.co.id/search/v3/all?{urlencode(q)}")
        if not r.ok:
            break
        for art in _sup(r.teks).select("div.news-item"):
            a = art.select_one("div.news-title a[href]")
            if not a or not a["href"].startswith("http"):    # item pertama hanya template kosong
                continue
            teks = _teks(art.select_one("div.news-source"))
            tgl, tol = parse_tanggal_toleransi(teks)
            hasil.append(_artikel("Republika", _teks(a), a["href"], tgl, teks,
                                  _teks(art.select_one("div.news-description")), toleransi=tol))
    return hasil


# -------------------------------------------------------------------- Liputan6
def _liputan6_item(item):
    a = item.select_one("a[data-template-var='url'][href]") or item.select_one("a[href*='/read/']")
    waktu = item.select_one("time[datetime]")
    judul = item.get("data-title") or (a.get("title") if a else None)
    if not a or not judul:
        return None
    return _artikel("Liputan6", judul, a["href"], dari_iso(waktu["datetime"]) if waktu else None, _teks(waktu),
                    _teks(item.select_one("[data-template-var='summary']")))


def liputan6(klien, tema, halaman, mulai, akhir):
    """
    /search dilarang robots.txt dan mengalihkan parameter lama ke homepage, jadi dipakai
    halaman tag (/tag/<tema>, terbaru dulu). Tema yang tidak punya tag, atau tag-nya tidak punya
    berita di rentang yang diminta, dicari di indeks harian (paling banyak `halaman` permintaan lagi).
    """
    dasar, hasil, s = "https://www.liputan6.com", [], slug(tema)
    for p in range(1, halaman + 1):
        r = klien.ambil(f"{dasar}/tag/{s}" + (f"?page={p}" if p > 1 else ""))
        if not r.ok:
            if r.kode == 404:      # tag memang tidak ada, bukan gangguan
                klien.catatan[-1]["status"] = "ok"
            break
        if "/tag/" not in urlsplit(r.url).path:
            break
        baru = [x for x in map(_liputan6_item, _sup(r.teks).select("article.articles--iridescent-list--item")) if x]
        hasil += baru
        if not baru or _terlalu_lama(baru, mulai):
            break
    if not (mulai and akhir) or any(a["tanggal"] is None or mulai <= a["tanggal"].date() <= akhir for a in hasil):
        return hasil

    sisa = halaman
    for hari in daftar_hari(mulai, akhir):
        p = 1
        while sisa > 0:
            sisa -= 1
            r = klien.ambil(f"{dasar}/indeks/{hari:%Y/%m/%d}" + (f"?page={p}" if p > 1 else ""))
            if not r.ok:
                return hasil
            baru = [x for x in map(_liputan6_item, _sup(r.teks).select("article.articles--rows--item")) if x]
            hasil += [x for x in baru if cocok_semua_kata(x["judul"], tema)]
            p += 1
            if len(baru) < 20:
                break
    return hasil


# ---------------------------------------------- Sumber berbasis News sitemap
_CACHE_SITEMAP, _KUNCI_SITEMAP, UMUR_SITEMAP = {}, threading.Lock(), 300
MAKS_TELUSUR = 10          # permintaan per penelusuran indeks sitemap, termasuk indeksnya


def _akar_sitemap(xml):
    try:
        akar = ET.fromstring(xml.lstrip("\ufeff \r\n\t").encode("utf-8"))
    except ET.ParseError:
        raise StrukturBerubah("sitemap bukan XML yang valid")
    if not akar.tag.endswith(("urlset", "sitemapindex")):
        raise StrukturBerubah("bukan format sitemap")
    return akar


def _isi(unsur, jalur):
    return rapikan(unsur.findtext(jalur))      # {*} = namespace apa pun; situs tidak selalu menulisnya sama


def _baca_loc(xml):
    """Sitemap biasa atau indeks -> [(link, lastmod)]."""
    return [(_isi(u, "{*}loc"), _isi(u, "{*}lastmod")) for u in _akar_sitemap(xml) if _isi(u, "{*}loc")]


def baca_news_sitemap(xml):
    """XML news sitemap -> [(judul, link, tanggal, tanggal_teks, kata_kunci)]."""
    akar, hasil = _akar_sitemap(xml), []
    if akar.tag.endswith("sitemapindex"):
        raise StrukturBerubah("bukan format news sitemap")
    for u in akar:
        judul, link, tgl = html.unescape(_isi(u, "{*}news/{*}title")), _isi(u, "{*}loc"), _isi(u, "{*}news/{*}publication_date")
        if judul and link:
            hasil.append((judul, link, parse_tanggal(tgl), tgl, _isi(u, "{*}news/{*}keywords").replace("-", " ")))
    if len(akar) and not hasil:
        raise StrukturBerubah("sitemap tidak memuat judul berita")
    return hasil


def _unduh_simpan(klien, url, baca):
    """baca(isi halaman), disimpan UMUR_SITEMAP detik. None = permintaan gagal (sudah tercatat di klien)."""
    with _KUNCI_SITEMAP:
        simpan = _CACHE_SITEMAP.get(url)
    if simpan and time.monotonic() - simpan[0] < UMUR_SITEMAP:
        return simpan[1]
    r = klien.ambil(url, jeda=0.3)
    if not r.ok:
        return None
    hasil = baca(r.teks)
    with _KUNCI_SITEMAP:
        _CACHE_SITEMAP[url] = (time.monotonic(), hasil)
    return hasil


def _saring_baris(nama, baris, tema):
    return [_artikel(nama, judul, link, tgl, teks, kunci) for judul, link, tgl, teks, kunci in baris
            if cocok_semua_kata(f"{judul} {kunci}", tema)]


def _dari_sitemap(nama, daftar_url):
    """
    Situs tanpa pencarian yang boleh dipakai: baca news sitemap resminya, saring di sini.
    Hanya mencakup berita beberapa hari terakhir (standar Google News).
    """
    def ambil(klien, tema, halaman, mulai, akhir):
        hasil, gagal = [], 0
        for url in daftar_url:
            try:
                hasil += _saring_baris(nama, _unduh_simpan(klien, url, baca_news_sitemap) or [], tema)
            except StrukturBerubah:
                gagal += 1
        if gagal == len(daftar_url):
            raise StrukturBerubah("semua sitemap tidak valid")
        return hasil
    return ambil


def _pilih_sitemap(daftar, domain, larang=None):
    """
    [(url, lastmod)] -> url yang layak dibaca: jalurnya memuat "news", terbaru dulu, bergantian antar
    jenis (article, editorial, ...) supaya satu jenis tidak menghabiskan jatah. Kalau tidak ada: 3 pertama.
    """
    boleh = [(u, t) for u, t in daftar if domain_utama(u) == domain and not (larang and larang.search(urlsplit(u).path))]
    berita, jenis = [x for x in boleh if "news" in urlsplit(x[0]).path.lower()], {}
    if not berita:
        return [u for u, _ in boleh[:3]]
    for u, _ in sorted(berita, reverse=True, key=lambda x: (parse_tanggal(x[1]) or datetime.min,
                                                            [int(n) for n in re.findall(r"\d+", x[0])])):
        jenis.setdefault(re.sub(r"\d+", "", u), []).append(u)
    return [u for baris in zip_longest(*jenis.values()) for u in baris if u][:MAKS_TELUSUR - 1]


def _baca_sitemap(xml):
    """Return (anak indeks, None) atau (None, baris berita)."""
    if _akar_sitemap(xml).tag.endswith("sitemapindex"):
        return _baca_loc(xml), None
    return None, baca_news_sitemap(xml)


def _telusuri_sitemap(klien, url_awal, larang=None):
    """
    Dari indeks sitemap (atau langsung sitemap) ke baris berita di dalamnya, format baca_news_sitemap().
    Paling banyak satu tingkat indeks tambahan dan MAKS_TELUSUR permintaan; berhenti begitu ditolak.
    """
    antrean, dikunjungi, hasil, terbaca, gagal = [(u, 0) for u in url_awal], set(), [], 0, 0
    while antrean and len(dikunjungi) < MAKS_TELUSUR:
        url, tingkat = antrean.pop(0)
        if url in dikunjungi:
            continue
        dikunjungi.add(url)
        try:
            isi = _unduh_simpan(klien, url, _baca_sitemap)
        except StrukturBerubah:
            terbaca += 1
            continue
        if isi is None:
            gagal += 1
            if klien.catatan[-1]["status"] == "diblokir":
                break
            continue
        anak, baris = isi
        if baris is not None:
            terbaca, hasil = terbaca + 1, hasil + baris
        elif tingkat < 2:
            antrean = [(u, tingkat + 1) for u in _pilih_sitemap(anak, domain_utama(url), larang)] + antrean
    if not hasil and (terbaca or not gagal):
        raise StrukturBerubah("tidak ada news sitemap yang bisa dibaca")
    return hasil


def _dari_indeks(nama, url, larang=None):
    """Seperti _dari_sitemap, tapi alamat news sitemap dicari dari indeksnya. `larang`: jalur terlarang di robots.txt."""
    larang = re.compile(larang) if larang else None

    def ambil(klien, tema, halaman, mulai, akhir):
        baris = _telusuri_sitemap(klien, [url], larang)
        return _saring_baris(nama, [b for b in baris if not (larang and larang.search(urlsplit(b[1]).path))], tema)
    return ambil


# ----------------------------------------------------------------------- Tirto
def _judul_dari_link(link):
    """.../banjir-rendam-jakarta-ie6L -> "Banjir rendam jakarta". Bagian terakhir adalah ID artikel."""
    teks = rapikan(unquote(urlsplit(link).path).rstrip("/").rpartition("/")[2].rpartition("-")[0].replace("-", " "))
    return teks[:1].upper() + teks[1:]


def tirto(klien, tema, halaman, mulai, akhir):
    """
    /search dilarang robots.txt dan news sitemap-nya mati, jadi dipakai sitemap biasa (sekitar 3 hari).
    Isinya hanya link dan tanggal: judul sementara disusun dari link, lalu diganti judul asli ketika
    halaman artikelnya diambil. Jam terbit tidak ada di mana pun, jadi tidak diisi.
    """
    baris = _unduh_simpan(klien, "https://tirto.id/sitemap/s/sitemap_latest.xml", _baca_loc)
    if baris is None:
        return []
    baris = [(_judul_dari_link(link), link, tgl) for link, tgl in baris]
    if not any(j for j, _, _ in baris):
        raise StrukturBerubah("sitemap tidak memuat link artikel")
    return [{**_artikel("Tirto", judul, link, parse_tanggal(tgl), tgl), "_judul_sementara": True}
            for judul, link, tgl in baris if cocok_semua_kata(judul, tema)]


# ------------------------------------------------------------------- Jawa Pos
def jawa_pos(klien, tema, halaman, mulai, akhir):
    """
    Daftar artikel ada di JSON halaman pencarian, link-nya di HTML; dicocokkan lewat article_id.
    Tanpa filter tanggal dan urutannya hanya kira-kira terbaru dulu, jadi semua halaman yang diminta dibaca.
    """
    hasil, sudah = [], set()
    for p in range(1, halaman + 1):
        r = klien.ambil(f"https://www.jawapos.com/search?{urlencode({'q': tema, 'page': p})}")
        if not r.ok:
            break
        sup = _sup(r.teks)
        try:
            daftar = json.loads(sup.select_one("script#__NEXT_DATA__").string)["props"]["pageProps"]["initialArticles"]
            daftar = {str(a["article_id"]): a for a in daftar if a.get("title")}
        except (AttributeError, KeyError, TypeError, ValueError):
            raise StrukturBerubah("halaman pencarian tidak lagi memuat daftar artikel (__NEXT_DATA__)")
        link = {}
        for a in sup.select("a[href]"):
            u = urlsplit(urljoin("https://www.jawapos.com", a["href"]))
            m = re.search(r"/(\d{6,})/[^/]+/?$", u.path)
            if m and domain_utama(u.geturl()) == "jawapos.com":
                link.setdefault(m[1], f"https://{u.netloc}{u.path}")
        if daftar and not daftar.keys() & link.keys():
            raise StrukturBerubah("link artikel tidak ditemukan di halaman pencarian")
        if daftar.keys() - link.keys():
            klien.log(f"⚠️ {len(daftar.keys() - link.keys())} artikel dilewati karena link-nya tidak ditemukan")
        baru = [i for i in daftar if i in link and i not in sudah]
        if not baru:
            break
        sudah.update(baru)
        for i in baru:
            a = daftar[i]
            nama = [rapikan(o.get("name")) for o in a.get("authors") or [] if isinstance(o, dict)]
            hasil.append(_artikel("Jawa Pos", a["title"], link[i], parse_tanggal(a.get("published_at")), a.get("published_at"),
                                  a.get("description"), penulis=", ".join(filter(None, nama))))
    return hasil


# ----------------------------------------------------------------------- Tempo
def tempo(klien, tema, halaman, mulai, akhir):
    """
    API JSON Tempo. Dari server luar negeri (Streamlit Cloud, GitHub) hampir selalu ditolak
    dengan HTTP 403; dari jaringan Indonesia normal. Penolakan dilaporkan apa adanya.
    """
    hasil, limit = [], 20
    acuan = f"https://www.tempo.co/search?{urlencode({'q': tema})}"
    klien.ambil(acuan)
    saring = 'domain.domain = "www.tempo.co"'
    if mulai and akhir:
        a, b = batas_hari_unix(mulai, akhir)
        saring = f"unix_published_at >= {a} AND unix_published_at <= {b} AND {saring}"
    for p in range(halaman):
        r = klien.minta("POST", "https://www.tempo.co/api/search/articles",
                        json={"q": tema, "offset": p * limit, "limit": limit,
                              "attributesToSearchOn": ["title_digital"], "filter": saring,
                              "sort": ["unix_published_at:desc"]},
                        headers={"Accept": "application/json", "Origin": "https://www.tempo.co", "Referer": acuan})
        if not r.ok:
            break
        try:
            data = json.loads(r.teks)
            hits = data["hits"]
        except (ValueError, KeyError, TypeError):
            raise StrukturBerubah("API tidak lagi mengembalikan 'hits'")
        for a in hits:
            if a.get("title_digital") and a.get("canonical_url"):
                ringkas = " ".join(a.get("summary") or []) or bersihkan_isi_html(a.get("description"))
                hasil.append(_artikel("Tempo.co", a["title_digital"], f"https://www.tempo.co/{a['canonical_url']}",
                                      dari_unix(a.get("unix_published_at")) or dari_iso(a.get("published_at")),
                                      a.get("published_at"), ringkas))
        if len(hits) < limit or (p + 1) * limit >= data.get("estimatedTotalHits", 0):
            break
    return hasil


# ------------------------------------------------------------ The Conversation
def the_conversation(klien, tema, halaman, mulai, akhir):
    hasil = []
    for p in range(1, halaman + 1):
        q = {"q": tema, "sort": "relevancy", "language": "id"}
        if mulai and akhir:
            q.update(date="custom", date_from=mulai.isoformat(), date_to=akhir.isoformat())
        if p > 1:
            q["page"] = p
        r = klien.ambil(f"https://theconversation.com/id/search?{urlencode(q)}")
        if not r.ok:
            break
        item = _sup(r.teks).select("article.result.published")
        for art in item:
            a = art.select_one("h3 a[href]")
            if not a:
                continue
            w = art.select_one("time[datetime]")
            hasil.append(_artikel("The Conversation", a.get("title") or _teks(a),
                                  urljoin("https://theconversation.com", a["href"]),
                                  dari_iso(w["datetime"]) if w else None, _teks(w),      # atributnya UTC
                                  _teks(art.select_one("div.grid-nine > p:not(.byline)"))))
        if len(item) < 10:
            break
    return hasil


# ---------------------------------------------------------------------- Antara
def antara(klien, tema, halaman, mulai, akhir):
    """Terbaru dulu, 15 per halaman, tanpa filter tanggal di situsnya."""
    hasil = []
    for p in range(1, halaman + 1):
        q = {"q": tema}
        if p > 1:
            q["page"] = p
        r = klien.ambil(f"https://www.antaranews.com/search?{urlencode(q)}")
        if not r.ok:
            break
        baru = []
        for a in _sup(r.teks).select("div.col-md-7 h2.h5 a[href]"):
            kotak = a.find_parent("div", class_="col-md-7")
            teks = _teks(kotak.select_one(".card__post__author-info"))
            tgl, tol = parse_tanggal_toleransi(teks)
            baru.append(_artikel("Antara", a.get("title") or _teks(a), a["href"], tgl, teks,
                                 _teks(kotak.find("p")), toleransi=tol))
        hasil += baru
        if not baru or _terlalu_lama(baru, mulai):
            break
    return hasil


# ---------------------------------------------------------------------- DAFTAR
@dataclass(frozen=True)
class Sumber:
    nama: str
    ambil: Callable
    catatan: str = ""
    saat_ditolak: str = ""      # saran yang ditambahkan ke laporan ketika situs menolak


_TERBARU = "hanya beberapa hari terakhir"
_LOKAL = ("Situs ini biasa menolak server cloud, tapi normal dari koneksi di Indonesia: "
          "jalankan aplikasi di komputer sendiri (caranya di README)")


def _kanal(pola, *nama):
    return [pola.format(n) for n in nama]


SUMBER = {s.nama: s for s in [
    Sumber("CNBC Indonesia", _transmedia_api("CNBC Indonesia", "https://www.cnbcindonesia.com/api/v2/search-result", "1 4")),
    Sumber("CNN Indonesia", _transmedia_api("CNN Indonesia", "https://www.cnnindonesia.com/api/v3/search", "1")),
    Sumber("Detik", detik),
    Sumber("Kompas", kompas, "bisa menolak server cloud", _LOKAL),
    Sumber("Republika", republika),
    Sumber("Liputan6", liputan6),
    Sumber("Kumparan", _dari_sitemap("Kumparan", _kanal(
        "https://kumparan.com/sitemap_channel_{}.xml", "news", "bisnis", "tekno-sains", "entertainment",
        "otomotif", "woman", "mom", "food-travel", "bola-sports", "bolanita")), _TERBARU),
    Sumber("Tempo.co", tempo, "sering menolak server luar negeri", _LOKAL),
    Sumber("The Conversation", the_conversation, "sedikit artikel per minggu"),
    Sumber("Antara", antara),
    Sumber("Tribunnews", _dari_sitemap("Tribunnews", _kanal(
        "https://www.tribunnews.com/{}/sitemap-news.xml", "nasional", "regional", "internasional", "bisnis",
        "metropolitan", "new-economy", "kesehatan", "pendidikan", "techno", "seleb", "sport", "lifestyle",
        "otomotif", "travel")), _TERBARU, _LOKAL),
    Sumber("Suara.com", _dari_sitemap("Suara.com", _kanal(
        "https://www.suara.com/{}/sitemap-news.xml", "news", "bisnis", "kotaksuara", "tekno", "health",
        "lifestyle", "entertainment", "otomotif", "bola", "sport")), _TERBARU),
    Sumber("Jawa Pos", jawa_pos),
    Sumber("TVOne", _dari_sitemap("TVOne", ["https://www.tvonenews.com/sitemap/news/news-sitemap.xml"]), _TERBARU),
    Sumber("Metro TV", _dari_sitemap("Metro TV", ["https://www.metrotvnews.com/sitemap/sitemap-news.xml"]), _TERBARU),
    Sumber("Media Indonesia", _dari_indeks("Media Indonesia", "https://mediaindonesia.com/sitemap.xml"), _TERBARU),
    Sumber("Katadata", _dari_sitemap("Katadata", _kanal(
        "https://katadata.co.id/sitemap/{}/sitemap_news.xml", "berita", "finansial", "digital", "ekonomi-hijau",
        "indepth", "lifestyle", "infografik", "info")), _TERBARU),
    Sumber("Bisnis.com", _dari_indeks("Bisnis.com", "https://www.bisnis.com/sitemap.xml",
                                      r"^/(?:rss|feed|interaktif|spektrum|wp-[^/]*|admin|cdn-cgi)/"), _TERBARU),
    Sumber("Tirto", tirto, "hanya beberapa hari terakhir, tanpa jam terbit"),
]}
