"""Potongan HTML meniru struktur nyata tiap situs (diperiksa 23 Des 2026), isinya karangan."""
from datetime import date, datetime

import pytest

from scraper_engine import SUMBER, cari_satu_sumber, sekarang_wib

A, B = date(2026, 11, 24), date(2026, 11, 25)
KATA = "BI & OJK #rupiah +5%"

DETIK = """<article class="list-content__item"><h3 class="media__title"><a href="https://news.detik.com/berita/d-1/x">Judul A</a></h3>
<h2 class="media__subtitle">detikNews</h2><div class="media__date"><span d-time="1795541400" title="Rabu, 25 Nov 2026 00:30 WIB"></span></div></article>"""


def test_detik_jam_wib(net):
    net.pasang("detik.com", DETIK)
    (a,), lap = cari_satu_sumber("Detik", "x", 1, B, B)
    assert a["tanggal"] == datetime(2026, 11, 25, 0, 30) and a["sumber"] == "Detik (detikNews)" and lap.status == "ok"


def test_kompas_filter_tanggal_dan_jam_dari_url(net):
    net.pasang("search.kompas.com", """<div class="articleItem"><a class="article-link" href="https://money.kompas.com/read/2026/11/25/071000426/judul">
      <h2 class="articleTitle">Judul K</h2><div class="articlePost"><div class="articlePost-date">25 November 2026</div></div></a></div>""")
    (a,), _ = cari_satu_sumber("Kompas", "x", 1, A, B)
    assert a["tanggal"] == datetime(2026, 11, 25, 7, 10)
    assert "start_date=2026-11-24" in net.urls[0] and "sort=latest" in net.urls[0]


def test_republika_potongan_tanggal_dan_buang_template(net):
    def isi(url):
        hari = url.split("startdate=")[1][:10]
        return f"""<div class="news-item"><div class="news-title"><a href="#"></a></div><div class="news-source">01 January 1970, 07:00</div></div>
        <div class="news-item"><div class="news-title"><a href="https://republika.co.id/berita//{hari}/a">Judul {hari}</a></div>
        <div class="news-source">8 jam yang lalu</div></div>"""
    net.pasang("republika.co.id", isi)
    artikel, _ = cari_satu_sumber("Republika", "x", 3, A, B)
    assert len(artikel) == 2 == len(net.urls)            # satu request per hari, bukan ?page=
    assert abs((sekarang_wib() - artikel[0]["tanggal"]).total_seconds() - 8 * 3600) < 60


ITEM_L6 = """<article class="articles--iridescent-list--item" data-title="{j}"><a data-template-var="url" href="https://www.liputan6.com/news/read/{n}/x">x</a>
<time datetime="{t}+07:00">x</time></article>"""


def test_liputan6_pakai_tag_dan_berhenti_di_tanggal_lama(net):
    net.pasang("/tag/bank-indonesia", ITEM_L6.format(j="Baru", n=1, t="2026-11-25T10:00:00"))
    net.pasang("/tag/bank-indonesia?page=2", ITEM_L6.format(j="Lama", n=2, t="2026-10-01T10:00:00"))
    artikel, _ = cari_satu_sumber("Liputan6", "Bank Indonesia", 5, A, B)
    assert len(artikel) == 2 and len(net.urls) == 2 and not any("/search" in u for u in net.urls)


def test_liputan6_tanpa_tag_mencari_di_indeks(net):
    net.pasang("/tag/", status=404)
    net.pasang("/indeks/", """<article class="articles--rows--item"><a data-template-var="url" href="https://www.liputan6.com/news/read/1/x" title="Kata unik muncul"></a>
      <time datetime="2026-11-25T10:00:00+07:00"></time></article><article class="articles--rows--item"><a data-template-var="url"
      href="https://www.liputan6.com/news/read/2/x" title="Berita lain"></a></article>""")
    artikel, lap = cari_satu_sumber("Liputan6", "unik", 3, A, B)
    assert [a["judul"] for a in artikel] == ["Kata unik muncul"] and lap.status == "ok"


XML = """<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">
<url><loc>https://x.com/1</loc><news:news><news:publication_date>2026-11-25T08:00:00+07:00</news:publication_date><news:title>Pakar psikologi soroti kerja</news:title></news:news></url>
<url><loc><![CDATA[https://x.com/2]]></loc><news:news><news:publication_date>2026-11-25T09:00:00+07:00</news:publication_date><news:title><![CDATA[Partai umumkan calon]]></news:title>
<news:keywords>politik,psi-jakarta</news:keywords></news:news></url></urlset>"""


@pytest.mark.parametrize("nama", ["Kumparan", "Tribunnews", "Suara.com"])
def test_sitemap_cocok_per_kata(net, nama):
    net.pasang("sitemap", XML)
    (a,), lap = cari_satu_sumber(nama, "PSI", 1, A, B)
    assert a["link"] == "https://x.com/2" and a["tanggal"].hour == 9
    net.request.clear()
    cari_satu_sumber(nama, "psikologi", 1, A, B)
    assert not net.request, "sitemap harus dipakai ulang, bukan diunduh lagi"


def test_tempo_utc_dan_batas_hari_wib(net):
    net.pasang("tempo.co/search", "<html></html>")
    net.pasang("api/search", {"hits": [{"title_digital": "T", "canonical_url": "a/b", "unix_published_at": 1795541400,
                                        "published_at": "2026-11-24T17:30:00Z"}], "estimatedTotalHits": 1})
    (a,), _ = cari_satu_sumber("Tempo.co", "x", 1, B, B)
    assert a["tanggal"] == datetime(2026, 11, 25, 0, 30)
    batas = int(net.request[-1][2]["filter"].split(">= ")[1].split()[0])
    assert batas <= 1795541400 < batas + 86400


def test_the_conversation_utc_ke_wib(net):
    net.pasang("theconversation.com", """<article class="result published"><h3><a href="/judul-1">Judul</a></h3>
      <time datetime="2026-11-24T20:07:14Z">Diterbitkan: November 24, 2026</time></article>""")
    (a,), _ = cari_satu_sumber("The Conversation", "x", 1, A, B)
    assert a["tanggal"] == datetime(2026, 11, 25, 3, 7, 14) and a["link"] == "https://theconversation.com/judul-1"


def test_antara_abaikan_kolom_samping(net):
    net.pasang("antaranews.com", """<div class="row"><div class="col-md-7"><h2 class="h5"><a href="https://www.antaranews.com/berita/1/a" title="Judul">Judul</a></h2>
      <div class="card__post__author-info"><span>19 menit lalu</span></div><p>Ringkas</p></div></div>
      <div class="col-md-4"><h3 class="post_title"><a href="https://www.antaranews.com/berita/2/populer">Populer</a></h3></div>""")
    artikel, _ = cari_satu_sumber("Antara", "x", 1)
    assert [a["judul"] for a in artikel] == ["Judul"] and artikel[0]["ringkasan_redaksi"] == "Ringkas"


@pytest.mark.parametrize("nama", ["CNBC Indonesia", "CNN Indonesia", "Detik", "Kompas", "Republika", "Tempo.co", "The Conversation", "Antara"])
def test_kata_kunci_terkirim_utuh(net, nama):
    from urllib.parse import parse_qs, urlsplit
    net.pasang("", {"status": "success", "data": [], "hits": []})
    cari_satu_sumber(nama, KATA, 1, A, B)
    assert any([KATA] in parse_qs(urlsplit(u).query).values() for u in net.urls)


@pytest.mark.parametrize("nama", list(SUMBER))
@pytest.mark.parametrize("isi, kode, harapan", [
    ("<title>Just a moment...</title>", 403, "diblokir"),
    ("<html>awswafintegration</html>", 202, "diblokir"),
    (__import__("requests").ConnectionError("putus"), 200, "jaringan"),
    ("rusak", 500, "http_error"),
])
def test_kegagalan_dilaporkan_dengan_benar(net, nama, isi, kode, harapan):
    net.pasang("", isi, kode)
    artikel, lap = cari_satu_sumber(nama, "x", 3, A, B)
    assert artikel == [] and lap.status == harapan
    assert len(net.request) <= 3 * 14


@pytest.mark.parametrize("nama", ["CNBC Indonesia", "CNN Indonesia", "Tempo.co", "Kumparan"])
def test_format_api_berubah_dilaporkan(net, nama):
    net.pasang("", "<html>halaman baru</html>")
    assert cari_satu_sumber(nama, "x", 1, A, B)[1].status == "struktur_berubah"
