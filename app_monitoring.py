"""
Media Monitoring: cari, kategorikan, koreksi, saring, dan ekspor berita.
Aplikasi terpisah dari app.py, memakai mesin yang sama (scraper_engine/).
Jalankan: streamlit run app_monitoring.py
"""
import hashlib
from datetime import timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from monitoring import model as m
from monitoring.ekspor import BIRU, WARNA_SENTIMEN, buat_excel, buat_pptx, nama_berkas, tgl
from scraper_engine import LABEL_STATUS, SUMBER, QueryBooleanError, hari_ini_wib, sekarang_wib, susun_query

st.set_page_config(page_title="Media Monitoring", page_icon="🗞️", layout="wide")
S = st.session_state
METODE = [
    "Sentimen dihitung dari kamus kata positif/negatif, bukan AI. Pakai sebagai gambaran awal dan koreksi bila perlu.",
    "Sentimen bersih = (positif - negatif) / total × 100.",
    "Relevansi tinggi: kata kunci ada di judul. Sedang: di ringkasan atau awal isi. Rendah: lainnya.",
    "Tier media ditentukan pengguna di aplikasi, bukan standar industri.",
    "Topik, aktor, dan institusi dicocokkan dari kamus kata kunci pengguna.",
]
for kunci, nilai in {
    "artikel": [], "laporan": [], "istilah": [], "info": {}, "koreksi": {}, "terverifikasi": set(), "query": "",
    "kamus": m.kamus_kosong(), "tier": m.tier_bawaan(), "v_filter": 0, "v_editor": 0, "v_atur": 0, "ekspor": {},
}.items():
    S.setdefault(kunci, nilai)


@st.cache_data(ttl=900, show_spinner=False, max_entries=20)
def cari_tersimpan(istilah, sumber, mulai, akhir, halaman, ambil_isi, _progress=None):
    return m.cari_banyak(istilah, sumber, mulai, akhir, halaman, ambil_isi, _progress)


def cari(*arg, progress):
    hasil = cari_tersimpan(*arg, _progress=progress)
    if any(l.status in ("jaringan", "http_error", "error") for l in hasil[1]):
        cari_tersimpan.clear(*arg)          # gangguan sementara jangan disimpan
    return hasil


# ------------------------------------------------------------------- Sidebar
with st.sidebar:
    st.header("Pencarian")
    with st.form("cari"):
        teks_istilah = st.text_input("Kata kunci", placeholder="rupiah, bank indonesia",
                                     help="Pisahkan dengan koma untuk mencari beberapa kata kunci sekaligus.")
        rentang = st.date_input("Rentang tanggal (WIB)", (hari_ini_wib() - timedelta(days=1), hari_ini_wib()),
                                max_value=hari_ini_wib(), format="DD/MM/YYYY")
        query = st.text_input("Saring dengan Boolean (opsional)", placeholder='(rupiah OR kurs) NOT saham',
                              help='AND, OR, NOT ditulis huruf besar. Frasa pakai tanda kutip: "suku bunga". '
                                   "Diterapkan ke judul, ringkasan, dan isi artikel yang ditemukan.")
        sumber = st.multiselect("Media", list(SUMBER), default=list(SUMBER))
        kamus_dicari = st.toggle("Kamus aktif ikut dicari", value=False,
                                 help="Mati: kamus hanya mengelompokkan artikel yang sudah ditemukan. "
                                      "Hidup: kata kunci pertama setiap entri aktif juga dicari di semua media (lebih lama).")
        halaman = st.slider("Halaman per media", 1, 10, 3)
        ambil_isi = st.toggle("Ambil isi artikel", value=True,
                              help="Lebih lambat, tapi sentimen, kategori, dan nama penulis jauh lebih lengkap.")
        mulai_cari = st.form_submit_button("Cari berita", type="primary", use_container_width=True)

    if mulai_cari:
        istilah = [t.strip() for t in teks_istilah.split(",") if t.strip()]
        if kamus_dicari:
            istilah += m.istilah_dari_kamus(S.kamus)
        istilah = list(dict.fromkeys(istilah))
        salah = None
        try:
            susun_query(query)
        except QueryBooleanError as e:
            salah = f"Query Boolean belum benar: {e}"
        if not istilah:
            salah = "Isi minimal satu kata kunci."
        elif len(istilah) > m.MAKS_ISTILAH:
            salah = f"Ada {len(istilah)} kata kunci, maksimal {m.MAKS_ISTILAH}. Nonaktifkan sebagian entri kamus."
        elif len(rentang) != 2:
            salah = "Pilih tanggal awal dan akhir."
        elif not sumber:
            salah = "Pilih minimal satu media."
        if salah:
            st.error(salah)
        else:
            with st.status("Mencari berita…") as kotak:
                S.artikel, S.laporan = cari(istilah, sumber, *rentang, halaman, ambil_isi,
                                            progress=lambda p: kotak.update(label=p))
                kotak.update(label=f"{len(S.artikel)} artikel ditemukan", state="complete")
            S.istilah, S.query = istilah, query
            S.info = {"mulai": rentang[0].isoformat(), "akhir": rentang[1].isoformat(), "sumber": sumber,
                      "waktu": sekarang_wib().isoformat(timespec="minutes")}
            S.v_filter += 1
            S.ekspor = {}

    st.divider()
    st.subheader("Proyek")
    st.caption("Koreksi, kamus, dan tier hanya tersimpan selama sesi ini. Unduh proyek supaya bisa dilanjutkan kapan saja.")
    st.download_button("Simpan proyek", use_container_width=True, mime="application/json",
                       file_name=f"proyek_{sekarang_wib():%Y%m%d_%H%M}.json",
                       data=m.simpan_proyek({k: S[k] for k in ("artikel", "laporan", "istilah", "info", "koreksi",
                                                              "terverifikasi", "query", "kamus", "tier")}))
    berkas = st.file_uploader("Buka proyek", type="json", key=f"proyek_{S.v_atur}")
    if berkas and st.button("Buka dan ganti data sekarang", use_container_width=True):
        try:
            isi = m.buka_proyek(berkas.getvalue().decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as e:
            st.error(str(e) if not isinstance(e, UnicodeDecodeError) else "File ini bukan proyek yang valid.")
        else:
            for k in ("artikel", "laporan", "istilah", "info", "koreksi", "terverifikasi", "query", "kamus", "tier"):
                S[k] = isi[k]
            S.v_filter += 1
            S.v_editor += 1
            S.v_atur += 1
            S.ekspor = {}
            st.rerun()

st.title("Media Monitoring")


# ---------------------------------------------------------------- Pengaturan
def tampilkan_pengaturan():
    kiri, kanan = st.columns([3, 2], gap="large")
    with kiri:
        st.subheader("Kamus topik, aktor, dan institusi")
        st.caption("Entri aktif otomatis menandai artikel yang menyebut salah satu kata kuncinya. "
                   "Matikan entri untuk berhenti menandai tanpa menghapusnya.")
        kamus = st.data_editor(
            S.kamus, key=f"kamus_{S.v_atur}", num_rows="dynamic", hide_index=True, use_container_width=True,
            column_config={
                "aktif": st.column_config.CheckboxColumn("Aktif", default=True, width="small"),
                "kategori": st.column_config.SelectboxColumn("Kategori", options=m.KATEGORI, required=True, default="Topik"),
                "nama": st.column_config.TextColumn("Nama", required=True),
                "kata_kunci": st.column_config.TextColumn("Kata kunci / alias (pisahkan koma)", width="large"),
            })
        if S.kamus.empty:
            st.caption("Contoh: Aktor · Sri Mulyani · Sri Mulyani Indrawati, Sri Mulyani")
    with kanan:
        st.subheader("Tier media")
        st.caption(f"Tier 1 paling berpengaruh, bisa sampai Tier {m.MAKS_TIER}. Nilai awal hanya usulan, sesuaikan dengan standar Anda.")
        tier = st.data_editor(
            pd.DataFrame({"media": list(S.tier), "tier": list(S.tier.values())}), key=f"tier_{S.v_atur}",
            hide_index=True, use_container_width=True, disabled=["media"], height=460,
            column_config={"media": "Media", "tier": st.column_config.NumberColumn(
                "Tier", min_value=1, max_value=m.MAKS_TIER, step=1, required=True)})
    if st.button("Simpan pengaturan", type="primary"):
        S.kamus = m.rapikan_kamus(kamus)
        S.tier = {b.media: int(b.tier) for b in tier.itertuples()}
        S.v_atur += 1
        S.v_editor += 1
        S.ekspor = {}
        S.pesan = "Pengaturan disimpan dan diterapkan ke semua artikel."
        st.rerun()


if "pesan" in S:
    st.toast(S.pop("pesan"))
if not S.artikel:
    if S.laporan:
        st.info("Tidak ada artikel yang cocok. Coba perlebar rentang tanggal atau ganti kata kunci.")
    else:
        st.write("Isi kata kunci di panel kiri lalu klik **Cari berita**. "
                 "Kamus kategori dan tier media di bawah bisa disiapkan lebih dulu.")

if S.laporan:
    rusak = [l for l in S.laporan if l.bermasalah]
    with st.expander(f"⚠️ {len(rusak)} dari {len(S.laporan)} media bermasalah: {', '.join(l.nama for l in rusak)}"
                     if rusak else f"✅ Semua {len(S.laporan)} media merespons"):
        st.dataframe(pd.DataFrame([{
            "Media": l.nama, "Status": LABEL_STATUS[l.status], "Ditemukan": l.ditemukan, "Dipakai": l.dipakai,
            "Isi gagal": l.isi_gagal, "Keterangan": l.pesan or SUMBER[l.nama].catatan} for l in S.laporan]),
            hide_index=True, use_container_width=True)

if not S.artikel:
    tampilkan_pengaturan()
    st.stop()

# -------------------------------------------------------------------- Filter
semua = m.bangun_tabel(S.artikel, S.istilah, S.kamus, S.tier, S.koreksi, S.terverifikasi, S.query)
if S.query:
    st.caption(f"{len(semua)} dari {len(S.artikel)} artikel lolos query Boolean `{S.query}`")
f, v = {}, S.v_filter
with st.container(border=True):
    k1, k2, k3, k4 = st.columns([2, 1.4, 1.6, 1])
    f["query"] = k1.text_input("Cari di hasil", key=f"f_q{v}", placeholder='kata, "frasa", AND / OR / NOT')
    hari = semua["tanggal"].dropna().dt.date
    if len(hari):
        r = k2.date_input("Tanggal", (hari.min(), hari.max()), min_value=hari.min(), max_value=hari.max(),
                          key=f"f_t{v}", format="DD/MM/YYYY")
        if len(r) == 2:
            f["mulai"], f["akhir"] = r
    urut = k3.selectbox("Urutkan", list(m.URUTAN), key=f"f_u{v}")
    k4.write("")
    if k4.button("Reset filter", use_container_width=True):
        S.v_filter += 1
        st.rerun()
    baris1 = st.columns(4)
    f["media"] = baris1[0].multiselect("Media", sorted(semua["media"].unique()), key=f"f_m{v}", placeholder="Semua")
    f["tier"] = baris1[1].multiselect("Tier", sorted(semua["tier"].unique()), key=f"f_r{v}", placeholder="Semua",
                                      format_func=lambda x: f"Tier {x}")
    f["sentimen"] = baris1[2].multiselect("Sentimen", m.SENTIMEN, key=f"f_s{v}", placeholder="Semua")
    f["relevansi"] = baris1[3].multiselect("Relevansi", m.RELEVANSI, key=f"f_l{v}", placeholder="Semua")
    baris2 = st.columns(5)
    for kol, k in zip(baris2, ("topik", "aktor", "institusi", "penulis")):
        pilihan = m.daftar_nilai(semua[k])
        f[k] = kol.multiselect(m.NAMA_KOLOM[k], pilihan, key=f"f_{k}{v}", disabled=not pilihan,
                               placeholder="Semua" if pilihan else "Belum ada")
    f["status"] = baris2[4].multiselect("Status data", m.STATUS, key=f"f_d{v}", placeholder="Semua")
try:
    df = m.urutkan(m.saring(semua, f), urut)
except QueryBooleanError as e:
    st.error(f"Pencarian belum benar: {e}")
    st.stop()
st.markdown(f"**{len(df)}** dari {len(semua)} artikel ditampilkan")

# ------------------------------------------------------------------ Tab utama
tab_data, tab_grafik, tab_unduh, tab_atur = st.tabs(["Data", "Grafik", "Unduh", "Kamus & tier"])

with tab_data:
    if df.empty:
        st.info("Tidak ada artikel yang cocok dengan filter ini.")
    else:
        st.caption("Klik dua kali pada sel untuk mengubahnya, lalu simpan. Judul, media, tanggal, dan URL dikunci "
                   "karena menjadi identitas artikel. Nilai asli selalu disimpan.")
        kol_edit = ["terverifikasi", "tanggal", "media", "judul", "tier", "sentimen", "relevansi", "topik", "aktor",
                    "institusi", "catatan", "penulis", "status", "link"]
        sidik = hashlib.md5("|".join(df["link"]).encode()).hexdigest()[:10]
        kunci = f"editor_{S.v_editor}_{sidik}"
        sunting = st.data_editor(
            df[kol_edit], key=kunci, hide_index=True, use_container_width=True, height=520,
            disabled=["tanggal", "media", "judul", "penulis", "status", "link"],
            column_config={
                "terverifikasi": st.column_config.CheckboxColumn("Dicek", help="Tandai bila data artikel ini sudah diperiksa", width="small"),
                "tanggal": st.column_config.DatetimeColumn("Terbit (WIB)", format="DD/MM/YY HH:mm", width=125),
                "media": st.column_config.TextColumn("Media", width=130),
                "judul": st.column_config.TextColumn("Judul", width=420),
                "tier": st.column_config.NumberColumn("Tier", min_value=1, max_value=m.MAKS_TIER, step=1, required=True, width="small"),
                "sentimen": st.column_config.SelectboxColumn("Sentimen", options=m.SENTIMEN, required=True, width=110),
                "relevansi": st.column_config.SelectboxColumn("Relevansi", options=m.RELEVANSI, required=True, width=110),
                "topik": "Topik", "aktor": "Aktor", "institusi": "Institusi", "catatan": "Catatan", "penulis": "Penulis",
                "status": "Status data", "link": st.column_config.LinkColumn("URL", display_text="Buka", width="small"),
            })
        ada_draf = bool(S.get(kunci, {}).get("edited_rows"))
        a, b, c = st.columns([1, 1, 4])
        if a.button("Simpan perubahan", type="primary", disabled=not ada_draf, use_container_width=True):
            S.koreksi, S.terverifikasi, n = m.terapkan_suntingan(df, sunting, S.koreksi, S.terverifikasi)
            S.v_editor += 1
            S.ekspor = {}
            S.pesan = f"{n} artikel diperbarui. Grafik dan ekspor ikut berubah."
            st.rerun()
        if b.button("Batalkan", disabled=not ada_draf, use_container_width=True):
            S.v_editor += 1
            st.rerun()
        if ada_draf:
            c.warning("Ada perubahan yang belum disimpan. Mengganti filter akan membuangnya.")

        diedit = df[df["diedit"].map(bool)]
        if len(diedit):
            with st.expander(f"Riwayat koreksi ({len(diedit)} artikel)"):
                st.dataframe(pd.DataFrame([{"Judul": r["judul"], "Kolom": m.NAMA_KOLOM[k], "Nilai asli": str(r[f"{k}_asli"]),
                                            "Koreksi": str(r[k])} for r in diedit.to_dict("records") for k in r["diedit"]]),
                             hide_index=True, use_container_width=True)
                if st.button("Kembalikan artikel ini ke nilai asli"):
                    S.koreksi = {k: x for k, x in S.koreksi.items() if k not in set(diedit["link"])}
                    S.v_editor += 1
                    S.ekspor = {}
                    st.rerun()
        with st.expander("Baca artikel"):
            pilih = st.selectbox("Artikel", df["link"], format_func=dict(zip(df["link"], df["judul"])).get, label_visibility="collapsed")
            r = df[df["link"] == pilih].iloc[0]
            waktu = tgl(r["tanggal"]) if pd.notna(r["tanggal"]) else "tanggal tidak diketahui"
            if pd.notna(r["tanggal"]) and "Jam terbit tidak tersedia" not in r["catatan"]:
                waktu += f" {r['tanggal']:%H:%M} WIB"
            st.caption(" · ".join(filter(None, [r["media"], r["penulis"], waktu])))
            st.text(r["konten"] or r["ringkasan"] or "Isi artikel tidak tersedia.")
            st.link_button("Buka di situs aslinya", pilih)


# -------------------------------------------------------------------- Grafik
def batang(t, tinggi=None, tumpuk=True, tegak=False):
    fig = go.Figure()
    label = [str(i) for i in t.index]
    for s in (m.SENTIMEN if tumpuk else ["Artikel"]):
        nilai = t[s] if tumpuk else t.sum(axis=1)
        fig.add_bar(name=s, x=t.index if tegak else nilai, y=nilai if tegak else label, orientation="v" if tegak else "h",
                    marker=dict(color='#' + WARNA_SENTIMEN.get(s, BIRU), line=dict(width=1, color="rgba(255,255,255,0.9)")),
                    text=None if tumpuk else nilai, textposition="outside", cliponaxis=False,
                    hovertemplate=("%{x|%d/%m/%Y}: %{y}" if tegak else "%{y}: %{x}") + f" {s.lower() if tumpuk else 'artikel'}<extra></extra>")
    fig.update_layout(barmode="stack", height=tinggi or max(180, 34 * len(t) + 90), margin=dict(l=0, r=30, t=10, b=0), bargap=0.35,
                      showlegend=tumpuk, legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, traceorder="normal"))
    fig.update_xaxes(showgrid=tegak is False and tumpuk, title=None, rangemode="tozero" if not tegak else "normal")
    if tegak:
        fig.update_xaxes(tickformat="%d/%m", nticks=min(len(t), 15))
    else:
        fig.update_yaxes(autorange="reversed", title=None)
    return fig


with tab_grafik:
    if df.empty:
        st.info("Tidak ada artikel yang cocok dengan filter ini.")
    else:
        a, b, c, d = st.columns(4)
        a.metric("Artikel", len(df))
        b.metric("Media", df["media"].nunique())
        c.metric("Sentimen bersih", f"{m.net_sentimen(df):+.0f}", help=METODE[1])
        d.metric("Dari media Tier 1", f"{100 * (df['tier'] == 1).mean():.0f}%")
        media, harian = m.per_sentimen(df, "media"), m.per_hari(df)
        st.subheader("Artikel per hari")
        st.plotly_chart(batang(harian, 300, tegak=True), use_container_width=True, key="g_hari")
        a, b = st.columns(2, gap="large")
        with a:
            st.subheader("Artikel per media")
            st.plotly_chart(batang(media, tumpuk=False), use_container_width=True, key="g_media")
        with b:
            st.subheader("Sentimen per media")
            st.plotly_chart(batang(media), use_container_width=True, key="g_sent")
        t = m.per_sentimen(df, "tier").sort_index()
        t.index = [f"Tier {i}" for i in t.index]
        st.subheader("Sentimen per tier")
        st.plotly_chart(batang(t), use_container_width=True, key="g_tier")
        for kol, k in zip(st.columns(3, gap="large"), ("topik", "aktor", "institusi")):
            with kol:
                st.subheader(m.NAMA_KOLOM[k])
                t = m.per_kategori(df, k)
                if len(t):
                    st.plotly_chart(batang(t), use_container_width=True, key=f"g_{k}")
                else:
                    st.caption("Belum ada. Tambahkan entri di tab Kamus & tier.")

# --------------------------------------------------------------------- Unduh
with tab_unduh:
    cakupan = st.radio("Data yang diunduh", ["Sesuai filter", "Semua"], horizontal=True,
                       format_func=lambda x: f"{x} ({len(df) if x == 'Sesuai filter' else len(semua)} artikel)")
    data = df if cakupan == "Sesuai filter" else m.urutkan(semua, "Terbaru")
    nama_filter = {"query": "teks", "mulai": None, "akhir": None}
    aktif = [f"{nama_filter.get(k, m.NAMA_KOLOM.get(k, k))}: {', '.join(map(str, x)) if isinstance(x, list) else x}"
             for k, x in f.items() if x and k not in ("mulai", "akhir")]
    if len(hari) and "mulai" in f and (f["mulai"], f["akhir"]) != (hari.min(), hari.max()):
        aktif.append(f"tanggal: {tgl(f['mulai'])} - {tgl(f['akhir'])}")
    if S.query:
        aktif.append(f"Boolean: {S.query}")
        if cakupan == "Semua":
            aktif = aktif[-1:]
    elif cakupan == "Semua":
        aktif = []
    filter_teks = "; ".join(aktif) or "tidak ada (semua artikel)"
    dari, sampai = (pd.Timestamp(S.info[k]) for k in ("mulai", "akhir"))
    if cakupan == "Sesuai filter" and "mulai" in f:
        dari, sampai = max(dari, pd.Timestamp(f["mulai"])), min(sampai, pd.Timestamp(f["akhir"]))
    periode = tgl(dari) if dari == sampai else f"{tgl(dari)} - {tgl(sampai)}"
    judul = st.text_input("Judul laporan", ", ".join(S.istilah), key=f"judul_{v}")

    if data.empty:
        st.info("Tidak ada artikel untuk diunduh.")
    else:
        sidik = hashlib.md5(f"{judul}|{periode}|{filter_teks}|{S.v_editor}|{S.v_atur}|{'|'.join(data['link'])}".encode()).hexdigest()
        if st.button("Siapkan file", type="primary"):
            gagal = [f"{l.nama} ({LABEL_STATUS[l.status].split(' ', 1)[1].lower()})" for l in S.laporan if l.bermasalah]
            info = [("Kata kunci", ", ".join(S.istilah)), ("Periode", periode), ("Filter aktif", filter_teks),
                    ("Artikel diekspor", len(data)), ("Artikel sebelum filter", len(semua)),
                    ("Waktu pencarian", S.info["waktu"].replace("T", " ") + " WIB"),
                    ("Media yang dicari", ", ".join(S.info["sumber"])), ("Media bermasalah", ", ".join(gagal) or "tidak ada"),
                    *[("Metodologi", x) for x in METODE]]
            with st.spinner("Menyusun file…"):
                S.ekspor = {"sidik": sidik, "xlsx": buat_excel(data, info), "pptx": buat_pptx(
                    data, judul or "Media monitoring", periode, filter_teks, ", ".join(S.info["sumber"]),
                    METODE + ([f"Tidak terjangkau saat pencarian: {', '.join(gagal)}."] if gagal else []))}
        if S.ekspor.get("sidik") == sidik:
            dasar = f"{nama_berkas(judul)}_{sekarang_wib():%Y%m%d}"
            a, b = st.columns(2)
            a.download_button("Unduh Excel (.xlsx)", S.ekspor["xlsx"], f"{dasar}.xlsx", use_container_width=True,
                              mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            b.download_button("Unduh PowerPoint (.pptx)", S.ekspor["pptx"], f"{dasar}.pptx", use_container_width=True,
                              mime="application/vnd.openxmlformats-officedocument.presentationml.presentation")
            st.caption("Grafik di PowerPoint bisa diedit langsung. Excel memuat nilai asli dan nilai koreksi berdampingan.")

with tab_atur:
    tampilkan_pengaturan()
