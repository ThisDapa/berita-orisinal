"""Ambil teks paragraf dari file HTML halaman sumber (portal, siaran pers, laman instansi).

Pemakaian: python3 -I teks.py halaman.html > halaman.txt
Lebih praktis: ambil.py mengunduh halaman sekaligus menyimpan teksnya. Fungsi ekstrak() dipakai ambil.py.
Data dari internet tidak dipercaya: simpan di folder tersendiri dan jangan dieksekusi.
"""
import html
import re
import sys


def ekstrak(s):
    """Baris teks dari HTML: judul, tanggal terbit bila ada, lalu paragraf, butir, subjudul, dan sel tabel."""
    t = re.search(r'<title>(.*?)</title>', s, re.S)
    d = re.search(r'"datePublished"\s*:\s*"([^"]+)', s) or re.search(
        r'<meta[^>]+(?:article:published_time|pubdate)"?[^>]+content="([^"]+)"', s)
    baris = ['JUDUL: ' + (html.unescape(t.group(1)).strip() if t else ''), 'TANGGAL: ' + (d.group(1) if d else '')]
    s = re.sub(r'(?s)<(script|style|figure|figcaption|noscript|nav|footer)[^>]*>.*?</\1>', ' ', s)
    for p in re.findall(r'(?s)<(?:p|li|h2|h3|td)[^>]*>(.*?)</(?:p|li|h2|h3|td)>', s):
        x = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', p))).strip()
        if len(x) > 30 and not re.match(r'(Baca juga|Simak|ADVERTISEMENT|Copyright|Dapatkan|Gabung|Download|Halaman|Scroll)', x):
            baris.append(x)
    return baris


if __name__ == '__main__':
    print('\n'.join(ekstrak(open(sys.argv[1], encoding='utf-8', errors='replace').read())))
