"""
Analisis teks lokal, tanpa API: ringkasan (TextRank), sentimen (kamus kata),
dan pengelompokan liputan yang sama. Dipindahkan dari app.py tanpa mengubah logikanya.
"""
import re

import networkx as nx
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

_stopword_remover = StopWordRemoverFactory().create_stop_word_remover()


def _split_kalimat(teks):
    teks = re.sub(r"\s+", " ", teks).strip()
    # lookahead juga mengizinkan tanda kutip pembuka sebelum huruf besar/angka,
    # supaya kalimat kutipan narasumber (mis. '"...," kata Menteri...') terdeteksi
    # sebagai kalimat baru, bukan nempel ke kalimat sebelumnya.
    kalimat = re.split(r"(?<=[.!?])\s+(?=[\"'\u201c\u201d\u2018\u2019]?[A-Z0-9])", teks)
    return [k.strip() for k in kalimat if len(k.strip()) > 20]


def ringkas_ekstraktif(teks, jumlah_kalimat=3):
    if not teks or len(teks.strip()) < 200:
        return teks.strip() if teks else ""

    kalimat_list = _split_kalimat(teks)
    if len(kalimat_list) <= jumlah_kalimat:
        return " ".join(kalimat_list)

    kalimat_bersih = [_stopword_remover.remove(k.lower()) for k in kalimat_list]
    kalimat_bersih = [k if k.strip() else "kata" for k in kalimat_bersih]

    try:
        vektor = CountVectorizer().fit_transform(kalimat_bersih)
        sim_matrix = cosine_similarity(vektor)
        graph = nx.from_numpy_array(sim_matrix)
        skor = nx.pagerank(graph, max_iter=200)
    except Exception:
        return " ".join(kalimat_list[:jumlah_kalimat])

    ranking = sorted(((skor[i], i) for i in range(len(kalimat_list))), reverse=True)
    top_index = sorted(idx for _, idx in ranking[:jumlah_kalimat])
    return " ".join(kalimat_list[i] for i in top_index)


def deteksi_klaster_berita(hasil, threshold=0.30):
    """
    Kelompokkan artikel yang kemungkinan membahas kejadian/topik yang sama,
    berdasarkan kemiripan judul (TF-IDF + cosine similarity -> connected
    components via networkx). Threshold 0.30 dikalibrasi manual: pasangan
    judul yang jelas-jelas satu kejadian biasanya skor >=0.33, sementara yang
    cuma "satu rumpun topik besar" ada di kisaran 0.15-0.26.
    Hanya kembalikan klaster dengan >=2 artikel dari sumber BERBEDA.
    """
    if len(hasil) < 2:
        return []

    judul_list = [item.get("judul", "") for item in hasil]
    try:
        vektor = TfidfVectorizer().fit_transform(judul_list)
        sim_matrix = cosine_similarity(vektor)
    except ValueError:
        return []

    graph = nx.Graph()
    graph.add_nodes_from(range(len(hasil)))
    for i in range(len(hasil)):
        for j in range(i + 1, len(hasil)):
            if sim_matrix[i][j] >= threshold:
                graph.add_edge(i, j)

    klaster_valid = []
    for komponen in nx.connected_components(graph):
        if len(komponen) < 2:
            continue
        indeks = sorted(komponen)
        sumber_set = {hasil[i]["sumber"] for i in indeks}
        if len(sumber_set) >= 2:
            klaster_valid.append(indeks)

    klaster_valid.sort(key=len, reverse=True)
    return klaster_valid


_KATA_POSITIF = {
    "untung", "menguat", "naik", "tumbuh", "sukses", "berhasil", "bagus", "baik",
    "positif", "meningkat", "maju", "unggul", "menang", "juara", "prestasi",
    "apresiasi", "dukungan", "optimis", "stabil", "pulih", "membaik", "lonjak",
    "rekor", "capaian", "inovasi", "terobosan", "kemajuan", "kemenangan",
    "keuntungan", "laba", "surplus", "bangkit", "solid", "kuat", "berkembang",
    "memuaskan", "gemilang", "cemerlang", "harmonis", "damai",
    "sepakat", "rukun", "akur", "lancar", "aman", "kondusif", "efektif",
    "efisien", "produktif", "berkah", "manfaat", "subur", "makmur", "sejahtera",
}


_KATA_NEGATIF = {
    "turun", "melemah", "anjlok", "rugi", "gagal", "buruk", "negatif", "krisis",
    "korupsi", "bencana", "kecelakaan", "kebakaran", "banjir", "longsor",
    "pembunuhan", "kematian", "tewas", "meninggal", "kerusuhan", "konflik",
    "perang", "serangan", "teror", "kekerasan", "kejahatan", "pencurian",
    "penipuan", "pelanggaran", "skandal", "kontroversi", "protes", "demo",
    "tuntutan", "kecaman", "kritik", "ancaman", "bahaya", "darurat", "waspada",
    "khawatir", "cemas", "takut", "marah", "kecewa", "sedih", "duka",
    "tertekan", "terpuruk", "ambruk", "hancur", "rusak", "defisit",
    "pemecatan", "resesi", "utang", "kebangkrutan",
    "tersangka", "terdakwa", "dipenjara", "ditangkap", "diciduk", "disidang",
}


_KATA_NEGASI = {"tidak", "bukan", "jangan", "belum", "tanpa", "kurang", "gak", "ga"}


_KATA_PENGUAT = {"sangat", "sekali", "banget", "amat", "begitu", "sungguh"}


def analisis_sentimen(teks):
    """
    Return (label, skor). Label salah satu dari 'Positif'/'Negatif'/'Netral'.
    Versi 2: deteksi negasi (tidak/bukan/jangan dst di 2 kata sebelum kata
    sentimen membalik polaritasnya) dan kata penguat (sangat/sekali dst di
    2 kata sebelum ATAU sesudah menaikkan bobot jadi 2x). Tetap lexicon-based
    sederhana -- gak paham sarkasme/konteks kompleks, tapi lebih akurat dari
    versi polos buat kasus umum kayak "tidak optimis" atau "bagus sekali".
    """
    if not teks:
        return "Netral", 0
    kata_list = re.findall(r"[a-z]+", teks.lower())
    skor = 0
    for i, kata in enumerate(kata_list):
        polaritas = 1 if kata in _KATA_POSITIF else (-1 if kata in _KATA_NEGATIF else 0)
        if polaritas != 0:
            sebelum = kata_list[max(0, i - 2):i]
            sesudah = kata_list[i + 1:i + 3]
            ada_negasi = any(w in _KATA_NEGASI for w in sebelum)
            ada_penguat = any(w in _KATA_PENGUAT for w in sebelum + sesudah)
            bobot = 2 if ada_penguat else 1
            if ada_negasi:
                polaritas *= -1
            skor += polaritas * bobot
    if skor > 0:
        return "Positif", skor
    elif skor < 0:
        return "Negatif", skor
    return "Netral", skor
