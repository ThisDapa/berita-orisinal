"""Catatan lolos pemeriksaan, pasangan Python dari stempel.mjs (format berkas sama: <naskah>.lolos.json)."""
import hashlib
import json
import os


def sidik(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def catat_lolos(path, nama, lolos):
    p = path + '.lolos.json'
    isi = {}
    if os.path.exists(p):
        with open(p, encoding='utf-8') as f:
            isi = json.load(f)
    if lolos:
        isi[nama] = sidik(path)
    else:
        isi.pop(nama, None)
    if isi:
        with open(p, 'w', encoding='utf-8') as f:
            f.write(json.dumps(isi, indent=2) + '\n')
    elif os.path.exists(p):
        os.remove(p)


PEMERIKSA = ['draf', 'kemiripan', 'fakta']


def belum_lolos(path):
    """Pemeriksa yang belum lolos untuk isi naskah saat ini (pasangan belumLolos di stempel.mjs)."""
    p = path + '.lolos.json'
    isi = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    s = sidik(path)
    return [n for n in PEMERIKSA if isi.get(n) != s]
