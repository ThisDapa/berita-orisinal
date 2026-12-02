#!/usr/bin/env bash
# Uji mandiri skrip dan contoh naskah (contoh/) melewati ketiga pemeriksa, tanpa jaringan.
set -euo pipefail
cd "$(dirname "$0")"
S=skills/berita-orisinal/scripts
python3 -I -B $S/cek_fakta.py --uji
python3 -I -B $S/rss.py --uji
python3 -I -B $S/ambil.py --uji
python3 -I -B $S/sosmed.py --uji
node $S/cek_naskah.mjs contoh/naskah.json
python3 -I -B $S/cek_kemiripan.py contoh/naskah.json contoh/src/*.txt
python3 -I -B $S/cek_fakta.py contoh/naskah.json contoh/src/*.txt contoh/hitungan.txt --tanpa-tautan
rm -f contoh/naskah.json.lolos.json
echo "SEMUA UJI LOLOS"
