"""
Logika aplikasi media monitoring, tanpa Streamlit: kamus kategori, tier media,
koreksi manual, filter, agregasi, dan simpan/buka proyek.

Prinsip koreksi: nilai asli scraper tidak pernah ditimpa. Koreksi disimpan terpisah
sebagai {link: {kolom: nilai}} lalu digabungkan setiap kali tabel dibangun, jadi aman
terhadap pencarian ulang dan selalu bisa dibatalkan.
"""
import json
from datetime import datetime

import pandas as pd

from scraper_engine import (SUMBER, LaporanSumber, cari, cocok_frasa_persis, rapikan,
                            sekarang_wib, susun_query)

SENTIMEN = ["Positif", "Netral", "Negatif"]
RELEVANSI = ["Tinggi", "Sedang", "Rendah"]
KATEGORI = ["Topik", "Aktor", "Institusi"]
STATUS = ["Belum dicek", "Terverifikasi", "Diedit manual"]
KOLOM_EDIT = ["tier", "sentimen", "relevansi", "topik", "aktor", "institusi", "catatan"]
NAMA_KOLOM = {
    "tanggal": "Tanggal terbit (WIB)", "media": "Media", "tier": "Tier", "judul": "Judul", "link": "URL",
    "penulis": "Penulis", "sentimen": "Sentimen", "relevansi": "Relevansi", "topik": "Topik", "aktor": "Aktor",
    "institusi": "Institusi", "status": "Status data", "catatan": "Catatan",
}
MAKS_TIER = 5
MAKS_ISTILAH = 10
TIER_USULAN = {        # titik awal saja; pengguna mengubahnya di aplikasi
    "Kompas": 1, "Tempo.co": 1, "Detik": 1, "CNN Indonesia": 1, "CNBC Indonesia": 1, "Antara": 1,
    "Bisnis.com": 1, "Liputan6": 2, "Republika": 2, "Kumparan": 2, "Tribunnews": 2, "Jawa Pos": 2,
    "Media Indonesia": 2, "Metro TV": 2, "TVOne": 2, "Katadata": 2, "Tirto": 2, "Suara.com": 3, "The Conversation": 3,
}
KOLOM_KAMUS = ["aktif", "kategori", "nama", "kata_kunci"]


# ------------------------------------------------------------------ Pengaturan
def kamus_kosong():
    return pd.DataFrame({"aktif": pd.Series(dtype=bool), **{k: pd.Series(dtype=str) for k in KOLOM_KAMUS[1:]}})


def rapikan_kamus(df):
    """Buang baris tidak lengkap; nama otomatis ikut menjadi kata kunci bila kolomnya kosong."""
    hasil = []
    for b in df.to_dict("records"):
        nama = rapikan(b.get("nama") if isinstance(b.get("nama"), str) else "")
        if not nama or b.get("kategori") not in KATEGORI:
            continue
        teks = b.get("kata_kunci") if isinstance(b.get("kata_kunci"), str) else ""
        kunci = [rapikan(k) for k in teks.split(",") if rapikan(k)] or [nama]
        aktif = b.get("aktif")
        hasil.append({"aktif": True if aktif is None or pd.isna(aktif) else bool(aktif),
                      "kategori": b["kategori"], "nama": nama, "kata_kunci": ", ".join(dict.fromkeys(kunci))})
    return pd.DataFrame(hasil, columns=KOLOM_KAMUS) if hasil else kamus_kosong()


def tier_bawaan():
    return {n: TIER_USULAN.get(n, 3) for n in SUMBER}


def istilah_dari_kamus(kamus):
    """Kata kunci pertama dari setiap entri aktif, untuk mode 'kamus ikut dicari'."""
    return [k.split(",")[0].strip() for k in kamus.loc[kamus["aktif"].astype(bool), "kata_kunci"]]


# ------------------------------------------------------------------- Pencarian
_URUT_STATUS = ["ok", "kosong", "struktur_berubah", "http_error", "jaringan", "diblokir", "error"]


def cari_banyak(istilah, sumber, mulai, akhir, halaman, ambil_konten, progress=None):
    """Jalankan pencarian untuk tiap istilah, gabungkan tanpa duplikat. Return (artikel, laporan)."""
    kabari = progress or (lambda p: None)
    gabung, laporan = {}, {}
    for i, t in enumerate(istilah, 1):
        awalan = f"[{i}/{len(istilah)}] {t}: " if len(istilah) > 1 else ""
        h = cari(t, sumber, mulai, akhir, halaman, ambil_konten, progress_callback=lambda p: kabari(awalan + p))
        for a in h.artikel:
            gabung.setdefault(a["link"], a)
        for l in h.laporan:
            t_ = laporan.setdefault(l.nama, LaporanSumber(l.nama, status="kosong"))
            for k in ("ditemukan", "isi_ok", "isi_gagal", "durasi_s", "request", "request_gagal"):
                setattr(t_, k, round(getattr(t_, k) + getattr(l, k), 1))
            if l.bermasalah and _URUT_STATUS.index(l.status) >= _URUT_STATUS.index(t_.status):
                t_.status, t_.pesan = l.status, l.pesan
            elif l.status == "ok" and t_.status == "kosong":
                t_.status, t_.pesan = "ok", l.pesan
    for a in gabung.values():
        if a["sumber_grup"] in laporan:
            laporan[a["sumber_grup"]].dipakai += 1
    return list(gabung.values()), list(laporan.values())


# ----------------------------------------------------------------------- Tabel
def nilai_relevansi(a, istilah):
    """Tinggi: istilah ada di judul. Sedang: di ringkasan / awal isi. Rendah: lainnya."""
    if any(cocok_frasa_persis(a["judul"], t) for t in istilah):
        return "Tinggi"
    awal = f"{a.get('ringkasan_redaksi') or ''} {(a.get('konten') or '')[:600]}"
    return "Sedang" if any(cocok_frasa_persis(awal, t) for t in istilah) else "Rendah"


def _kategorikan(teks, kamus):
    hasil = {k: [] for k in KATEGORI}
    for b in kamus.itertuples():
        if b.aktif and any(cocok_frasa_persis(teks, k.strip()) for k in b.kata_kunci.split(",")):
            hasil[b.kategori].append(b.nama)
    return {k.lower(): ", ".join(v) for k, v in hasil.items()}


def bangun_tabel(artikel, istilah, kamus, tier, koreksi=None, terverifikasi=(), query=""):
    """Artikel mentah -> tabel kerja. Kolom `<nama>_asli` menyimpan nilai sebelum dikoreksi."""
    lolos, koreksi = susun_query(query), koreksi or {}
    baris = []
    for a in artikel:
        teks = " . ".join(filter(None, [a["judul"], a.get("ringkasan_redaksi"), a.get("konten")]))
        if not lolos(teks):
            continue
        asli = {"tier": tier.get(a["sumber_grup"], MAKS_TIER), "sentimen": a.get("sentimen", "Netral"),
                "relevansi": nilai_relevansi(a, istilah), "catatan": a.get("catatan") or "",
                **_kategorikan(teks, kamus)}
        ubah = {k: v for k, v in koreksi.get(a["link"], {}).items() if k in KOLOM_EDIT and v != asli[k]}
        status = STATUS[2] if ubah else STATUS[1] if a["link"] in terverifikasi else STATUS[0]
        baris.append({
            "tanggal": a["tanggal"], "media": a["sumber_grup"], "judul": a["judul"], "link": a["link"],
            "penulis": a.get("penulis") or "", "ringkasan": a.get("ringkasan") or a.get("ringkasan_redaksi") or "",
            "konten": a.get("konten") or "", "status": status, "terverifikasi": a["link"] in terverifikasi,
            "diedit": [k for k in KOLOM_EDIT if k in ubah], **asli, **ubah, **{f"{k}_asli": v for k, v in asli.items()},
        })
    kolom = ["tanggal", "media", "tier", "judul", "link", "penulis", "sentimen", "relevansi", "topik", "aktor",
             "institusi", "status", "catatan", "ringkasan", "konten", "terverifikasi", "diedit",
             *[f"{k}_asli" for k in KOLOM_EDIT]]
    df = pd.DataFrame(baris, columns=kolom)
    df["tanggal"] = pd.to_datetime(df["tanggal"])
    return df


def terapkan_suntingan(df, sunting, koreksi, terverifikasi):
    """
    Bandingkan hasil editor dengan tabel, perbarui koreksi & tanda verifikasi.
    Nilai yang dikembalikan ke aslinya otomatis berhenti dianggap koreksi.
    Return (koreksi baru, terverifikasi baru, jumlah artikel yang berubah).
    """
    koreksi = {k: dict(v) for k, v in koreksi.items()}
    terverifikasi, berubah = set(terverifikasi), 0
    lama = df.set_index("link")
    for link, b in sunting.set_index("link").iterrows():
        ada = False
        for k in KOLOM_EDIT:
            v = b[k]
            v = int(v) if k == "tier" and not pd.isna(v) else v
            if k != "tier":
                v = rapikan(v) if isinstance(v, str) else ""
            if pd.isna(v) or (k in ("sentimen", "relevansi") and not v) or v == lama.at[link, k]:
                continue
            ada = True
            if v == lama.at[link, f"{k}_asli"]:
                koreksi.get(link, {}).pop(k, None)
            else:
                koreksi.setdefault(link, {})[k] = v
        if bool(b["terverifikasi"]) != bool(lama.at[link, "terverifikasi"]):
            ada = True
            (terverifikasi.add if b["terverifikasi"] else terverifikasi.discard)(link)
        berubah += ada
    return {k: v for k, v in koreksi.items() if v}, terverifikasi, berubah


def _berisi(seri, pilihan):
    return seri.map(lambda s: bool({x.strip() for x in s.split(",")} & set(pilihan)))


def daftar_nilai(seri):
    return sorted({x.strip() for s in seri for x in s.split(",") if x.strip()})


def saring(df, f):
    """f: dict filter; kunci yang kosong/tidak ada berarti tidak menyaring."""
    m = pd.Series(True, index=df.index)
    if f.get("mulai") and f.get("akhir"):
        hari = df["tanggal"].dt.date
        m &= df["tanggal"].isna() | ((hari >= f["mulai"]) & (hari <= f["akhir"]))
    for kunci in ("media", "tier", "sentimen", "relevansi", "status"):
        if f.get(kunci):
            m &= df[kunci].isin(f[kunci])
    for kunci in ("topik", "aktor", "institusi", "penulis"):
        if f.get(kunci):
            m &= _berisi(df[kunci], f[kunci])
    if (f.get("query") or "").strip():
        cocok = susun_query(f["query"])
        m &= (df["judul"] + " . " + df["ringkasan"] + " . " + df["konten"]).map(cocok).astype(bool)
    return df[m]


URUTAN = {
    "Terbaru": ("tanggal", False), "Terlama": ("tanggal", True), "Tier (tertinggi dulu)": ("tier", True),
    "Relevansi (tertinggi dulu)": ("relevansi", True), "Media (A-Z)": ("media", True),
}


def urutkan(df, cara):
    kolom, naik = URUTAN[cara]
    kunci = (lambda s: s.map(RELEVANSI.index)) if kolom == "relevansi" else None
    return df.sort_values("tanggal", ascending=False, kind="stable").sort_values(
        kolom, ascending=naik, kind="stable", key=kunci)


# -------------------------------------------------------------------- Agregasi
def net_sentimen(df):
    if df.empty:
        return None
    n = df["sentimen"].value_counts()
    return round(100 * (n.get("Positif", 0) - n.get("Negatif", 0)) / len(df), 1)


def per_sentimen(df, kolom):
    """Tabel silang kolom × sentimen, terbanyak dulu."""
    t = pd.crosstab(df[kolom], df["sentimen"]).reindex(columns=SENTIMEN, fill_value=0)
    return t.loc[t.sum(axis=1).sort_values(ascending=False, kind="stable").index]


def per_hari(df):
    """Artikel per hari × sentimen, hari tanpa berita diisi nol."""
    d = df.dropna(subset=["tanggal"])
    if d.empty:
        return pd.DataFrame(columns=SENTIMEN)
    t = pd.crosstab(d["tanggal"].dt.normalize(), d["sentimen"]).reindex(columns=SENTIMEN, fill_value=0)
    return t.reindex(pd.date_range(t.index.min(), t.index.max()), fill_value=0)


def per_kategori(df, kolom, n=10):
    """Jumlah artikel per topik/aktor/institusi (satu artikel bisa masuk beberapa)."""
    d = df.assign(**{kolom: df[kolom].str.split(",")}).explode(kolom)
    d[kolom] = d[kolom].fillna("").str.strip()
    d = d[d[kolom] != ""]
    return per_sentimen(d, kolom).head(n) if len(d) else pd.DataFrame(columns=SENTIMEN)


# ---------------------------------------------------------------------- Proyek
VERSI_PROYEK = 1


def simpan_proyek(p):
    """Seluruh keadaan kerja -> JSON, supaya koreksi tidak hilang ketika sesi berakhir."""
    data = {**p, "versi": VERSI_PROYEK, "disimpan": sekarang_wib().isoformat(timespec="seconds"),
            "kamus": p["kamus"].to_dict("records"), "terverifikasi": sorted(p["terverifikasi"]),
            "laporan": [vars(l) for l in p["laporan"]]}
    return json.dumps(data, ensure_ascii=False, default=lambda o: o.isoformat())


def buka_proyek(teks):
    try:
        d = json.loads(teks)
        if d["versi"] != VERSI_PROYEK:
            raise ValueError
        for a in d["artikel"]:
            a["tanggal"] = datetime.fromisoformat(a["tanggal"]) if a["tanggal"] else None
            if not str(a["link"]).startswith(("http://", "https://")):
                raise ValueError
        d["kamus"] = rapikan_kamus(pd.DataFrame(d["kamus"], columns=KOLOM_KAMUS))
        d["tier"] = {**tier_bawaan(), **{k: int(v) for k, v in d["tier"].items()}}
        d["terverifikasi"] = set(d["terverifikasi"])
        d["laporan"] = [LaporanSumber(**l) for l in d["laporan"]]
        bangun_tabel(d["artikel"], d["istilah"], d["kamus"], d["tier"], d["koreksi"], d["terverifikasi"], d["query"])
        return d
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        raise ValueError("File ini bukan proyek yang valid dari aplikasi ini.") from e
