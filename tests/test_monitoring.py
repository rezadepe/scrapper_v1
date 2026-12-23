import io

import pandas as pd
import pytest
from data_uji import buat_artikel
from openpyxl import load_workbook
from pptx import Presentation

from monitoring import model as m
from monitoring.ekspor import buat_excel, buat_pptx

KAMUS = m.rapikan_kamus(pd.DataFrame([
    (True, "Topik", "Kurs", "rupiah, kurs"), (True, "Aktor", "Sri Mulyani", ""), (True, "Institusi", "BI", "Bank Indonesia"),
    (False, "Topik", "Pangan", "beras"), (True, "Topik", None, "x")], columns=m.KOLOM_KAMUS))


def tabel(koreksi=None, cek=(), query="", artikel=None):
    return m.bangun_tabel(artikel or buat_artikel()[0], ["rupiah"], KAMUS, m.tier_bawaan(), koreksi, cek, query)


def test_kategori_relevansi_tier():
    df = tabel()
    assert len(KAMUS) == 4 and KAMUS.loc[1, "kata_kunci"] == "Sri Mulyani"
    b = df[df["judul"].str.startswith("Bank Indonesia jaga")].iloc[0]
    assert (b["topik"], b["institusi"], b["relevansi"]) == ("Kurs", "BI", "Tinggi")
    assert df.loc[df["judul"].str.contains("beras"), "relevansi"].eq("Sedang").all()
    assert "Pangan" not in m.daftar_nilai(df["topik"])          # entri nonaktif
    assert df.loc[df["media"] == "Suara.com", "tier"].eq(3).all()


def test_koreksi_simpan_dan_kembali_ke_asli():
    df = tabel()
    link, asli = df["link"][0], df["sentimen"][0]
    baru = "Negatif" if asli != "Negatif" else "Positif"
    s = df.copy()
    s.loc[0, ["sentimen", "tier", "topik"]] = [baru, 4, "Topik baru"]
    s.loc[1, "terverifikasi"] = True
    k, v, n = m.terapkan_suntingan(df, s, {}, set())
    assert n == 2 and k[link] == {"sentimen": baru, "tier": 4, "topik": "Topik baru"} and v == {df["link"][1]}

    df2 = tabel(k, v).set_index("link")
    b = df2.loc[link]
    assert (b["sentimen"], b["sentimen_asli"], b["status"]) == (baru, asli, "Diedit manual")
    assert df2.loc[df["link"][1], "status"] == "Terverifikasi"

    s2 = tabel(k, v)
    s2.loc[0, "sentimen"] = asli
    k2, _, _ = m.terapkan_suntingan(tabel(k, v), s2, k, v)
    assert "sentimen" not in k2[link] and k[link]["sentimen"] == baru    # masukan tidak dimutasi


def test_filter_gabungan():
    df = tabel()
    h = m.saring(df, {"sentimen": ["Positif"], "topik": ["Kurs"], "query": '"bank indonesia" NOT nikel', "tier": [1]})
    assert 0 < len(h) < len(df)
    assert set(h["sentimen"]) == {"Positif"} and set(h["tier"]) == {1}
    assert len(m.saring(df, {})) == len(df)
    assert m.saring(df, {"penulis": ["Citra"]})["penulis"].eq("Budi, Citra").all()
    assert m.urutkan(df, "Relevansi (tertinggi dulu)")["relevansi"].iloc[0] == "Tinggi"
    assert len(tabel(query="beras")) < len(df)


def test_agregasi():
    df = tabel()
    assert m.per_sentimen(df, "media").values.sum() == len(df) == m.per_hari(df).values.sum()
    assert m.net_sentimen(df.iloc[:0]) is None and len(m.per_kategori(df.iloc[:0], "topik")) == 0


def test_proyek_bolak_balik():
    a, l = buat_artikel(5)
    a[0]["tanggal"] = None
    p = {"artikel": a, "laporan": l, "istilah": ["rupiah"], "info": {"mulai": "2026-12-20"}, "koreksi": {a[1]["link"]: {"tier": 5}},
         "terverifikasi": {a[2]["link"]}, "query": "", "kamus": KAMUS, "tier": m.tier_bawaan()}
    q = m.buka_proyek(m.simpan_proyek(p))
    assert q["artikel"] == a and q["koreksi"] == p["koreksi"] and q["terverifikasi"] == p["terverifikasi"]
    assert q["kamus"].equals(KAMUS) and q["laporan"] == l


@pytest.mark.parametrize("teks", ["", "[]", "{}", "bukan json", '{"versi": 99}', '{"versi": 1, "artikel": [{"tanggal": null, "link": "javascript:x"}]}'])
def test_proyek_rusak_ditolak(teks):
    with pytest.raises(ValueError):
        m.buka_proyek(teks)


def test_excel():
    a, _ = buat_artikel()
    a[0]["judul"], a[1]["tanggal"], a[2]["konten"] = '=HYPERLINK("http://jahat","x")', None, "x" * 40000
    df = tabel({a[3]["link"]: {"tier": 5}}, artikel=a)
    data = buat_excel(df, [("Periode", "Desember")])
    wb, nilai = load_workbook(io.BytesIO(data)), load_workbook(io.BytesIO(data), data_only=True)
    assert wb.sheetnames == ["Data", "Ringkasan", "Log Koreksi", "Metadata"]
    ws = wb["Data"]
    kepala = [c.value for c in ws[1]]
    assert ws.max_row == 61 and {"Topik", "Aktor", "Institusi", "Tier (asli)", "Penulis"} <= set(kepala)
    assert ws.cell(2, kepala.index("Judul") + 1).data_type == "s"           # tidak menjadi rumus
    assert nilai["Ringkasan"]["B1"].value == 60 and wb["Ringkasan"]["B1"].value.startswith("=COUNTA")
    assert wb["Log Koreksi"].max_row == 2


@pytest.mark.parametrize("n", [1, 2, 60])
def test_pptx(n):
    df = tabel(artikel=buat_artikel(n)[0])
    prs = Presentation(io.BytesIO(buat_pptx(df, "Rupiah", "20 Des 2026", "tidak ada", "Kompas", ["Catatan"])))
    grafik = [s.chart for sl in prs.slides for s in sl.shapes if s.has_chart]
    assert grafik and all(sl.shapes.title.text for sl in prs.slides)
    assert sum(grafik[0].plots[0].series[0].values) == df["media"].value_counts().head(12).sum()      # slide memuat 12 media teratas


def test_pptx_kosong_ditolak():
    with pytest.raises(ValueError):
        buat_pptx(tabel().iloc[:0], "x", "x", "x", "x", [])


def test_cari_banyak_menggabung(monkeypatch):
    from scraper_engine import HasilPencarian, LaporanSumber
    a, _ = buat_artikel(4)
    urut = iter([HasilPencarian(a[:3], [LaporanSumber("Detik", "ok", 3)]), HasilPencarian(a[1:], [LaporanSumber("Detik", "jaringan", 0, pesan="putus")])])
    monkeypatch.setattr(m, "cari", lambda *x, **k: next(urut))
    artikel, (l,) = m.cari_banyak(["a", "b"], ["Detik"], None, None, 1, False)
    assert len(artikel) == 4 and l.status == "jaringan" and l.ditemukan == 3
