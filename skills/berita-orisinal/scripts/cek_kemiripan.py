"""Uji kemiripan naskah dengan teks sumber (artikel portal yang dipakai sebagai petunjuk, atau siaran pers).

Pemakaian: python3 -I cek_kemiripan.py draf.json sumber1.txt [sumber2.txt ...]
Gagal (exit 1) bila terhadap salah satu sumber: trigram yang sama > 15 persen, atau ada kalimat
(>= 6 kata) yang separuh trigramnya ada di sumber. Blok kutipan (quote) tidak dihitung karena kutipan
resmi memang harus sama persis.
Sebagai acuan: berita tulis ulang lama di situs ini rata-rata 16 persen trigram dan sampai 50 persen
kalimat terangkat; naskah dari sumber primer yang ditulis sendiri biasanya di bawah 10 persen dan 0 kalimat.
"""
import json
import os
import re
import sys

# -I tidak memasukkan folder skrip ke sys.path; stempel.py ada di folder yang sama (bukan folder unduhan).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stempel import catat_lolos  # noqa: E402

BATAS_TRIGRAM = 0.15
BATAS_KALIMAT = 0.5


def tokens(s):
    return re.findall(r'[a-z0-9]+', s.lower())


def grams(t, n):
    return {tuple(t[i:i + n]) for i in range(len(t) - n + 1)}


def naskah(a):
    parts = [a.get('lead', '')]
    for b in a.get('blocks', []):
        if b.get('t') == 'quote':
            continue
        parts.append(b.get('text', ''))
        parts.extend(x for x in b.get('items', []) if isinstance(x, str))
    # Tautan [teks](url) dihitung teksnya saja.
    return re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', '\n'.join(parts))


data = json.load(open(sys.argv[1], encoding='utf-8'))
drafts = data if isinstance(data, list) else [data]
sources = [(p, open(p, encoding='utf-8', errors='replace').read()) for p in sys.argv[2:]]
if not sources:
    sys.exit('beri minimal satu file teks sumber')
gagal = False
for a in drafts:
    teks = naskah(a)
    t = tokens(teks)
    kalimat = [k for k in re.split(r'(?<=[.!?])\s+', teks) if len(k.split()) >= 6]
    for path, src in sources:
        s3 = grams(tokens(src), 3)
        g3 = grams(t, 3)
        rasio = len(g3 & s3) / max(1, len(g3))
        terangkat = [k for k in kalimat if len(grams(tokens(k), 3) & s3) / max(1, len(grams(tokens(k), 3))) >= BATAS_KALIMAT]
        buruk = rasio > BATAS_TRIGRAM or terangkat
        gagal |= bool(buruk)
        print(f"{a.get('slug')} vs {path}: trigram sama {rasio * 100:.0f}% | kalimat terangkat {len(terangkat)} | {'GAGAL' if buruk else 'lolos'}")
        for k in terangkat[:5]:
            print('   ~ ' + k[:160])
catat_lolos(sys.argv[1], 'kemiripan', not gagal)
sys.exit(1 if gagal else 0)
