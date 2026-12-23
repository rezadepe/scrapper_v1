import threading
from datetime import date, datetime, timedelta

import pytest

from scraper_engine import SUMBER, cari, pencarian, sekarang_wib
from scraper_engine.jaringan import Klien
from scraper_engine.konten import ambil_konten, ekstrak
from scraper_engine.sumber import Sumber, _artikel

P = "".join(f"<p>Kalimat isi berita nomor {i} yang cukup panjang untuk dihitung sebagai paragraf.</p>" for i in range(8))
LD = """<script type="application/ld+json">{"@type":"NewsArticle","datePublished":"2026-11-25T14:30:39+07:00","author":[{"name":"Intan P"},{"name":"Budi S"}]}</script>"""


@pytest.mark.parametrize("url, html", [
    ("https://ekonomi.republika.co.id/berita/1/x", f'<div class="a-body">{P}</div>'),
    ("https://kumparan.com/a/1", f'<article id="content-wrapper">{P}</article>'),
    ("https://theconversation.com/x-1", f'<div class="content-body" itemprop="articleBody">{P}</div>'),
    ("https://www.liputan6.com/news/read/1/x", f'<div class="article-content-body">{P}</div>'),
    ("https://www.detik.com/pop/d-1/x", f'<div class="detail__body font-helvetica">{P}</div>'),
    ("https://www.suara.com/news/1", f'<div class="article-content">{P}</div>'),
    ("https://www.tribunnews.com/n/1/x", f'<div class="side-article txt-article">{P}</div>'),
    ("https://www.antaranews.com/berita/1/x", f'<div class="wrap__article-detail-content post-content">{P}</div>'),
    ("https://www.tvonenews.com/berita/1-x", f'<div class="detail-content">{P}</div>'),
    ("https://mediaindonesia.com/x/1/y", f'<div class="article">{P}</div>'),
    ("https://tirto.id/x-ie6L", f'<div class="content-text-editor">{P}</div>'),
    ("https://www.jawapos.com/n/1/x", '<div class="prose max-w-none">' + P.replace("<p>", "<div><p>").replace("</p>", "</p></div>") + "</div>"),
    ("https://www.jawapos.com/n/1/x", '<div class="prose">' + P.replace("p>", "div>") + "<div>Baca juga: berita lain</div></div>"),
])
def test_selector_tiap_domain(url, html):
    h = ekstrak(f"<html>{LD}<body><p>Menu</p>{html}</body></html>", url)
    assert h.cara == "selector" and h.teks.startswith("Kalimat isi") and h.teks.count("Kalimat") == 8
    assert h.penulis == "Intan P, Budi S" and h.tanggal == datetime(2026, 11, 25, 14, 30, 39)


def test_tetap_bekerja_saat_nama_class_berubah():
    h = ekstrak(f'<div class="nama-baru-xyz">{P}</div><div class="lain"><p>{"Iklan panjang sekali " * 5}</p></div>', "https://kumparan.com/a")
    assert h.cara == "tebakan" and "Iklan" not in h.teks


def test_sampah_dibuang_tapi_isi_tidak():
    h = ekstrak(f"""<div class="read__content"><p class="roads-heading">Paragraf pembuka yang harus tetap ada.</p>{P}
      <div class="ads-on-body"><p>IKLAN</p></div><p>Baca juga: berita lain</p></div>""", "https://x.kompas.com/read/1")
    assert "pembuka" in h.teks and "IKLAN" not in h.teks and "Baca juga" not in h.teks


def test_kompas_ambil_semua_halaman_dan_video_dilewati(net):
    net.pasang("kompas.com", f'<div class="read__content">{P}</div>')
    ambil_konten(Klien(), "https://money.kompas.com/read/1")
    assert net.urls == ["https://money.kompas.com/read/1?page=all"]
    assert ambil_konten(Klien(), "https://video.kompas.com/watch/1/x").status == "video" and len(net.urls) == 1


def test_metro_paragraf_br_video_dan_nama_situs_bukan_penulis(net):
    isi = "<br><br>".join(f"Kalimat isi berita nomor {i} yang cukup panjang untuk dihitung." for i in range(8))
    net.pasang("metrotvnews.com/read", f"""<meta name="author" content="Metro TV">{LD.replace('[{"name":"Intan P"},{"name":"Budi S"}]', '{"name":"Metrotvnews.com"}')}
      <div class="news-text">{isi}<br><b>Baca juga:</b> <a href="#">Judul lain</a><br><p>Penutup.</p></div>""")
    h = ambil_konten(Klien(), "https://www.metrotvnews.com/read/abc-x")
    assert h.cara == "selector" and h.teks.count("Kalimat") == 8 and h.teks.endswith("Penutup.") and "Judul lain" not in h.teks
    assert h.penulis == ""
    assert ambil_konten(Klien(), "https://www.metrotvnews.com/play/abc-x").status == "video" and len(net.urls) == 1


@pytest.mark.parametrize("url, nama", [
    ("https://mediaindonesia.com/x/1/y", "mediaindonesia.com developer"), ("https://www.tvonenews.com/x", "tvOne"),
    ("https://www.jawapos.com/n/1/x", "Jawa Pos"), ("https://katadata.co.id/x", "Katadata"), ("https://tirto.id/x-ie6L", "Tirto.ID"),
])
def test_nama_situs_tidak_dianggap_penulis(url, nama):
    assert ekstrak(f'<meta name="author" content="{nama}"><div>{P}</div>', url).penulis == ""


def test_katadata_tanggal_memakai_spasi():
    h = ekstrak(f'{LD.replace("25T14", "25 14")}<div class="detail-body">{P}</div>', "https://katadata.co.id/berita/1/x")
    assert h.tanggal == datetime(2026, 11, 25, 14, 30, 39) and h.penulis == "Intan P, Budi S"


def test_jawapos_ambil_semua_halaman(net):
    net.pasang("jawapos.com", f'<div class="prose">{P}</div>')
    ambil_konten(Klien(), "https://www.jawapos.com/n/2611250288/x")
    assert net.urls == ["https://www.jawapos.com/n/2611250288/x?page=all"]


def test_tribun_satu_halaman_dan_penulis(net):
    u = "https://www.tribunnews.com/n/1/x"
    net.pasang(u, f'<div id="penulis">Penulis: <a>Abdi R</a></div><div class="txt-article">{P}</div>')
    assert ambil_konten(Klien(), u).penulis == "Abdi R" and net.urls == [u + "?page=all"]


def test_sekering_menghentikan_situs_mati(net):
    net.pasang("mati.com", __import__("requests").ConnectionError())
    k = Klien()
    status = [k.ambil(f"https://mati.com/{i}").status for i in range(10)]
    assert status == ["jaringan"] * 3 + ["dilewati"] * 7 and len(net.request) == 9


# ---------------------------------------------------------------- pencarian
def _pasang_sumber(monkeypatch, **fungsi):
    for n, f in fungsi.items():
        monkeypatch.setitem(SUMBER, n, Sumber(n, f))


def test_pesan_error_tidak_menjadi_isi_atau_sentimen(monkeypatch, net):
    _pasang_sumber(monkeypatch, Uji=lambda *a: [_artikel("Uji", "Pemerintah umumkan program", "https://contoh.id/1", sekarang_wib())])
    net.pasang("contoh.id", "Gagal", 403)
    h = cari("program", ["Uji"])
    a = h.artikel[0]
    assert a["konten"] is None and a["sentimen"] == "Netral" and "tidak terambil" in a["catatan"] and "ringkasan" not in a
    assert h.laporan[0].isi_gagal == 1


def test_satu_sumber_rusak_tidak_menjatuhkan_yang_lain(monkeypatch):
    _pasang_sumber(monkeypatch, Rusak=lambda *a: 1 / 0, Baik=lambda *a: [_artikel("Baik", "J", "https://a.id/1", sekarang_wib())])
    h = cari("x", ["Rusak", "Baik"], ambil_konten=False)
    assert len(h.artikel) == 1 and [l.status for l in h.laporan] == ["error", "ok"] and h.ada_masalah


def test_duplikat_link_pelacak_dan_tanggal_kosong(monkeypatch):
    _pasang_sumber(monkeypatch, U=lambda *a: [_artikel("U", "J", "https://a.id/1?utm_source=x&page=all#top"), _artikel("U", "J", "https://a.id/1")])
    a, = cari("x", ["U"], date(2026, 11, 1), date(2026, 11, 2), ambil_konten=False).artikel
    assert a["link"] == "https://a.id/1" and "cek manual" in a["catatan"] and "_toleransi" not in a


def test_waktu_relatif_dipastikan_dari_halaman_artikel(monkeypatch, net):
    """'9 jam lalu' yang jatuh di sekitar tengah malam ditentukan dari waktu terbit sebenarnya."""
    hari = datetime(2026, 11, 25)
    _pasang_sumber(monkeypatch, U=lambda *a: [_artikel("U", f"J{i}", f"https://a.id/{i}", hari - timedelta(minutes=20),
                                                       toleransi=timedelta(hours=1)) for i in (1, 2)])
    net.pasang("a.id/1", f"{LD.replace('14:30:39', '00:05:00')}<div>{P}</div>")
    net.pasang("a.id/2", f"{LD.replace('25T14:30:39', '24T23:40:00')}<div>{P}</div>")
    h = cari("x", ["U"], hari.date(), hari.date())
    assert [a["link"] for a in h.artikel] == ["https://a.id/1"] and h.artikel[0]["tanggal"] == datetime(2026, 11, 25, 0, 5)


def test_progress_dipanggil_dari_thread_utama(monkeypatch, net):
    _pasang_sumber(monkeypatch, U=lambda *a: [_artikel("U", "J", f"https://a{i}.id/1") for i in range(8)])
    net.pasang(".id/1", f"<div>{P}</div>")
    thread = set()
    cari("x", ["U"], progress_callback=lambda p: thread.add(threading.get_ident()))
    assert thread == {threading.get_ident()}


def test_konten_gagal_dicoba_lagi_yang_sukses_disimpan(net):
    net.pasang("a.id", "x", 500)
    assert pencarian._konten_dengan_cache(Klien(), "https://a.id/1").teks is None
    net.pasang("a.id", f"<div>{P}</div>")
    assert pencarian._konten_dengan_cache(Klien(), "https://a.id/1").teks
    n = len(net.request)
    pencarian._konten_dengan_cache(Klien(), "https://a.id/1")
    assert len(net.request) == n


def test_jeda_per_domain(monkeypatch):
    from scraper_engine import jaringan
    tidur = []
    monkeypatch.setattr(jaringan, "_tidur", tidur.append)
    for d in ("satu.id", "dua.id", "satu.id"):
        jaringan._tunggu_giliran(d, 1.0)
    assert len(tidur) == 1 and 0.9 < tidur[0] < 1.5
