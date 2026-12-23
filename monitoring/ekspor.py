"""Ekspor Excel dan PowerPoint. Chart PowerPoint dibuat native, jadi bisa diedit di PowerPoint."""
import io
import re

import xlsxwriter
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from scraper_engine import sekarang_wib

from .model import KOLOM_EDIT, NAMA_KOLOM, SENTIMEN, net_sentimen, per_hari, per_kategori, per_sentimen

BIRU, MERAH, ABU = "257DE0", "EC4647", "B9BEC6"
WARNA_SENTIMEN = {"Positif": BIRU, "Netral": ABU, "Negatif": MERAH}
TINTA, REDUP, LATAR = "16243A", "5B6675", "F2F5F9"
_BULAN = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()


def tgl(d):
    return f"{d.day} {_BULAN[d.month - 1]} {d.year}"


def nama_berkas(teks):
    return re.sub(r"[^\w-]+", "_", teks).strip("_")[:60] or "berita"


# ----------------------------------------------------------------------- Excel
def buat_excel(df, info):
    """info: daftar (label, nilai) untuk sheet Metadata."""
    keluaran = io.BytesIO()
    # strings_to_formulas=False: judul berita yang diawali '=' tetap teks, bukan rumus
    wb = xlsxwriter.Workbook(keluaran, {"in_memory": True, "strings_to_formulas": False, "strings_to_urls": False})
    dasar = {"font_name": "Arial", "font_size": 10, "valign": "top"}
    f = lambda **k: wb.add_format({**dasar, **k})
    kepala = f(bold=True, bg_color="#" + TINTA, font_color="#FFFFFF", text_wrap=True, valign="vcenter")
    biasa, lipat, waktu, tebal = f(), f(text_wrap=True), f(num_format="dd mmm yyyy hh:mm"), f(bold=True)
    ubahan, tautan, persen = f(bg_color="#FFF3C4"), f(font_color="#1F5FB0", underline=1), f(num_format="0.0%")

    ws = wb.add_worksheet("Data")
    utama = ["tanggal", "media", "tier", "judul", "link", "penulis", "sentimen", "relevansi", "topik", "aktor",
             "institusi", "status", "catatan"]
    kolom = ([(k, NAMA_KOLOM[k]) for k in utama] + [("diedit", "Kolom yang diedit")] +
             [(f"{k}_asli", f"{NAMA_KOLOM[k]} (asli)") for k in KOLOM_EDIT] +
             [("ringkasan", "Ringkasan"), ("konten", "Isi artikel")])
    lebar = {"tanggal": 18, "tier": 6, "judul": 60, "link": 40, "penulis": 22, "ringkasan": 60, "konten": 60}
    for j, (k, nama) in enumerate(kolom):
        ws.write_string(0, j, nama, kepala)
        ws.set_column(j, j, lebar.get(k, 16))
    for i, b in enumerate(df.to_dict("records"), start=1):
        for j, (k, _) in enumerate(kolom):
            v, gaya = b[k], ubahan if k in b["diedit"] else biasa
            if k == "tanggal":
                if v is not None and v == v:
                    ws.write_datetime(i, j, v.to_pydatetime().replace(microsecond=0), waktu)
            elif k == "link" and len(v) < 2000:
                ws.write_url(i, j, v, tautan, v[:255])
            elif k in ("tier", "tier_asli"):
                ws.write_number(i, j, v, gaya)
            else:
                v = ", ".join(NAMA_KOLOM[x] for x in v) if k == "diedit" else v
                ws.write_string(i, j, v[:32000], gaya)
    ws.freeze_panes(1, 0)
    ws.autofilter(0, 0, max(len(df), 1), len(kolom) - 1)

    # Ringkasan memakai rumus (ikut berubah bila sheet Data disunting), nilainya sudah terisi
    rs = wb.add_worksheet("Ringkasan")
    rs.set_column(0, 0, 26)
    rs.set_column(1, 6, 12)
    n = max(len(df), 1) + 1
    huruf = {k: xlsxwriter.utility.xl_col_to_name(j) for j, (k, _) in enumerate(kolom)}
    acu = lambda k: f"Data!${huruf[k]}$2:${huruf[k]}${n}"
    rs.write_string(0, 0, "Total artikel", tebal)
    rs.write_formula(0, 1, f"=COUNTA({acu('link')})", biasa, len(df))
    r = 2
    for kunci in ("media", "tier"):
        t = per_sentimen(df, kunci)
        if kunci == "tier":
            t = t.sort_index()
        for j, h in enumerate([NAMA_KOLOM[kunci], "Artikel", *SENTIMEN, "Porsi"]):
            rs.write_string(r, j, h, kepala)
        for nilai, b in t.iterrows():
            r += 1
            jumlah = int(b.sum())
            (rs.write_number if kunci == "tier" else rs.write_string)(r, 0, nilai, biasa)
            rs.write_formula(r, 1, f"=COUNTIF({acu(kunci)},A{r + 1})", biasa, jumlah)
            for j, s in enumerate(SENTIMEN, start=2):
                rs.write_formula(r, j, f'=COUNTIFS({acu(kunci)},$A{r + 1},{acu("sentimen")},"{s}")', biasa, int(b[s]))
            rs.write_formula(r, 5, f"=IF($B$1=0,0,B{r + 1}/$B$1)", persen, jumlah / max(len(df), 1))
        r += 3

    lk = wb.add_worksheet("Log Koreksi")
    for j, (h, w) in enumerate([("Judul", 60), ("URL", 40), ("Kolom", 14), ("Nilai asli", 24), ("Nilai koreksi", 24)]):
        lk.write_string(0, j, h, kepala)
        lk.set_column(j, j, w)
    i = 0
    for b in df.to_dict("records"):
        for k in b["diedit"]:
            i += 1
            for j, v in enumerate([b["judul"], b["link"], NAMA_KOLOM[k], str(b[f"{k}_asli"]), str(b[k])]):
                lk.write_string(i, j, v, biasa)

    md = wb.add_worksheet("Metadata")
    md.set_column(0, 0, 26)
    md.set_column(1, 1, 100)
    for i, (a, b) in enumerate(info):
        md.write_string(i, 0, a, tebal)
        md.write_string(i, 1, str(b), lipat)
    wb.close()
    return keluaran.getvalue()


# ------------------------------------------------------------------ PowerPoint
def _rgb(h):
    return RGBColor.from_string(h)


def _tulis(slide, teks, x, y, w, h, ukuran=14, warna=TINTA, tebal=False, jangkar=MSO_ANCHOR.TOP):
    kotak = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = kotak.text_frame
    tf.word_wrap, tf.vertical_anchor = True, jangkar
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, baris in enumerate(teks if isinstance(teks, list) else [teks]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(6)
        r = p.add_run()
        r.text = baris
        r.font.size, r.font.bold, r.font.color.rgb = Pt(ukuran), tebal, _rgb(warna)
    return kotak


def _siapkan():
    """Template bawaan python-pptx berukuran 4:3; ubah ke 16:9 dan tata ulang placeholder di layout."""
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    tema = next(r.target_part for r in prs.slide_master.part.rels.values() if r.reltype.endswith("/theme"))
    tema._blob = re.sub(rb'<a:latin typeface="[^"]*"', b'<a:latin typeface="Arial"', tema.blob)
    for i in (0, 5):
        for ph in list(prs.slide_layouts[i].placeholders):
            if ph.placeholder_format.type in (13, 15, 16):      # nomor slide, footer, tanggal
                ph._element.getparent().remove(ph._element)
    judul = prs.slide_layouts[5].placeholders[0]
    judul.left, judul.top, judul.width, judul.height = Inches(0.6), Inches(0.35), Inches(12.1), Inches(0.95)
    return prs


def _slide(prs, judul, sub=""):
    s = prs.slides.add_slide(prs.slide_layouts[5])
    t = s.shapes.title.text_frame
    t.text, t.word_wrap, t.vertical_anchor = judul, True, MSO_ANCHOR.BOTTOM
    t.margin_left = t.margin_top = t.margin_bottom = 0
    p = t.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    p.runs[0].font.size, p.runs[0].font.bold, p.runs[0].font.color.rgb = Pt(28), True, _rgb(TINTA)
    if sub:
        _tulis(s, sub, 0.6, 1.4, 12.1, 0.35, 14, REDUP)
    return s


def _grafik(slide, jenis, kategori, seri, x, y, w, h, warna, label=True, legenda=None):
    data = CategoryChartData()
    data.categories = kategori
    for nama, nilai in seri:
        data.add_series(nama, nilai)
    c = slide.shapes.add_chart(jenis, Inches(x), Inches(y), Inches(w), Inches(h), data).chart
    c.font.size, c.font.color.rgb = Pt(12), _rgb(REDUP)
    c.has_title = False
    c.has_legend = len(seri) > 1 if legenda is None else legenda
    if c.has_legend:
        c.legend.position, c.legend.include_in_layout = XL_LEGEND_POSITION.TOP, False
    tumpuk = "STACKED" in jenis.name
    plot = c.plots[0]
    plot.gap_width = 55
    if tumpuk:
        plot.overlap = 100
    for s, wr in zip(plot.series, warna):
        s.format.fill.solid()
        s.format.fill.fore_color.rgb = _rgb(wr)
        s.format.line.color.rgb = _rgb("FFFFFF")
        s.invert_if_negative = False
    if label:
        plot.has_data_labels = True
        d = plot.data_labels
        d.number_format, d.number_format_is_linked = "#,##0;-#,##0;;", False      # nol tidak ditulis
        d.font.size = Pt(12)
        d.font.color.rgb = _rgb(TINTA)
        d.position = XL_LABEL_POSITION.CENTER if tumpuk else XL_LABEL_POSITION.OUTSIDE_END
    c.value_axis.visible = False
    c.value_axis.has_major_gridlines = False
    c.value_axis.minimum_scale = 0
    c.category_axis.format.line.color.rgb = _rgb("D5DAE1")
    c.category_axis.has_major_gridlines = False
    if jenis.name.startswith("BAR"):
        c.category_axis.reverse_order = True
    return c


def _tumpuk_sentimen(slide, t, x, y, w, h, batang=True):
    jenis = XL_CHART_TYPE.BAR_STACKED if batang else XL_CHART_TYPE.COLUMN_STACKED
    if batang:                  # sedikit kategori: grafik lebih pendek, bukan batang raksasa
        h = min(h, 1.0 + 0.75 * len(t))
    kategori = [str(i) if batang else f"{i.day} {_BULAN[i.month - 1]}" for i in t.index]
    return _grafik(slide, jenis, kategori, [(s, [int(v) for v in t[s]]) for s in SENTIMEN], x, y, w, h,
                   [WARNA_SENTIMEN[s] for s in SENTIMEN], label=len(t) <= 14)


def buat_pptx(df, judul, periode, filter_aktif, sumber_dicari, info_metode):
    if df.empty:
        raise ValueError("Tidak ada artikel untuk diekspor.")
    prs, n = _siapkan(), len(df)
    media, net = per_sentimen(df, "media"), net_sentimen(df)
    total = media.sum(axis=1)
    pct = lambda a: f"{100 * a / n:.0f}%"

    # 1. Sampul
    s = prs.slides.add_slide(prs.slide_layouts[5])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = _rgb(TINTA)
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(0.9), Inches(2.2), Inches(11.5), Inches(1.7)
    t.text_frame.text, t.text_frame.word_wrap, t.text_frame.vertical_anchor = judul, True, MSO_ANCHOR.BOTTOM
    p = t.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    p.runs[0].font.size, p.runs[0].font.bold, p.runs[0].font.color.rgb = Pt(40), True, _rgb("FFFFFF")
    _tulis(s, ["Laporan media monitoring", periode, f"Filter: {filter_aktif}"], 1.0, 4.15, 11.3, 1.8, 18, "C9D6E8")

    # 2. Angka utama
    s = _slide(prs, f"{n} artikel dari {len(media)} media, sentimen bersih {net:+.0f}", periode)
    t1 = int((df["tier"] == 1).sum())
    kartu = [(f"{n:,}".replace(",", "."), "artikel"), (pct(t1), "dari media Tier 1"), (f"{net:+.0f}", "sentimen bersih (-100 s/d +100)"),
             (pct(int((df["relevansi"] == "Tinggi").sum())), "relevansi tinggi")]
    for i, (angka, ket) in enumerate(kartu):
        x = 0.6 + i * 3.08
        k = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(2.2), Inches(2.86), Inches(2.3))
        k.adjustments[0] = 0.05
        k.fill.solid()
        k.fill.fore_color.rgb = _rgb(LATAR)
        k.line.fill.background()
        k.shadow.inherit = False
        _tulis(s, angka, x + 0.25, 2.5, 2.4, 0.95, 48, TINTA, True)
        _tulis(s, ket, x + 0.25, 3.6, 2.4, 0.7, 14, REDUP)
    h = df["sentimen"].value_counts()
    _tulis(s, [f"Sentimen: {h.get('Positif', 0)} positif, {h.get('Netral', 0)} netral, {h.get('Negatif', 0)} negatif.",
               f"{int((df['status'] != 'Belum dicek').sum())} dari {n} artikel sudah diperiksa manual."],
           0.6, 5.0, 12.1, 1.2, 16)

    # 3. Volume per media
    atas = media.head(12)
    s = _slide(prs, f"{media.index[0]} paling banyak memberitakan: {total.iloc[0]} artikel ({pct(total.iloc[0])})",
               "Jumlah artikel per media" + (f", 12 teratas dari {len(media)}" if len(media) > 12 else ""))
    _grafik(s, XL_CHART_TYPE.BAR_CLUSTERED, [str(i) for i in atas.index], [("Artikel", [int(v) for v in atas.sum(axis=1)])],
            0.5, 1.9, 12.3, 5.2, [BIRU])

    # 4. Tren harian
    hari = per_hari(df)
    if len(hari) > 1:
        puncak = hari.sum(axis=1).idxmax()
        s = _slide(prs, f"Pemberitaan memuncak pada {tgl(puncak)} dengan {int(hari.loc[puncak].sum())} artikel",
                   "Jumlah artikel per hari menurut sentimen")
        _tumpuk_sentimen(s, hari, 0.5, 1.9, 12.3, 5.2, batang=False)

    # 5. Sentimen per media
    besar = media[total >= 3]
    if len(besar) > 1:
        neg = (besar["Negatif"] / besar.sum(axis=1)).idxmax()
        porsi = besar.at[neg, "Negatif"] / besar.loc[neg].sum()
        jdl = (f"{neg} paling banyak bernada negatif: {porsi:.0%} artikelnya" if porsi > 0
               else "Tidak ada media dengan artikel bernada negatif")
        s = _slide(prs, jdl, "Jumlah artikel per media menurut sentimen (media dengan minimal 3 artikel)")
        _tumpuk_sentimen(s, besar.head(12), 0.5, 1.9, 12.3, 5.2)

    # 6. Tier
    tr = per_sentimen(df, "tier").sort_index()
    tr.index = [f"Tier {i}" for i in tr.index]
    if len(tr) > 1:
        besar_t = tr.sum(axis=1).idxmax()
        s = _slide(prs, f"{besar_t} menyumbang {pct(tr.loc[besar_t].sum())} pemberitaan", "Jumlah artikel per tier media menurut sentimen")
        _tumpuk_sentimen(s, tr, 0.5, 1.9, 12.3, 5.2)

    # 7. Topik / aktor / institusi
    for k in ("topik", "aktor", "institusi"):
        t = per_kategori(df, k)
        if len(t):
            s = _slide(prs, f"{NAMA_KOLOM[k]} paling sering muncul: {t.index[0]} ({int(t.iloc[0].sum())} artikel)",
                       "Satu artikel bisa masuk lebih dari satu kategori")
            _tumpuk_sentimen(s, t, 0.5, 1.9, 12.3, 5.2)

    # 8. Artikel utama
    urut = df.assign(_r=df["relevansi"].map({"Tinggi": 0, "Sedang": 1, "Rendah": 2})).sort_values(
        ["_r", "tier", "tanggal"], ascending=[True, True, False]).head(8)
    s = _slide(prs, "Artikel utama untuk dibaca", "Relevansi dan tier tertinggi, lalu terbaru. Klik judul untuk membuka artikel.")
    g = s.shapes.add_table(len(urut) + 1, 4, Inches(0.6), Inches(1.95), Inches(12.1), Inches(0.5 * (len(urut) + 1))).table
    for j, (nama, w) in enumerate([("Judul", 7.3), ("Media", 2.0), ("Tanggal", 1.5), ("Sentimen", 1.3)]):
        g.columns[j].width = Inches(w)
        g.cell(0, j).text = nama
    for i, b in enumerate(urut.itertuples(), start=1):
        g.cell(i, 0).text = b.judul if len(b.judul) <= 85 else b.judul[:84].rstrip() + "…"
        g.cell(i, 0).text_frame.paragraphs[0].runs[0].hyperlink.address = b.link
        g.cell(i, 1).text, g.cell(i, 3).text = b.media, b.sentimen
        g.cell(i, 2).text = tgl(b.tanggal) if b.tanggal == b.tanggal else "-"
    for i, baris in enumerate(g.rows):
        baris.height = Inches(0.5)
        for sel in baris.cells:
            sel.vertical_anchor = MSO_ANCHOR.MIDDLE
            sel.fill.solid()
            sel.fill.fore_color.rgb = _rgb(TINTA if i == 0 else "FFFFFF" if i % 2 else LATAR)
            for r in sel.text_frame.paragraphs[0].runs:
                r.font.size, r.font.bold = Pt(12), i == 0
                r.font.color.rgb = _rgb("FFFFFF" if i == 0 else TINTA)

    # 9. Metodologi
    s = _slide(prs, "Cakupan data dan metodologi")
    kiri = ["Cakupan", f"Periode: {periode}", f"Filter: {filter_aktif}", f"Media yang dicari: {sumber_dicari}",
            f"Dibuat {tgl(sekarang_wib())} {sekarang_wib():%H:%M} WIB"]
    for x, isi in ((0.6, kiri), (6.95, ["Cara membaca", *info_metode])):
        _tulis(s, isi[0], x, 1.6, 5.75, 0.4, 18, TINTA, True)
        _tulis(s, isi[1:], x, 2.1, 5.75, 4.8, 14, REDUP)

    keluaran = io.BytesIO()
    prs.save(keluaran)
    return keluaran.getvalue()
