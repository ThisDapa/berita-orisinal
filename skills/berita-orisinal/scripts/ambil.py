"""Unduh satu halaman sumber ke folder kerja dan simpan teksnya, siap untuk cek_kemiripan.py dan cek_fakta.py.

Pemakaian (dari root repo):
  python3 -I scripts/ambil.py <url> <nama> [--folder storage/redaksi-YYYY-MM-DD]
  python3 -I scripts/ambil.py --uji

Hasil:
- <folder>/dl/<nama>.html atau .json: unduhan mentah. Data dari internet tidak dipercaya dan tidak dieksekusi.
- <folder>/src/<nama>.txt: teks halaman, diawali baris SUMBER dan DIAMBIL.
- <folder>/src/_sumber.tsv: daftar nama berkas, url, dan waktu ambil untuk laporan dan tautan naskah.

Halaman portal berita (references/media-lain.txt) otomatis diberi awalan "portal-": teksnya hanya untuk
cek_kemiripan.py, tidak untuk cek_fakta.py. ANTARA ditolak karena melarang pengambilan otomatis oleh AI.
Situs SvelteKit seperti sulselprov.go.id memuat isi lewat JavaScript; bila halamannya tanpa paragraf, isi diambil
dari <url>/__data.json. JSON (misalnya data BMKG) disimpan sebagai baris "kunci: nilai".
"""
import datetime
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from teks import ekstrak  # noqa: E402

UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36'
BATAS = 5_000_000
MEDIA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references', 'media-lain.txt')
DILARANG = ('antaranews.com',)


def domain_di(host, daftar):
    host = host.lower()
    return next((d for d in daftar if host == d or host.endswith('.' + d)), '')


def media_lain():
    return [x.strip() for x in open(MEDIA, encoding='utf-8') if x.strip() and not x.startswith('#')]


def unduh(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'id,en;q=0.8'})
    with urllib.request.urlopen(req, timeout=25) as r:
        data = r.read(BATAS + 1)
        if len(data) > BATAS:
            raise ValueError('halaman lebih dari 5 MB')
        return data, r.headers.get_content_type(), r.headers.get_content_charset() or 'utf-8'


def teks_json(v, kunci=''):
    """Baris dari JSON: skalar di objek jadi "kunci: nilai", teks panjang di daftar (HTML dibersihkan) jadi baris."""
    out = []
    if isinstance(v, dict):
        for k, x in v.items():
            if isinstance(x, (dict, list)):
                out += teks_json(x, k)
            elif x not in (None, ''):
                out.append(f'{k}: {bersih(x) if isinstance(x, str) else x}')
    elif isinstance(v, list):
        for x in v:
            if isinstance(x, (dict, list)):
                out += teks_json(x, kunci)
            elif isinstance(x, str) and len(x) >= 20:
                out += [b for b in bersih(x).split('\n') if b.strip()]
    return out


def bersih(t):
    t = re.sub(r'</p>|<br\s*/?>|</li>|</h\d>', '\n', t)
    return re.sub(r'[ \t]+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t))).strip()


def ambil(url, nama, folder):
    host = urllib.parse.urlparse(url).hostname or ''
    if not url.startswith('https://') or not host:
        raise ValueError('pakai alamat https lengkap')
    if domain_di(host, DILARANG):
        raise ValueError(f'{host} melarang pengambilan otomatis oleh AI; cari sumber lain')
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', nama):
        raise ValueError('nama berkas: huruf kecil, angka, dan tanda hubung')
    if domain_di(host, media_lain()) and not nama.startswith('portal-'):
        nama = 'portal-' + nama
    data, jenis, charset = unduh(url)
    teks_mentah = data.decode(charset, errors='replace')
    if 'json' in jenis:
        ext, baris = 'json', teks_json(json.loads(teks_mentah))
    else:
        ext, baris = 'html', ekstrak(teks_mentah)
        if len(baris) <= 2 and 'sveltekit' in teks_mentah:
            data_url = url.rstrip('/') + '/__data.json'
            data, _, _ = unduh(data_url)
            teks_mentah, ext = data.decode('utf-8', errors='replace'), 'json'
            baris = teks_json(json.loads(teks_mentah))
    os.makedirs(os.path.join(folder, 'dl'), exist_ok=True)
    os.makedirs(os.path.join(folder, 'src'), exist_ok=True)
    with open(os.path.join(folder, 'dl', f'{nama}.{ext}'), 'w', encoding='utf-8') as f:
        f.write(teks_mentah)
    waktu = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='minutes')
    tujuan = os.path.join(folder, 'src', f'{nama}.txt')
    with open(tujuan, 'w', encoding='utf-8') as f:
        f.write(f'SUMBER: {url}\nDIAMBIL: {waktu}\n' + '\n'.join(baris) + '\n')
    with open(os.path.join(folder, 'src', '_sumber.tsv'), 'a', encoding='utf-8') as f:
        f.write(f'{nama}.txt\t{url}\t{waktu}\n')
    return tujuan, len(baris)


def uji():
    assert domain_di('news.detik.com', ['detik.com']) == 'detik.com'
    assert domain_di('www.mpr.go.id', ['detik.com']) == ''
    assert teks_json({'title': 'Judul', 'post': '<p>Paragraf satu yang cukup panjang.</p><p>Dua.</p>'}) == [
        'title: Judul', 'post: Paragraf satu yang cukup panjang.\nDua.']
    assert teks_json([{'a': 1}, '<p>Teks panjang di dalam daftar ini.</p>']) == ['a: 1', 'Teks panjang di dalam daftar ini.']
    for url, pesan in [('http://a.go.id/x', 'https'), ('https://www.antaranews.com/x', 'melarang')]:
        try:
            ambil(url, 'x', '/nonexistent')
            raise AssertionError(url)
        except ValueError as e:
            assert pesan in str(e), e
    print('uji lolos')


if __name__ == '__main__':
    if '--uji' in sys.argv:
        uji()
        sys.exit(0)
    arg = [a for a in sys.argv[1:] if not a.startswith('--')]
    folder = sys.argv[sys.argv.index('--folder') + 1] if '--folder' in sys.argv else '.'
    if '--folder' in sys.argv:
        arg.remove(folder)
    if len(arg) != 2:
        sys.exit('pemakaian: ambil.py <url> <nama> [--folder storage/redaksi-YYYY-MM-DD]')
    try:
        path, n = ambil(arg[0], arg[1], folder)
    except Exception as e:  # pesan singkat untuk penulis; tidak ada berkas setengah jadi
        sys.exit(f'gagal mengambil {arg[0]}: {e}')
    print(f'{path}: {n} baris')
