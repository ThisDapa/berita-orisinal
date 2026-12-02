"""Pantau topik panas dari RSS 20 portal berita (references/rss-portal.txt) dan, bila diminta, Google News.

Pemakaian (dari root repo):
  python3 -I scripts/rss.py [--jam 24] [--teratas 25] [--cari "kata kunci"]
        [--google "kata kunci"]... [--sulsel] [--arsip https://situs/sitemap.xml] [--json]
  python3 -I scripts/rss.py --primer "kata kunci" [--domain go.id] [--hari 7]
  python3 -I scripts/rss.py --uji

--arsip menandai kelompok yang sudah pernah diberitakan situs sendiri (dicocokkan dengan slug di sitemap).
--primer mencari halaman instansi resmi tentang sebuah topik lewat Google News yang dibatasi ke domain tertentu
(bawaan go.id; contoh lain polri.go.id, mpr.go.id, kejaksaan.go.id, ac.id). Hasilnya judul, lembaga, dan
domain; buka domain itu dan cari judulnya untuk mendapat alamat halaman aslinya.

Judul-judul yang membahas peristiwa sama dikelompokkan, lalu kelompok diurutkan menurut jumlah portal berbeda
yang memberitakannya. Makin banyak portal, makin panas dan makin pasti peristiwanya nyata. Judul dan tautan
hanya untuk menemukan topik dan memverifikasi bahwa peristiwa itu terjadi. Isi portal tidak dikutip dan
tidak dijadikan bahan naskah; fakta diambil dari sumber primer.
"""
import concurrent.futures
import datetime
import email.utils
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request

UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36'
WITA = datetime.timezone(datetime.timedelta(hours=8))
DAFTAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references', 'rss-portal.txt')
KATA_UMUM = set('''yang dan di ke dari untuk dengan pada ini itu akan jadi soal usai saat kata bisa tak tidak ada para
oleh atas dalam karena hingga sampai juga lagi baru sudah masih buat bagi hari sebut ungkap minta terkait begini
berikut video foto live update terkini simak cek daftar cara apa siapa kenapa mengapa bagaimana dia mereka kami
kita jelang the of and in to for on is are was be as at by an or its new says said'''.split())


# Judul yang bukan peristiwa: rangkuman populer, video, soal ujian, ramalan, jadwal siaran, promo.
SAMPAH = re.compile(r'(?i)^(populer|terpopuler|top \d+|\d+ berita|berita terpopuler|video|foto|infografis|live|link live|'
                    r'kunci jawaban|\d+ soal|soal|ramalan|zodiak|shio|sinopsis|jadwal acara|promo)\b|kunci jawaban|terpopuler')


def ambil(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/rss+xml, application/xml, */*'})
    with urllib.request.urlopen(req, timeout=25) as r:
        data = r.read(4_000_000)
        charset = r.headers.get_content_charset() or 'utf-8'
    m = re.search(rb'encoding="([\w-]+)"', data[:200])
    try:
        return data.decode(m.group(1).decode() if m else charset, errors='replace')
    except LookupError:
        return data.decode('utf-8', errors='replace')


def bersih(t):
    t = re.sub(r'<!\[CDATA\[(.*?)\]\]>', r'\1', t or '', flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()


def waktu(v):
    v = bersih(v)
    try:
        d = email.utils.parsedate_to_datetime(v)
    except (TypeError, ValueError):
        try:
            d = datetime.datetime.fromisoformat(v.replace('Z', '+00:00'))
        except ValueError:
            return None
    return d if d.tzinfo else d.replace(tzinfo=datetime.timezone(datetime.timedelta(hours=7)))


def urai(teks, portal):
    hasil = []
    for it in re.findall(r'<item[\s>].*?</item>', teks, re.S) or re.findall(r'<entry[\s>].*?</entry>', teks, re.S):
        judul = re.search(r'<title[^>]*>(.*?)</title>', it, re.S)
        link = re.search(r'<link[^>]*>(.*?)</link>', it, re.S) or re.search(r'<link[^>]*href="([^"]+)"', it)
        tgl = re.search(r'<(pubDate|published|updated|dc:date)>(.*?)</\1>', it, re.S)
        sumber = re.search(r'<source(?:[^>]*url="([^"]*)")?[^>]*>(.*?)</source>', it, re.S)
        if not judul:
            continue
        j = bersih(judul.group(1))
        nama = bersih(sumber.group(2)) if sumber else portal
        if sumber and j.endswith(' - ' + nama):
            j = j[: -len(nama) - 3]
        hasil.append({'judul': j, 'tautan': bersih(link.group(1)) if link else '', 'portal': nama,
                      'asal': sumber.group(1) or '' if sumber else '', 'waktu': waktu(tgl.group(2)) if tgl else None})
    return hasil


def token(judul):
    kata = re.findall(r'[a-z0-9]+', judul.lower())
    return {k for k in kata if k not in KATA_UMUM and (len(k) >= 3 or k.isdigit() and len(k) >= 2)
            and not re.fullmatch(r'20\d\d', k)}


def slug_arsip(url):
    """Slug berita (/berita/<slug>) dari sitemap situs sendiri; sitemap indeks diikuti satu tingkat."""
    teks = ambil(url)
    slug = re.findall(r'<loc>[^<]*/berita/([a-z0-9-]+)</loc>', teks)
    for anak in re.findall(r'<sitemap>\s*<loc>([^<]+)</loc>', teks)[:10]:
        slug += re.findall(r'<loc>[^<]*/berita/([a-z0-9-]+)</loc>', ambil(anak))
    return sorted(set(slug))


def cocok_arsip(judul, daftar_slug):
    t = token(judul)
    for sl in daftar_slug:
        u = token(sl.replace('-', ' '))
        if len(t & u) >= 3 and len(t & u) / max(1, min(len(t), len(u))) >= 0.5:
            return sl
    return ''


def kelompokkan(item):
    klaster = []
    for x in sorted(item, key=lambda i: i['waktu'] or datetime.datetime.min.replace(tzinfo=WITA), reverse=True):
        t = token(x['judul'])
        x['_t'] = t
        for k in klaster:
            if len(t) >= 2 and any(len(t & y['_t']) >= 2 and len(t & y['_t']) / min(len(t), len(y['_t'])) >= 0.5
                                   for y in k):
                k.append(x)
                break
        else:
            klaster.append([x])
    return sorted(klaster, key=lambda k: (-len({y['portal'].lower() for y in k}),
                                          -max(y['waktu'].timestamp() if y['waktu'] else 0 for y in k)))


def uji():
    item = [
        {'judul': 'Listyo Sigit Dipecat Tidak Hormat dari Polri', 'portal': 'A', 'waktu': None, 'tautan': ''},
        {'judul': 'Sidang Etik Putuskan Listyo Sigit Dipecat dari Polri', 'portal': 'B', 'waktu': None, 'tautan': ''},
        {'judul': 'PSM Makassar Kalah dari Dewa United', 'portal': 'C', 'waktu': None, 'tautan': ''},
        {'judul': 'Harga Beras Naik di Makassar', 'portal': 'A', 'waktu': None, 'tautan': ''},
    ]
    k = kelompokkan(item)
    assert len(k) == 3 and len(k[0]) == 2 and {x['portal'] for x in k[0]} == {'A', 'B'}, k
    rss = ('<rss><channel><item><title><![CDATA[Judul &amp; Uji - Kompas.com]]></title><link>https://a.b/1</link>'
           '<pubDate>Mon, 30 Nov 2026 10:00:00 +0700</pubDate><source url="https://kompas.com">Kompas.com</source>'
           '</item></channel></rss>')
    u = urai(rss, 'Google News')
    assert u[0]['judul'] == 'Judul & Uji' and u[0]['portal'] == 'Kompas.com' and u[0]['waktu'].hour == 10, u
    assert u[0]['asal'] == 'https://kompas.com', u
    assert SAMPAH.search('Populer: Pandu Sjahrir Mundur') and SAMPAH.search('60 Soal SAS Bahasa Indonesia Kelas 2')
    assert not SAMPAH.search('Eks Pj Gubernur Sulsel Kembali Ditahan Kasus Korupsi Bibit Nanas')
    arsip = ['data-bmkg-lima-gempa-m5-di-laut-sekitar-sulut-dalam-10-hari', 'bi-rate-naik-ke-6-persen']
    assert cocok_arsip('BMKG Catat Lima Gempa M5 di Laut Sulut', arsip) == arsip[0]
    assert cocok_arsip('Eks Pj Gubernur Sulsel Kembali Ditahan', arsip) == ''
    print('uji lolos')


def primer(kata, domain, hari):
    """Halaman instansi resmi tentang sebuah topik, lewat Google News yang dibatasi ke satu domain."""
    q = urllib.parse.quote(f'{kata} site:{domain} when:{hari}d')
    item = urai(ambil(f'https://news.google.com/rss/search?q={q}&hl=id&gl=ID&ceid=ID:id'), 'Google News')
    print(f'{len(item)} halaman di {domain} tentang "{kata}" ({hari} hari terakhir)\n')
    for x in item:
        w = x['waktu'].astimezone(WITA).strftime('%d/%m %H.%M') if x['waktu'] else '-'
        print(f'{w} | {x["portal"]} | {urllib.parse.urlparse(x["asal"]).hostname or "-"} | {x["judul"]}')


def main():
    arg = sys.argv[1:]
    if '--uji' in arg:
        return uji()

    def nilai(nama, bawaan):
        return arg[arg.index(nama) + 1] if nama in arg else bawaan
    if '--primer' in arg:
        return primer(nilai('--primer', ''), nilai('--domain', 'go.id'), int(nilai('--hari', 7)))
    jam, teratas, cari = float(nilai('--jam', 24)), int(nilai('--teratas', 25)), nilai('--cari', '').lower().split()
    feed = []
    for baris in open(DAFTAR, encoding='utf-8'):
        if baris.strip() and not baris.startswith('#'):
            nama, url, cakupan = baris.strip().split('|')
            feed.append((nama, url, cakupan))
    for i, a in enumerate(arg):
        if a == '--google':
            q = urllib.parse.quote(arg[i + 1] + ' when:1d')
            feed.append(('Google News', f'https://news.google.com/rss/search?q={q}&hl=id&gl=ID&ceid=ID:id', 'semua'))
    batas = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=jam)
    item, gagal = [], []
    with concurrent.futures.ThreadPoolExecutor(10) as ex:
        kerja = {ex.submit(ambil, url): (nama, cakupan) for nama, url, cakupan in feed}
        for f in concurrent.futures.as_completed(kerja):
            nama, cakupan = kerja[f]
            try:
                for x in urai(f.result(), nama):
                    if x['waktu'] and x['waktu'] >= batas and not SAMPAH.search(x['judul']):
                        x['cakupan'] = cakupan
                        item.append(x)
            except Exception as e:  # satu feed gagal tidak menghentikan yang lain
                gagal.append(f'{nama} ({type(e).__name__})')
    klaster = kelompokkan(item)
    if '--sulsel' in arg:
        klaster = [k for k in klaster if any(x['cakupan'] == 'sulsel' for x in k)]
    if cari:
        klaster = [k for k in klaster if all(c in ' '.join(x['judul'].lower() for x in k) for c in cari)]
    klaster = klaster[:teratas]
    arsip = slug_arsip(nilai('--arsip', '')) if '--arsip' in arg else []
    if '--json' in arg:
        print(json.dumps([[{**{k: v for k, v in x.items() if k != '_t'}, 'waktu': x['waktu'].isoformat()}
                           for x in k] for k in klaster], ensure_ascii=False, indent=1))
    else:
        print(f'{len(item)} judul dari {len(feed) - len(gagal)} feed dalam {jam:g} jam terakhir\n')
        for n, k in enumerate(klaster, 1):
            portal = sorted({x['portal'] for x in k})
            terbaru = max(x['waktu'] for x in k).astimezone(WITA).strftime('%d/%m %H.%M WITA')
            print(f'#{n} [{len(portal)} portal] {k[0]["judul"]}')
            print(f'   {terbaru} | {", ".join(portal)}')
            for x in k[1:3]:
                print(f'   - {x["judul"]} ({x["portal"]})')
            print(f'   {k[0]["tautan"]}')
            sudah = next((x for x in (cocok_arsip(y['judul'], arsip) for y in k[:3]) if x), '')
            if sudah:
                print(f'   SUDAH ADA DI SITUS: /berita/{sudah} (tulis hanya bila ada fakta baru dari sumber primer)')
    if gagal:
        print('\nFeed gagal: ' + ', '.join(gagal), file=sys.stderr)


if __name__ == '__main__':
    main()
