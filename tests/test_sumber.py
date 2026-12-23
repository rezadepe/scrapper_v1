"""Potongan HTML meniru struktur nyata tiap situs (diperiksa 23 Des 2026), isinya karangan."""
from datetime import date, datetime

import pytest

from scraper_engine import SUMBER, cari, cari_satu_sumber, sekarang_wib, sumber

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


def test_liputan6_tag_hanya_berisi_berita_lama_mencari_di_indeks(net):
    """Kasus nyata 23 Des 2026: tag 'banjir' memuat 21 artikel, semuanya lebih tua dari rentang."""
    net.pasang("/tag/banjir", ITEM_L6.format(j="Banjir lama", n=1, t="2026-10-01T10:00:00"))
    net.pasang("/indeks/", "".join(f"""<article class="articles--rows--item"><a data-template-var="url" title="{'Banjir baru' if i == 5 else 'Lain'}"
      href="https://www.liputan6.com/news/read/{i + 10}/x"></a><time datetime="2026-11-25T10:00:00+07:00"></time></article>""" for i in range(20)))
    artikel, lap = cari_satu_sumber("Liputan6", "banjir", 3, A, B)
    assert {a["judul"] for a in artikel} == {"Banjir lama", "Banjir baru"} and lap.status == "ok"
    assert sum("/indeks/" in u for u in net.urls) == 3 and len(net.urls) == 4


def test_liputan6_tag_tidak_ada_bukan_gangguan(net):
    net.pasang("/tag/", status=404)
    net.pasang("/indeks/", "<html></html>")
    assert cari_satu_sumber("Liputan6", "xyz", 1, A, B)[1].status == "kosong"


XML = """<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">
<url><loc>https://x.com/1</loc><news:news><news:publication_date>2026-11-25T08:00:00+07:00</news:publication_date><news:title>Pakar psikologi soroti kerja</news:title></news:news></url>
<url><loc><![CDATA[https://x.com/2]]></loc><news:news><news:publication_date>2026-11-25T09:00:00+07:00</news:publication_date><news:title><![CDATA[Partai umumkan calon]]></news:title>
<news:keywords>politik,psi-jakarta</news:keywords></news:news></url></urlset>"""


@pytest.mark.parametrize("nama", ["Kumparan", "Tribunnews", "Suara.com", "TVOne", "Metro TV", "Katadata"])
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


@pytest.mark.parametrize("nama", ["CNBC Indonesia", "CNN Indonesia", "Detik", "Kompas", "Republika", "Tempo.co", "The Conversation", "Antara", "Jawa Pos"])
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


@pytest.mark.parametrize("nama", ["CNBC Indonesia", "CNN Indonesia", "Tempo.co", "Kumparan", "Jawa Pos", "TVOne", "Metro TV",
                                  "Media Indonesia", "Katadata", "Bisnis.com", "Tirto"])
def test_format_api_berubah_dilaporkan(net, nama):
    net.pasang("", "<html>halaman baru</html>")
    assert cari_satu_sumber(nama, "x", 1, A, B)[1].status == "struktur_berubah"


# --------------------------------------------------------- Sumber tambahan 23 Des 2026
def berita(*item):
    """Baris (link, judul, waktu) -> news sitemap, dengan spasi & CDATA seperti situs aslinya."""
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">' + "".join(
                f"""<url><loc>\n  {l}\n</loc><news:news><news:publication><news:name>X</news:name></news:publication>
                <news:publication_date> {t} </news:publication_date><news:title><![CDATA[ {j} ]]></news:title></news:news></url>"""
                for l, j, t in item) + "</urlset>")


def indeks(*url):
    return ('<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(f"<sitemap><loc>{u}</loc></sitemap>" for u in url) + "</sitemapindex>")


def halaman_jawapos(*item):
    import json
    data = {"props": {"pageProps": {"initialArticles": [
        {"article_id": i, "title": j, "slug": "s", "description": "Ringkas", "published_at": t, "authors": [{"name": "Dimas C"}]}
        for i, j, t in item]}}}
    return "".join(f'<div><a href="/nasional/{i}/s"><img></a><a href="/nasional/{i}/s?page=all">{j}</a></div>' for i, j, _ in item) + \
        f'<a href="/tag/banjir">Banjir</a><script id="__NEXT_DATA__" type="application/json">{json.dumps(data)}</script>'


def test_jawapos_gabungkan_json_dan_link(net):
    net.pasang("page=1", halaman_jawapos(("2611250288", "Banjir A", "2026-11-25 15:25:18"), ("2611190001", "Banjir B", "2026-11-19 08:00:00")))
    net.pasang("page=2", halaman_jawapos(("2611190001", "Banjir B", "2026-11-19 08:00:00"), ("2611250100", "Banjir C", "2026-11-25 07:00:00")))
    net.pasang("page=3", halaman_jawapos())
    artikel, lap = cari_satu_sumber("Jawa Pos", "banjir", 5, A, B)
    assert [a["judul"] for a in artikel] == ["Banjir A", "Banjir B", "Banjir C"] and lap.status == "ok" and len(net.urls) == 3
    a = artikel[0]
    assert a["link"] == "https://www.jawapos.com/nasional/2611250288/s"
    assert a["tanggal"] == datetime(2026, 11, 25, 15, 25, 18) and a["penulis"] == "Dimas C" and a["ringkasan_redaksi"] == "Ringkas"


def test_jawapos_link_hilang_dilaporkan(net):
    net.pasang("jawapos", halaman_jawapos(("2611250288", "Banjir", "2026-11-25 15:25:18")).replace("/nasional/", "#"))
    assert cari_satu_sumber("Jawa Pos", "x", 1, A, B)[1].status == "struktur_berubah"


@pytest.mark.parametrize("nama, url, link", [
    ("TVOne", "https://www.tvonenews.com/sitemap/news/news-sitemap.xml", "https://www.tvonenews.com/berita/1-banjir"),
    ("Metro TV", "https://www.metrotvnews.com/sitemap/sitemap-news.xml", "https://www.metrotvnews.com/read/a-banjir"),
    ("Katadata", "https://katadata.co.id/sitemap/ekonomi-hijau/sitemap_news.xml", "https://katadata.co.id/ekonomi-hijau/1/banjir"),
])
def test_sitemap_dengan_spasi_dan_cdata(net, nama, url, link):
    net.pasang("sitemap", berita())
    net.pasang(url, berita((link, "Banjir &quot;besar&quot; di Demak", "2026-11-25T08:00:00+07:00"), (link + "2", "Lain", "2026-11-25")))
    (a,), lap = cari_satu_sumber(nama, "banjir", 1, A, B)
    assert (a["link"], a["judul"], a["tanggal"]) == (link, 'Banjir "besar" di Demak', datetime(2026, 11, 25, 8)) and lap.status == "ok"


MI = "https://mediaindonesia.com/sitemap"


def test_media_indonesia_mencari_sitemap_dari_indeks(net):
    net.pasang(MI + ".xml", indeks(*[f"{MI}-{n}.xml" for n in (
        "tag-1", "news-article-969", "news-article-970", "news-editorial-4", "news-podium-3")], "https://lain.com/news.xml"))
    for n in ("article-969", "article-970", "editorial-4", "podium-3"):
        net.pasang(f"{MI}-news-{n}.xml", berita((f"https://mediaindonesia.com/x/{n}/banjir", f"Banjir {n}", "2026-11-25T08:00:00+07:00")))
    artikel, lap = cari_satu_sumber("Media Indonesia", "banjir", 1, A, B)
    assert len(artikel) == 4 and lap.status == "ok" and len(net.urls) == 5
    net.request.clear()
    cari_satu_sumber("Media Indonesia", "lain", 1, A, B)
    assert not net.request


def test_penelusuran_indeks_dibatasi_dan_mendahulukan_yang_terbaru(net):
    net.pasang(MI + ".xml", indeks(*[f"{MI}-news-article-{i}.xml" for i in range(1, 971)], f"{MI}-news-editorial-4.xml"))
    net.pasang(MI + "-news", berita(("https://mediaindonesia.com/x/1/banjir", "Banjir", "2026-11-25T08:00:00+07:00")))
    cari_satu_sumber("Media Indonesia", "banjir", 5, A, B)
    assert len(net.urls) == 10 and f"{MI}-news-article-970.xml" in net.urls and f"{MI}-news-editorial-4.xml" in net.urls


B_ = "https://www.bisnis.com/"


def test_bisnis_urlset_langsung_dan_jalur_terlarang(net):
    net.pasang(B_ + "sitemap.xml", berita((B_ + "read/1/banjir", "Banjir", "2026-11-25T08:00:00+07:00"),
                                          (B_ + "spektrum/2/banjir", "Banjir terlarang", "2026-11-25T08:00:00+07:00")))
    (a,), lap = cari_satu_sumber("Bisnis.com", "banjir", 1, A, B)
    assert a["link"] == B_ + "read/1/banjir" and lap.status == "ok"


def test_bisnis_indeks_bertingkat_paling_banyak_satu_tambahan(net):
    net.pasang(B_ + "sitemap.xml", indeks(B_ + "rss/news.xml", B_ + "news/a.xml", B_ + "news/b.xml"))
    net.pasang(B_ + "news/a.xml", indeks(B_ + "news/a1.xml"))
    net.pasang(B_ + "news/a1.xml", indeks(B_ + "news/terlalu-dalam.xml"))
    net.pasang(B_ + "news/b.xml", berita((B_ + "read/1/banjir", "Banjir", "2026-11-25T08:00:00+07:00")))
    artikel, _ = cari_satu_sumber("Bisnis.com", "banjir", 1, A, B)
    assert len(artikel) == 1 and len(net.urls) == 4


def test_bisnis_tanpa_news_sitemap_dilaporkan(net):
    net.pasang(B_, "<urlset><url><loc>https://www.bisnis.com/read/1</loc></url></urlset>")
    net.pasang(B_ + "sitemap.xml", indeks(*[f"{B_}sitemap-{i}.xml" for i in range(50)]))
    assert cari_satu_sumber("Bisnis.com", "x", 1, A, B)[1].status == "struktur_berubah" and len(net.urls) == 4
    net.request.clear()
    sumber._CACHE_SITEMAP.clear()
    net.pasang(B_ + "sitemap-", "ditolak", 403)
    assert cari_satu_sumber("Bisnis.com", "x", 1, A, B)[1].status == "diblokir" and len(net.urls) == 2


TIRTO = """<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://tirto.id/banjir-rendam-ribuan-rumah-di-demak-ie6L</loc>
<lastmod>2026-11-25</lastmod></url><url><loc>https://tirto.id/berita-lain-iABC</loc><lastmod>2026-11-25</lastmod></url></urlset>"""


def test_tirto_judul_sementara_diganti_judul_asli(net):
    net.pasang("sitemap_latest.xml", TIRTO)
    net.pasang("demak-ie6L", '<meta property="og:title" content="Banjir Rendam 2.000 Rumah di Demak - Tirto.ID"><div class="content-text-editor">'
               + "<p>Air naik sejak dini hari dan warga mengungsi ke balai desa.</p>" * 6 + "</div>")
    a, = cari("banjir", ["Tirto"], B, B, ambil_konten=False).artikel
    assert a["judul"] == "Banjir rendam ribuan rumah di demak" and "Judul disusun dari link" in a["catatan"]
    a, = cari("banjir", ["Tirto"], B, B).artikel
    assert a["judul"] == "Banjir Rendam 2.000 Rumah di Demak" and a["konten"].startswith("Air naik")
    assert a["tanggal"] == datetime(2026, 11, 25) and a["catatan"].startswith("Jam terbit tidak tersedia")
    assert not any(k.startswith("_") for k in a)


# ------------------------------------------------------------------ Kompas ditolak
ROBOTS = """User-agent: *
Disallow: /rahasia/
Sitemap: https://www.kompas.com/sitemap.xml
Sitemap: https://www.kompas.com/rahasia/news.xml
sitemap: https://www.kompas.com/sitemap-news.xml
"""


def test_kompas_ditolak_memakai_sitemap_resmi(net):
    net.pasang("search.kompas.com", "<html></html>", 202)
    net.pasang("robots.txt", ROBOTS)
    net.pasang("sitemap-news.xml", berita(("https://regional.kompas.com/read/2026/11/25/071000426/banjir?page=all", "Banjir di Demak", "2026-11-25T07:20:00+07:00"),
                                          ("https://regional.kompas.com/read/2026/11/25/081000426/lain", "Lain", "2026-11-25T08:10:00+07:00")))
    (a,), lap = cari_satu_sumber("Kompas", "banjir", 3, A, B)
    assert a["tanggal"] == datetime(2026, 11, 25, 7, 10) and a["link"].endswith("/banjir")
    assert lap.status == "ok" and "HTTP 202" in lap.pesan and "sitemap" in lap.pesan and "judul saja" in lap.pesan
    assert len(net.urls) == 3 and sum("search." in u for u in net.urls) == 1

    artikel, lap = cari_satu_sumber("Kompas", "gempa", 3, A, B)
    assert artikel == [] and lap.status == "diblokir" and "tidak ada judul terbaru yang cocok" in lap.pesan


@pytest.mark.parametrize("robots, kode, maks", [("x", 403, 2), ("User-agent: *", 200, 2), (ROBOTS, 200, 3)])
def test_kompas_cadangan_gagal_melaporkan_penolakan_asli(net, robots, kode, maks):
    net.pasang("sitemap", "ditolak", 403)
    net.pasang("search.kompas.com", "<html></html>", 202)
    net.pasang("robots.txt", robots, kode)
    artikel, lap = cari_satu_sumber("Kompas", "banjir", 3, A, B)
    assert artikel == [] and lap.status == "diblokir" and lap.pesan.startswith("HTTP 202") and len(net.urls) == maks


@pytest.mark.parametrize("nama", ["Kompas", "Tempo.co", "Tribunnews"])
def test_pesan_ditolak_memberi_jalan_keluar(net, nama):
    net.pasang("", "ditolak", 403)
    assert "jalankan aplikasi di komputer sendiri" in cari_satu_sumber(nama, "x", 1, A, B)[1].pesan


def test_health_check_tidak_menyebut_kompas_cadangan_sehat(net):
    from qa.health_check import cek
    net.pasang("read/", "<div class='read__content'>" + "<p>Isi berita yang cukup panjang untuk lolos batas minimal.</p>" * 6 + "</div>")
    net.pasang("search.kompas.com", "<html></html>", 202)
    net.pasang("robots.txt", ROBOTS)
    net.pasang("sitemap-news.xml", berita(("https://regional.kompas.com/read/2026/11/25/071000426/banjir", "Banjir", "2026-11-25T07:20:00+07:00")))
    h = cek("Kompas", "banjir", 1, A, B, 1)
    assert h["status"] == "menurun" and h["alasan"][0].startswith(sumber.AWALAN_CADANGAN) and h["pct_konten_berhasil"] == 100
