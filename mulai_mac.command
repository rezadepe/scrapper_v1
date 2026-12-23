#!/bin/bash
# Jalankan aplikasi monitoring di Mac:  klik dua kali, atau  bash mulai_mac.command
# Cek kesehatan semua sumber:           bash mulai_mac.command cek
# Harus tetap cocok dengan bash 3.2 bawaan macOS.
cd "$(dirname "$0")" || exit 1

gagal() { printf '\n%s\n' "$1" >&2; exit 1; }
cukup_baru() { "$1" -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; }

cari_python() {
    local nama p
    # Tanpa Command Line Tools, /usr/bin/python3 di Mac hanya memunculkan jendela pemasangan
    for nama in python3.13 python3.12 python3.11 python3.14 python3.10 python3; do
        for p in "/Library/Frameworks/Python.framework/Versions/${nama#python}/bin/$nama" \
                 "/opt/homebrew/bin/$nama" "/usr/local/bin/$nama" "$(command -v "$nama")"; do
            [ -x "$p" ] || continue
            [ "$p" = /usr/bin/python3 ] && [ "$(uname)" = Darwin ] && ! xcode-select -p >/dev/null 2>&1 && continue
            cukup_baru "$p" && { echo "$p"; return 0; }
        done
    done
    return 1
}

case "${1:-}" in
    ""|cek) ;;
    *) gagal "Pilihan '$1' tidak dikenal. Pakai tanpa pilihan, atau: cek" ;;
esac

PY=.venv/bin/python
if ! cukup_baru "$PY"; then
    DASAR=$(cari_python) || gagal "Python 3.10 atau lebih baru belum ada di komputer ini.
Unduh dari https://www.python.org/downloads/macos/ , pasang, lalu jalankan file ini lagi."
    echo "Menyiapkan lingkungan Python (sekali saja)..."
    "$DASAR" -m venv --clear .venv || gagal "Gagal membuat folder .venv. Pastikan folder ini bisa ditulisi."
fi

# Salinan requirements.txt baru disimpan setelah pemasangan berhasil, jadi yang terputus akan diulang
if ! cmp -s requirements.txt .venv/requirements_terpasang.txt; then
    echo "Memasang paket yang dibutuhkan (beberapa menit saat pertama kali)..."
    "$PY" -m pip install --disable-pip-version-check -q -r requirements.txt \
        || gagal "Pemasangan paket gagal. Periksa koneksi internet, lalu jalankan file ini lagi."
    cp requirements.txt .venv/requirements_terpasang.txt
fi

if [ "${1:-}" = cek ]; then
    "$PY" -m qa.health_check --label mac || gagal "Health check berhenti karena error."
    printf '\nSelesai. Laporan: %s/reports/SUMMARY.md\n' "$PWD"
else
    echo "Aplikasi akan terbuka di browser. Untuk berhenti: tekan Ctrl+C di jendela ini."
    exec "$PY" -m streamlit run app_monitoring.py --server.address localhost --server.showEmailPrompt false
fi
