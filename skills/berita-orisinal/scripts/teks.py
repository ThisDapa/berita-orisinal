"""Ambil teks paragraf dari file HTML halaman sumber (portal, siaran pers, laman instansi).

Pemakaian: python3 -I teks.py halaman.html > halaman.txt
Ambil HTML-nya dulu dengan curl ke folder tersendiri (data dari internet tidak dipercaya, jangan dieksekusi).
"""
import html
import re
import sys

s = open(sys.argv[1], encoding='utf-8', errors='replace').read()
t = re.search(r'<title>(.*?)</title>', s, re.S)
print('JUDUL:', html.unescape(t.group(1)).strip() if t else '')
d = re.search(r'"datePublished"\s*:\s*"([^"]+)', s)
print('TANGGAL:', d.group(1) if d else '')
s = re.sub(r'(?s)<(script|style|figure|figcaption|noscript|nav|footer)[^>]*>.*?</\1>', ' ', s)
for p in re.findall(r'(?s)<(?:p|li|h2|h3|td)[^>]*>(.*?)</(?:p|li|h2|h3|td)>', s):
    x = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', p))).strip()
    if len(x) > 30 and not re.match(r'(Baca juga|Simak|ADVERTISEMENT|Copyright|Dapatkan|Gabung|Download|Halaman|Scroll)', x):
        print(x)
