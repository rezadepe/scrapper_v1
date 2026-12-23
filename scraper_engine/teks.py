"""Pencocokan & pembersihan teks."""
import re

from bs4 import BeautifulSoup


def rapikan(teks):
    return re.sub(r"\s+", " ", (teks or "").replace("\xa0", " ")).strip()


def bersihkan_isi_html(isi_html):
    """HTML isi artikel -> teks polos (tanpa tabel 'baca juga', iframe, dan script)."""
    if not isi_html:
        return ""
    soup = BeautifulSoup(isi_html, "html.parser")
    for buang in soup.find_all(["script", "style", "table", "iframe"]):
        buang.decompose()
    paragraf = soup.find_all("p") or [soup]
    return rapikan(" ".join(p.get_text(" ", strip=True) for p in paragraf))


def _pola(frasa):
    # (?<!\w) dan bukan \b, supaya frasa yang diawali/diakhiri simbol (mis. "5%") tetap cocok
    return r"(?<!\w)" + r"\s+".join(re.escape(k) for k in frasa.split()) + r"(?!\w)"


def cocok_frasa_persis(teks, frasa):
    """Frasa muncul utuh sebagai kata ('PSI' tidak cocok dengan 'psikologi')."""
    if not teks or not (frasa or "").strip():
        return False
    return re.search(_pola(frasa.strip()), teks, re.I) is not None


def cocok_semua_kata(teks, frasa):
    """Semua kata muncul di teks, tidak harus berurutan."""
    kata = (frasa or "").split()
    return bool(teks and kata) and all(cocok_frasa_persis(teks, k) for k in kata)


def slug(teks):
    return re.sub(r"[^a-z0-9]+", "-", (teks or "").lower()).strip("-")


# ---------------------------------------------------------------- Boolean query
class QueryBooleanError(ValueError):
    pass


def _token(ekspresi):
    hasil = []
    for m in re.finditer(r'"([^"]*)"|(\()|(\))|([^\s()"]+)|(")', ekspresi):
        frasa, buka, tutup, kata, kutip = m.groups()
        if kutip:
            raise QueryBooleanError("Tanda kutip belum ditutup.")
        if buka or tutup:
            hasil.append(("(" if buka else ")", None))
        elif frasa is not None:
            if frasa.strip():
                hasil.append(("istilah", frasa.strip()))
        elif kata in ("AND", "OR", "NOT"):
            hasil.append((kata, None))
        else:
            hasil.append(("istilah", kata))
    return hasil


def susun_query(ekspresi):
    """
    Ubah query Boolean menjadi fungsi teks -> bool.
    Operator AND, OR, NOT ditulis huruf besar; frasa memakai tanda kutip; dua istilah
    berdampingan berarti AND. Contoh: (rupiah OR kurs) AND "bank indonesia" NOT saham
    """
    token = _token(ekspresi or "")
    pos = 0

    def lihat():
        return token[pos][0] if pos < len(token) else None

    def ambil():
        nonlocal pos
        pos += 1
        return token[pos - 1]

    def atau():
        kiri = dan()
        while lihat() == "OR":
            ambil()
            a, b = kiri, dan()
            kiri = lambda t, a=a, b=b: a(t) or b(t)
        return kiri

    def dan():
        kiri = bukan()
        while lihat() in ("AND", "NOT", "(", "istilah"):
            if lihat() == "AND":
                ambil()
            a, b = kiri, bukan()
            kiri = lambda t, a=a, b=b: a(t) and b(t)
        return kiri

    def bukan():
        if lihat() == "NOT":
            ambil()
            a = bukan()
            return lambda t: not a(t)
        jenis = lihat()
        if jenis == "(":
            ambil()
            isi = atau()
            if lihat() != ")":
                raise QueryBooleanError("Tanda kurung belum ditutup.")
            ambil()
            return isi
        if jenis == "istilah":
            istilah = ambil()[1]
            return lambda t: cocok_frasa_persis(t, istilah)
        raise QueryBooleanError("Ada operator tanpa kata kunci." if jenis else "Query belum lengkap.")

    if not token:
        return lambda t: True
    hasil = atau()
    if pos != len(token):
        raise QueryBooleanError("Tanda kurung tutup berlebih.")
    return hasil
