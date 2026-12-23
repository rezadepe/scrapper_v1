"""Menjalankan kedua aplikasi Streamlit sungguhan (tanpa browser, tanpa internet)."""
import pytest
from data_uji import buat_artikel
from streamlit.testing.v1 import AppTest

from scraper_engine import HasilPencarian, SUMBER
import scraper_engine


@pytest.fixture
def hasil(monkeypatch):
    a, l = buat_artikel()
    monkeypatch.setattr(scraper_engine, "cari", lambda *x, **k: HasilPencarian([dict(i) for i in a], l, 3.0))
    from monitoring import model
    monkeypatch.setattr(model, "cari", scraper_engine.cari)
    return a


def klik(at, label):
    next(b for b in at.button if b.label == label).click()
    return at.run()


def test_app_lama(hasil):
    at = AppTest.from_file("../app.py", default_timeout=60).run()
    assert not at.exception
    at.text_input[0].set_value("rupiah")
    klik(at, "🔍 Cari Berita")
    assert not at.exception
    assert "Ditemukan 60 artikel" in at.success[0].value
    assert any(f"1 dari {len(SUMBER)} sumber bermasalah: Tempo.co" in e.label for e in at.expander)


def test_monitoring_alur_lengkap(hasil):
    at = AppTest.from_file("../app_monitoring.py", default_timeout=60).run()
    assert not at.exception
    klik(at, "Cari berita")
    assert "minimal satu kata kunci" in at.error[0].value
    at.text_input[0].set_value("rupiah")
    klik(at, "Cari berita")
    assert not at.exception
    assert any(x.value == "**60** dari 60 artikel ditampilkan" for x in at.markdown)

    next(x for x in at.multiselect if x.label == "Sentimen").set_value(["Positif"]).run()
    n = sum(a["sentimen"] == "Positif" for a in hasil)
    assert any(x.value == f"**{n}** dari 60 artikel ditampilkan" for x in at.markdown)
    klik(at, "Siapkan file")
    assert not at.exception and at.session_state["ekspor"]["pptx"] and at.session_state["ekspor"]["xlsx"]
    klik(at, "Reset filter")
    assert any(x.value == "**60** dari 60 artikel ditampilkan" for x in at.markdown)

    next(x for x in at.text_input if x.label == "Cari di hasil").set_value("(rupiah").run()
    assert not at.exception and "belum benar" in at.error[0].value


def test_monitoring_query_salah_ditolak(hasil):
    at = AppTest.from_file("../app_monitoring.py", default_timeout=60).run()
    at.text_input[0].set_value("rupiah")
    at.text_input[1].set_value("rupiah AND")
    klik(at, "Cari berita")
    assert "Query Boolean" in at.error[0].value


def test_semua_sumber_punya_tier_usulan():
    from monitoring.model import TIER_USULAN
    assert set(TIER_USULAN) == set(SUMBER)
