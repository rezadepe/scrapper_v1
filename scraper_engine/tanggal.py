"""
Tanggal. Aturan seluruh engine: semua `datetime` adalah WIB tanpa tzinfo (naive),
apa pun jam servernya (Streamlit Cloud & GitHub Actions memakai UTC).

parse_tanggal() TIDAK PERNAH menebak: kalau formatnya tidak dikenali, hasilnya None.
Lebih baik "tanggal tidak terbaca" daripada diam-diam masuk ke tanggal yang salah.
"""
import re
from datetime import datetime, time, timedelta, timezone

WIB = timezone(timedelta(hours=7), "WIB")

_BULAN = {}
for _no, _nama in enumerate([
    "januari january jan", "februari february feb pebruari", "maret march mar", "april apr",
    "mei may", "juni june jun", "juli july jul", "agustus august agu aug agt ags",
    "september sep sept", "oktober october okt oct", "november nov nopember nop",
    "desember december des dec"], start=1):
    for _n in _nama.split():
        _BULAN[_n] = _no
_POLA_BULAN = "|".join(sorted(_BULAN, key=len, reverse=True))

_JAM = r"(?:\D{1,6}?(?P<jam>[01]?\d|2[0-3])[:.](?P<menit>[0-5]\d)(?:[:.](?P<detik>[0-5]\d))?)?"
_RE_HBT = re.compile(rf"\b(?P<h>\d{{1,2}})[\s\-/]+(?P<b>{_POLA_BULAN})\b\.?[\s\-/,]+(?P<t>\d{{4}})\b{_JAM}", re.I)
_RE_BHT = re.compile(rf"\b(?P<b>{_POLA_BULAN})\.?\s+(?P<h>\d{{1,2}}),?\s+(?P<t>\d{{4}})\b{_JAM}", re.I)
_RE_ANGKA = re.compile(rf"\b(?P<h>\d{{1,2}})[/\-](?P<b>\d{{1,2}})[/\-](?P<t>\d{{4}})\b{_JAM}")
_RE_TBH = re.compile(rf"\b(?P<t>\d{{4}})[/\-](?P<b>\d{{1,2}})[/\-](?P<h>\d{{1,2}})\b{_JAM}")
_RE_ISO = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2})?(?:\.\d+)?\s*(?:Z|[+\-]\d{2}:?\d{2})?")
_RE_LALU = re.compile(r"\b(?P<n>\d+|se)\s*(?P<s>detik|menit|jam|hari|minggu|pekan|bulan|tahun)\s+(?:yang\s+)?(?:lalu|silam)", re.I)
_DETIK_PER = {"detik": 1, "menit": 60, "jam": 3600, "hari": 86400, "minggu": 604800,
              "pekan": 604800, "bulan": 2592000, "tahun": 31536000}


def sekarang_wib():
    return datetime.now(WIB).replace(tzinfo=None)


def hari_ini_wib():
    return sekarang_wib().date()


def ke_wib(dt):
    """datetime apa pun -> WIB naive. Yang tanpa zona dianggap sudah WIB."""
    if dt is None or dt.tzinfo is None:
        return dt
    return dt.astimezone(WIB).replace(tzinfo=None)


def dari_unix(detik):
    try:
        return ke_wib(datetime.fromtimestamp(int(detik), timezone.utc))
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def dari_iso(teks):
    """'2026-12-21T06:07:14Z', '...+07:00', atau tanpa zona (dianggap WIB)."""
    cocok = _RE_ISO.search(teks or "")
    if not cocok:
        return None
    t = cocok.group(0).strip().replace(" ", "T", 1).replace(" ", "")
    t = re.sub(r"\.\d+", "", t)
    t = re.sub(r"Z$", "+00:00", t)
    t = re.sub(r"([+\-]\d{2})(\d{2})$", r"\1:\2", t)
    try:
        return _masuk_akal(ke_wib(datetime.fromisoformat(t)))
    except ValueError:
        return None


def batas_hari_unix(mulai, akhir):
    """Rentang tanggal WIB -> (unix awal hari, unix akhir hari)."""
    return (int(datetime.combine(mulai, time.min, WIB).timestamp()),
            int(datetime.combine(akhir, time.max, WIB).timestamp()))


def _masuk_akal(dt):
    """Tolak tanggal mustahil (mis. '01 January 1970' dari template kosong)."""
    if dt is None or dt.year < 1995 or dt > sekarang_wib() + timedelta(days=2):
        return None
    return dt


def parse_tanggal_toleransi(teks, sekarang=None):
    """
    Return (datetime | None, toleransi). Toleransi = seberapa jauh waktu aslinya bisa
    meleset: "9 jam yang lalu" bisa meleset sampai 1 jam, "3 hari lalu" sampai 1 hari.
    """
    nol = timedelta(0)
    if not teks or not isinstance(teks, str):
        return None, nol
    teks = re.sub(r"\s+", " ", teks).strip()
    sekarang = sekarang or sekarang_wib()

    m = _RE_LALU.search(teks)
    if m:
        n = 1 if m["n"].lower() == "se" else int(m["n"])
        satuan = _DETIK_PER[m["s"].lower()]
        try:
            hasil = sekarang - timedelta(seconds=n * satuan)
        except OverflowError:
            return None, nol
        return (hasil, timedelta(seconds=satuan)) if hasil.year >= 1995 else (None, nol)
    if re.search(r"\bbaru saja\b", teks, re.I):
        return sekarang, timedelta(minutes=5)

    iso = dari_iso(teks)
    if iso:
        return iso, nol

    for pola in (_RE_HBT, _RE_BHT, _RE_TBH, _RE_ANGKA):
        m = pola.search(teks)
        if not m:
            continue
        bulan = _BULAN.get(m["b"].lower()) or (int(m["b"]) if m["b"].isdigit() else None)
        try:
            dt = datetime(int(m["t"]), bulan, int(m["h"]),
                          int(m["jam"] or 0), int(m["menit"] or 0), int(m["detik"] or 0))
        except (TypeError, ValueError):
            return None, nol
        if m["jam"]:
            if re.search(r"\bWITA\b", teks):
                dt -= timedelta(hours=1)
            elif re.search(r"\bWIT\b", teks):
                dt -= timedelta(hours=2)
        return _masuk_akal(dt), nol
    return None, nol


def parse_tanggal(teks, sekarang=None):
    return parse_tanggal_toleransi(teks, sekarang)[0]


def daftar_hari(mulai, akhir):
    """Tanggal dari yang terbaru ke terlama (inklusif)."""
    return [akhir - timedelta(days=i) for i in range((akhir - mulai).days + 1)]
