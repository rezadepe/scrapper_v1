from datetime import datetime, timedelta

import pytest

from scraper_engine import QueryBooleanError, cocok_frasa_persis, parse_tanggal, susun_query
from scraper_engine.tanggal import batas_hari_unix, dari_iso, dari_unix, parse_tanggal_toleransi

KINI = datetime(2026, 11, 25, 14, 45)


@pytest.mark.parametrize("teks, harapan", [
    ("Senin, 12 Oktober 2026 14:30 WIB", datetime(2026, 10, 12, 14, 30)),
    ("Kompas.com - 07/11/2026, 10:15 WIB", datetime(2026, 11, 7, 10, 15)),
    ("12 Okt 2026", datetime(2026, 10, 12)),
    ("3 Des 2026, 08:00", datetime(2026, 12, 3, 8)),
    ("17 Agu 2026", datetime(2026, 8, 17)),
    ("5 Mei 2026 19.00 WIB", datetime(2026, 5, 5, 19)),
    ("21 December 2026, 19:37", datetime(2026, 12, 21, 19, 37)),
    ("Diterbitkan: Desember 21, 2026", datetime(2026, 12, 21)),
    ("2026/11/23 08:47:25", datetime(2026, 11, 23, 8, 47, 25)),
    ("5 Mei 2026 19:00 WITA", datetime(2026, 5, 5, 18)),
    ("2026-11-21T20:07:14Z", datetime(2026, 11, 22, 3, 7, 14)),
    ("2026-11-24T07:30:04.706591+07:00", datetime(2026, 11, 24, 7, 30, 4)),
])
def test_format_dikenal(teks, harapan):
    assert parse_tanggal(teks) == harapan


@pytest.mark.parametrize("teks, mundur, toleransi", [
    ("46 menit yang lalu", timedelta(minutes=46), timedelta(minutes=1)),
    ("8 jam yang lalu", timedelta(hours=8), timedelta(hours=1)),
    ("3 hari lalu", timedelta(days=3), timedelta(days=1)),
])
def test_waktu_relatif(teks, mundur, toleransi):
    assert parse_tanggal_toleransi(teks, KINI) == (KINI - mundur, toleransi)


@pytest.mark.parametrize("teks", ["", None, "No date", "01 January 1970, 07:00", "31 Februari 2026", "Tahun 2026", "2 hari",
                                  "25 Des 2099"])
def test_tidak_pernah_menebak(teks):
    assert parse_tanggal(teks) is None


def test_unix_dan_iso_selalu_wib():
    assert dari_unix(1795541400) == datetime(2026, 11, 25, 0, 30)
    assert dari_iso("2026-11-25T00:30:00") == datetime(2026, 11, 25, 0, 30)
    a, b = batas_hari_unix(KINI.date(), KINI.date())
    assert dari_unix(a) == datetime(2026, 11, 25) and b - a == 86399


def test_frasa_bukan_potongan_kata():
    assert not cocok_frasa_persis("Pakar psikologi menilai", "PSI")
    assert cocok_frasa_persis("Ketua PSI, kemarin", "psi")
    assert cocok_frasa_persis("inflasi 5% tahun ini", "5%")


@pytest.mark.parametrize("q, teks, harapan", [
    ("rupiah", "Rupiah menguat", True),
    ("rupiah saham", "Rupiah menguat", False),
    ('(rupiah OR kurs) AND "bank indonesia"', "Kurs dijaga Bank Indonesia", True),
    ('(rupiah OR kurs) AND "bank indonesia"', "Kurs dijaga bank sentral Indonesia", False),
    ("rupiah NOT saham", "Rupiah dan saham", False),
    ("NOT (saham OR obligasi)", "Rupiah", True),
    ("a OR b AND c", "a", True),
    ("", "apa saja", True),
])
def test_boolean(q, teks, harapan):
    assert susun_query(q)(teks) is harapan


@pytest.mark.parametrize("q", ["(rupiah", "rupiah)", '"rupiah', "rupiah AND", "OR kurs", "NOT", "()"])
def test_boolean_salah_ditolak(q):
    with pytest.raises(QueryBooleanError):
        susun_query(q)
