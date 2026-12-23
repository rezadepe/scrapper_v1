"""
Lapisan HTTP: satu-satunya tempat engine menyentuh internet.

- Setiap sumber memakai Klien sendiri, jadi cookie & koneksi tidak tercampur antar situs.
- Jeda antar-request diatur PER DOMAIN dan berlaku untuk seluruh proses. Situs yang
  berbeda bisa diambil bersamaan, tapi satu situs tidak pernah dibombardir.
- Setiap request dicatat, jadi "0 artikel" bisa dibedakan dari "diblokir" atau "putus".
- Situs yang gagal berturut-turut dilewati (sekering), supaya satu situs mati
  tidak menahan pencarian sampai semenit.
"""
import random
import re
import threading
import time
from urllib.parse import urlsplit

import requests

JEDA_DOMAIN = 0.8          # detik minimum antar-request ke domain yang sama
JEDA_ACAK = 0.4
TIMEOUT = (6, 15)          # (menyambung, membaca)
COBA_ULANG = 2
BATAS_SEKERING = 3         # kegagalan jaringan/blokir berturut-turut sebelum domain dilewati

HEADER = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7",
    # Tanpa "br": requests tidak bisa membuka Brotli kalau paket brotli tidak terpasang.
    "Accept-Encoding": "gzip, deflate",
}
_AKHIRAN_GANDA = {"co.id", "or.id", "go.id", "ac.id", "web.id", "co.uk", "com.au"}
_tidur = time.sleep
_kunci_global = threading.Lock()
_giliran = {}              # domain -> waktu (monotonic) request berikutnya boleh jalan


def domain_utama(url):
    host = (urlsplit(url).hostname or "").lower()
    bagian = host.split(".")
    n = 3 if ".".join(bagian[-2:]) in _AKHIRAN_GANDA else 2
    return ".".join(bagian[-n:])


def _tunggu_giliran(domain, jeda):
    with _kunci_global:
        sekarang = time.monotonic()
        mulai = max(sekarang, _giliran.get(domain, 0.0))
        _giliran[domain] = mulai + jeda + random.uniform(0, JEDA_ACAK)
    if mulai > sekarang:
        _tidur(mulai - sekarang)


def halaman_tantangan(status, teks):
    """True kalau respons adalah tantangan bot / penolakan, bukan halaman berita."""
    if status in (401, 403, 429):
        return True
    awal = (teks or "")[:6000].lower()
    if status == 202 and len(teks or "") < 20000:   # AWS WAF: 202 + halaman kecil (Kompas)
        return True
    return len(teks or "") < 60000 and any(p in awal for p in (
        "<title>just a moment", "cf-browser-verification", "attention required! | cloudflare",
        "awswafintegration", "<title>access denied"))


class Respons:
    """Hasil request. `status`: ok | diblokir | http_error | jaringan | dilewati."""

    def __init__(self, status, teks="", kode=None, url="", pesan=""):
        self.status, self.teks, self.kode, self.url, self.pesan = status, teks, kode, url, pesan

    @property
    def ok(self):
        return self.status == "ok"


class Klien:
    def __init__(self, log=None, jeda=JEDA_DOMAIN):
        self.sesi = requests.Session()
        self.sesi.headers.update(HEADER)
        self.jeda = jeda
        self.log = log or (lambda pesan: None)
        self.catatan = []
        self.keterangan = ""       # penjelasan dari sumber untuk laporan, mis. "hasil dari sitemap"
        self._gagal = {}
        self._kunci = threading.Lock()

    def ambil(self, url, **kw):
        return self.minta("GET", url, **kw)

    def minta(self, metode, url, jeda=None, **kw):
        domain = domain_utama(url)
        if self._gagal.get(domain, 0) >= BATAS_SEKERING:
            return self._selesai(Respons("dilewati", url=url, pesan=f"{domain} gagal terus, dilewati"), domain, 0, False)
        kw.setdefault("timeout", TIMEOUT)
        hasil = None
        t0 = time.monotonic()
        for percobaan in range(COBA_ULANG + 1):
            if percobaan:
                _tidur(1.5 * percobaan)
            _tunggu_giliran(domain, self.jeda if jeda is None else jeda)
            try:
                r = self.sesi.request(metode, url, **kw)
            except requests.RequestException as e:
                hasil = Respons("jaringan", url=url, pesan=type(e).__name__)
                self.sesi.close()      # koneksi yang diputus server jangan dipakai lagi
                continue
            if "charset" not in r.headers.get("Content-Type", "").lower():
                r.encoding = "utf-8"
            teks = r.text
            if halaman_tantangan(r.status_code, teks):
                hasil = Respons("diblokir", kode=r.status_code, url=r.url, pesan=f"HTTP {r.status_code} (ditolak situs)")
                break                  # mengulang tidak membantu, dan tidak sopan
            if r.status_code == 200:
                hasil = Respons("ok", teks, 200, r.url)
                break
            hasil = Respons("http_error", teks, r.status_code, r.url, f"HTTP {r.status_code}")
            if r.status_code < 500:
                break
        return self._selesai(hasil, domain, time.monotonic() - t0, True)

    def _selesai(self, hasil, domain, durasi, dihitung):
        with self._kunci:
            if dihitung:
                rusak = hasil.status in ("jaringan", "diblokir")
                self._gagal[domain] = self._gagal.get(domain, 0) + 1 if rusak else 0
            self.catatan.append({"url": hasil.url, "status": hasil.status, "kode": hasil.kode,
                                 "durasi_s": round(durasi, 2), "pesan": hasil.pesan})
        if not hasil.ok and hasil.status != "dilewati":
            self.log(f"⚠️ {hasil.pesan}: {re.sub(r'^https?://', '', hasil.url)[:90]}")
        return hasil
