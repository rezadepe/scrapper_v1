import json
import os
import time

import pytest
import requests

from scraper_engine import jaringan, pencarian, sumber


class Internet:
    """Internet palsu: potongan URL -> (status, isi) atau exception. Semua request dicatat."""
    def __init__(self):
        self.rute, self.request = [], []

    def pasang(self, potongan, isi="", status=200, url_akhir=None):
        self.rute.insert(0, (potongan, isi, status, url_akhir))

    def __call__(self, sesi, metode, url, **kw):
        penuh = requests.Request(metode, url, params=kw.get("params")).prepare().url
        self.request.append((metode, penuh, kw.get("json")))
        for potongan, isi, status, url_akhir in self.rute:
            if potongan in penuh:
                isi = isi(penuh) if callable(isi) else isi
                if isinstance(isi, Exception):
                    raise isi
                r = requests.Response()
                r.status_code, r.url = status, url_akhir or penuh
                r._content = (json.dumps(isi) if isinstance(isi, dict) else isi).encode()
                r.headers["Content-Type"] = "text/html"
                return r
        raise AssertionError(f"Request tak terduga: {penuh}")

    @property
    def urls(self):
        return [u for _, u, _ in self.request]


@pytest.fixture(autouse=True)
def net(monkeypatch):
    internet = Internet()
    monkeypatch.setattr(requests.Session, "request", lambda s, m, u, **k: internet(s, m, u, **k))
    monkeypatch.setattr(jaringan, "_tidur", lambda *_: None)
    jaringan._giliran.clear()
    sumber._CACHE_SITEMAP.clear()
    pencarian._cache_konten.clear()
    return internet


@pytest.fixture(autouse=True)
def server_utc():
    lama = os.environ.get("TZ")
    os.environ["TZ"] = "UTC"
    time.tzset()
    yield
    os.environ.pop("TZ") if lama is None else os.environ.update(TZ=lama)
    time.tzset()
