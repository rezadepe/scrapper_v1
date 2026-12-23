"""
Ambil isi, penulis, dan waktu terbit persis dari halaman artikel.

Urutan pencarian isi: selector khusus domain -> itemprop=articleBody -> tebakan
berdasarkan wadah dengan paragraf terbanyak. Lapis terakhir membuat engine tetap
bekerja ketika situs mengganti nama class (yang terjadi di Kumparan 9 Des dan
Republika 21 Des 2026). `cara` mencatat lapis mana yang berhasil.
"""
import json
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from bs4 import BeautifulSoup

from .jaringan import domain_utama
from .tanggal import dari_iso
from .teks import rapikan

PANJANG_MINIMAL = 200
SELECTOR = {
    "cnbcindonesia.com": ["div.detail-text"],
    "cnnindonesia.com": ["div.detail-text"],
    "detik.com": ["div.detail__body-text", "div.detail__body"],
    "kompas.com": ["div.read__content"],
    "republika.co.id": ["div.a-body", "div.article-content"],
    "liputan6.com": ["div.article-content-body"],
    "kumparan.com": ["article#content-wrapper", "main[data-qa-id=article-main]"],
    "theconversation.com": ["div[itemprop=articleBody]"],
    "antaranews.com": ["div.post-content"],
    "tribunnews.com": ["div.txt-article"],
    "suara.com": ["div.article-content"],
}
HALAMAN_VIDEO = re.compile(r"^https?://(?:20\.detik|video\.[^/]+)|/(?:video|foto)/", re.I)
_KELAS_BUANG = re.compile(r"(?:^|[\s_-])(?:baca-?juga|ads?|advert\w*|iklan|related|terkait|paradetail|alert|text-muted|comment\w*)(?:$|[\s_-])", re.I)
_PARAGRAF_BUANG = re.compile(r"^(?:baca juga|lihat juga|simak juga|pilihan editor|pilihan redaksi|scroll to continue|advertisement)\b", re.I)


@dataclass
class HasilKonten:
    teks: Optional[str] = None
    status: str = "ok"           # ok | video | struktur_berubah | status dari jaringan.Respons
    cara: str = ""
    penulis: str = ""
    tanggal: Optional[datetime] = None
    pesan: str = ""


def _isi_wadah(wadah):
    wadah = BeautifulSoup(str(wadah), "html.parser")
    for t in wadah.find_all(["script", "style", "iframe", "table", "figure", "aside", "form"]):
        t.decompose()
    for t in wadah.find_all(class_=True):
        if not t.decomposed and _KELAS_BUANG.search(" ".join(t.get("class") or [])):
            t.decompose()
    baris = [rapikan(p.get_text(" ", strip=True)) for p in wadah.find_all("p")]
    isi = " ".join(b for b in baris if b and not _PARAGRAF_BUANG.match(b))
    penuh = rapikan(wadah.get_text(" ", strip=True))
    # Sebagian halaman memisahkan paragraf dengan <br>, bukan <p>
    return isi if len(isi) >= 0.5 * len(penuh) else penuh


def _tebak_wadah(soup):
    skor = {}
    for p in soup.find_all("p"):
        n = len(rapikan(p.get_text(" ", strip=True)))
        if n >= 60 and p.parent:
            skor.setdefault(id(p.parent), [0, 0, p.parent])
            skor[id(p.parent)][0] += n
            skor[id(p.parent)][1] += 1
    terbaik = max(skor.values(), key=lambda s: s[0], default=None)
    return terbaik[2] if terbaik and terbaik[0] >= 500 and terbaik[1] >= 3 else None


def _metadata(soup, url):
    """Penulis & waktu terbit dari JSON-LD, lalu meta tag."""
    penulis, tanggal = [], None
    for s in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(s.string or s.get_text() or "", strict=False)
        except ValueError:
            continue
        antrean = data if isinstance(data, list) else [data]
        for d in antrean:
            if not isinstance(d, dict):
                continue
            antrean = antrean if "@graph" not in d else antrean + [x for x in d["@graph"] if isinstance(x, dict)]
        for d in antrean:
            if not isinstance(d, dict) or not re.search(r"Article|Posting", str(d.get("@type"))):
                continue
            tanggal = tanggal or dari_iso(str(d.get("datePublished") or ""))
            orang = d.get("author") or []
            for o in orang if isinstance(orang, list) else [orang]:
                nama = o.get("name") if isinstance(o, dict) else o
                if isinstance(nama, str):
                    penulis.append(nama)
    if not penulis:
        for n in ("content_author", "author"):
            penulis = [m.get("content", "") for m in soup.find_all("meta", attrs={"name": n})]
            if any(p.strip() for p in penulis):
                break
    if not penulis or not any(penulis):
        t = soup.select_one("[data-qa-id=story-author-section] [data-qa-id=avatar-header-title], #penulis a")
        penulis = [t.get_text(" ", strip=True)] if t else []
    if not tanggal:
        m = soup.find("meta", property="article:published_time")
        tanggal = dari_iso(m.get("content", "")) if m else None
    merek = domain_utama(url).split(".")[0]
    bersih = []
    for p in map(rapikan, penulis):
        if p and p not in bersih and not p.startswith("http") and \
                not (merek != "kumparan" and re.search(rf"{merek}|cyber media|redaksi", p, re.I)):
            bersih.append(p)
    return ", ".join(bersih), tanggal


def ekstrak(html, url):
    soup = BeautifulSoup(html, "html.parser")
    penulis, tanggal = _metadata(soup, url)
    domain, teks, cara = domain_utama(url), "", ""
    if domain == "tempo.co":       # isi terpecah di banyak wadah ber-id sama
        teks = rapikan(" ".join(_isi_wadah(w) for w in soup.find_all("div", id="content-wrapper")
                                if "paywall-content" not in (w.get("class") or [])))
        cara = "selector"
    for css in SELECTOR.get(domain, []) + ["[itemprop=articleBody]"]:
        if len(teks) >= PANJANG_MINIMAL:
            break
        for w in soup.select(css):
            calon = _isi_wadah(w)
            if len(calon) > len(teks):
                teks, cara = calon, "selector" if css in SELECTOR.get(domain, []) else "itemprop"
    if len(teks) < PANJANG_MINIMAL:
        w = _tebak_wadah(soup)
        if w is not None:
            teks, cara = _isi_wadah(w), "tebakan"
    if not teks:
        return HasilKonten(None, "struktur_berubah", "", penulis, tanggal, "Isi tidak ditemukan di halaman")
    return HasilKonten(teks, "ok", cara, penulis, tanggal)


def ambil_konten(klien, url):
    if HALAMAN_VIDEO.search(url):
        return HasilKonten(None, "video", pesan="Halaman video/foto, tidak ada teks")
    # Kompas & Tribun memecah artikel panjang; ?page=all memuat semuanya sekaligus
    semua = domain_utama(url) in ("kompas.com", "tribunnews.com")
    r = klien.ambil(url.split("?")[0] + "?page=all" if semua else url)
    if not r.ok:
        return HasilKonten(None, r.status, pesan=r.pesan)
    return ekstrak(r.teks, url)
