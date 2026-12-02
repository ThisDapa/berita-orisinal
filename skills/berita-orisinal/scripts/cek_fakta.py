"""Cek fakta naskah terhadap teks sumber primer, sebelum naskah boleh dikirim ke panel redaksi.

Pemakaian (dari root repo):
  python3 -I cek_fakta.py naskah.json sumber1.txt [sumber2.txt ...] hitungan.txt [--tanpa-tautan]
  python3 -I cek_fakta.py --uji

Yang diperiksa untuk setiap berita:
1. Angka. Setiap angka di judul, lead, fakta kunci, isi, dan meta harus ada di teks sumber primer atau di
   hitungan.txt (keluaran Python saat menghitung ulang). Angka yang dibulatkan dari sumber dianggap cocok,
   satuan triliun/miliar/juta/ribu ikut diperhitungkan, dan format Indonesia (1.035; 10,97) maupun format
   Python (1035; 10.97) sama-sama dikenali. Angka yang tidak ditemukan dianggap belum terverifikasi.
2. Kutipan. Isi setiap blok quote harus ada kata per kata di salah satu teks sumber.
3. Hari dan tanggal. "Senin (30/11/2026)" atau "Jumat, 11 Desember 2026" harus cocok dengan kalender.
4. Tautan. source_url dan setiap tautan di naskah harus bisa dibuka (status di bawah 400).

Jangan ikutkan teks portal berita lain sebagai sumber di sini: fakta yang hanya ada di media lain tidak boleh
masuk naskah. Lolos berarti dicatat di <naskah>.lolos.json; gagal berarti exit 1.
"""
import calendar
import datetime
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stempel import catat_lolos  # noqa: E402

SATUAN = {'triliun': 1e12, 'miliar': 1e9, 'milyar': 1e9, 'juta': 1e6, 'ribu': 1e3}
HARI = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu']
BULAN = ['januari', 'februari', 'maret', 'april', 'mei', 'juni', 'juli', 'agustus', 'september', 'oktober',
         'november', 'desember']
ANGKA = re.compile(r'(?<![\d.,])(\d[\d.,]*\d|\d)(?![\d])(?:\s*(triliun|miliar|milyar|juta|ribu)\b)?', re.I)
JAM = re.compile(r'\b(\d{1,2})[.:](\d{2})\b')


def tanpa_tautan(t):
    return re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', str(t or ''))


def baca_indonesia(tok):
    """'1.035' -> (1035, 0); '10,97' -> (10.97, 2); '2026' -> (2026, 0). None bila bukan format Indonesia."""
    if re.fullmatch(r'\d{1,3}(\.\d{3})+(,\d+)?', tok):
        tok = tok.replace('.', '')
    if re.fullmatch(r'\d+,\d+', tok):
        return float(tok.replace(',', '.')), len(tok.split(',')[1])
    if re.fullmatch(r'\d+', tok):
        return float(tok), 0
    return None


def baca_semua(tok):
    """Semua tafsiran nilai sebuah angka di teks sumber (format Indonesia maupun format Python/Inggris)."""
    hasil = set()
    v = baca_indonesia(tok)
    if v:
        hasil.add(v[0])
    t = tok.replace(',', '') if re.fullmatch(r'\d{1,3}(,\d{3})+(\.\d+)?', tok) else tok
    if re.fullmatch(r'\d+(\.\d+)?', t):
        hasil.add(float(t))
    return hasil


def nilai_korpus(teks):
    vals = set()
    for m in ANGKA.finditer(teks):
        for v in baca_semua(m.group(1)):
            vals.add(v)
            if m.group(2):
                vals.add(v * SATUAN[m.group(2).lower()])
    jam = {f'{int(h):02d}:{mm}' for h, mm in JAM.findall(teks)}
    return vals, jam


def cocok(nilai, desimal, kali, korpus):
    for c in korpus:
        for x in (c, c / kali):
            if abs(round(x, desimal) - nilai) < 1e-9:
                return True
    return False


def angka_naskah(teks):
    """Daftar (token, nilai, desimal, pengali, konteks, jam) dari teks naskah."""
    out = []
    for m in ANGKA.finditer(teks):
        tok, sat = m.group(1), (m.group(2) or '').lower()
        awal, akhir = m.start(), m.end()
        konteks = teks[max(0, awal - 40):akhir + 25].replace('\n', ' ')
        jam = re.fullmatch(r'(\d{1,2})\.(\d{2})', tok)
        dekat = teks[max(0, awal - 8):awal].lower() + teks[akhir:akhir + 6].upper()
        if jam and ('pukul' in dekat or 'WI' in dekat):
            out.append((tok, None, 0, 1, konteks, f'{int(jam.group(1)):02d}:{jam.group(2)}'))
            continue
        v = baca_indonesia(tok)
        if v is None:
            out.append((tok, None, 0, 1, konteks, None))
            continue
        out.append((tok, v[0], v[1], SATUAN.get(sat, 1), konteks, None))
    return out


def normal(t):
    return ' '.join(re.sub(r'[^\w]+', ' ', t.lower()).split())


def cek_hari(teks):
    salah = []
    pola = re.compile(r'\b(' + '|'.join(HARI) + r')\b[,\s(]*(\d{1,2})(?:/(\d{1,2})/(\d{4})|\s+(' + '|'.join(BULAN)
                      + r')(?:\s+(\d{4}))?)', re.I)
    tahun_ini = datetime.date.today().year
    for m in pola.finditer(teks):
        hari, tgl = m.group(1).capitalize(), int(m.group(2))
        bulan = int(m.group(3)) if m.group(3) else BULAN.index(m.group(5).lower()) + 1
        tahun = [int(m.group(4) or m.group(6))] if (m.group(4) or m.group(6)) else [tahun_ini, tahun_ini + 1]
        benar = []
        for th in tahun:
            try:
                benar.append(HARI[datetime.date(th, bulan, tgl).weekday()])
            except ValueError:
                pass
        if benar and hari not in benar:
            salah.append(f'"{m.group(0).strip()}" seharusnya hari {benar[0]}')
    return salah


def cek_tautan(urls):
    rusak = []
    for u in sorted(set(urls)):
        try:
            req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) Chrome/130',
                                                     'Range': 'bytes=0-2047'})
            with urllib.request.urlopen(req, timeout=25) as r:
                if r.status >= 400:
                    rusak.append(f'{u} ({r.status})')
        except urllib.error.HTTPError as e:
            if e.code >= 400 and e.code != 416:
                rusak.append(f'{u} ({e.code})')
        except Exception as e:  # jaringan, sertifikat, batas waktu
            rusak.append(f'{u} ({type(e).__name__})')
    return rusak


def teks_naskah(a):
    blok = [b for b in a.get('blocks', []) if b.get('t') not in ('quote', 'readalso', 'embed', 'image')]
    bagian = [a.get('title', ''), a.get('lead', ''), *a.get('facts', []), a.get('meta_title', ''),
              a.get('meta_desc', '')]
    for b in blok:
        bagian.append(b.get('text', ''))
        bagian.extend(x for x in b.get('items', []) if isinstance(x, str))
    return tanpa_tautan('\n'.join(bagian))


TANGGAL = re.compile(r'\b(\d{1,2})/(\d{1,2})/(\d{4})\b')


def cek_tanggal(teks, korpus_teks):
    """Tanggal 30/11/2026 di naskah harus ada di sumber dalam bentuk apa pun; angkanya tidak dicek satu per satu."""
    kecil = korpus_teks.lower()
    salah = []
    for d, m, y in {x.groups() for x in TANGGAL.finditer(teks)}:
        d, m, y = int(d), int(m), int(y)
        if not 1 <= m <= 12:
            salah.append(f'tanggal {d}/{m}/{y} tidak valid')
            continue
        bentuk = [f'{d} {BULAN[m - 1]} {y}', f'{d:02d} {BULAN[m - 1]} {y}', f'{d}/{m}/{y}', f'{d:02d}/{m:02d}/{y}',
                  f'{y}-{m:02d}-{d:02d}', f'({d}/{m})', f'({d:02d}/{m:02d})', f'{d} {BULAN[m - 1]}',
                  f'{d}/{m}/{str(y)[2:]}']
        if not any(b in kecil for b in bentuk):
            salah.append(f'tanggal {d}/{m}/{y} tidak ditemukan di sumber')
    return salah


def periksa(a, korpus_teks, tautan=True):
    korpus, jam = nilai_korpus(korpus_teks)
    korpus_normal = normal(korpus_teks)
    masalah = []
    teks = teks_naskah(a)
    masalah += cek_tanggal(teks, korpus_teks)
    for tok, nilai, desimal, kali, konteks, j in angka_naskah(TANGGAL.sub('[tanggal]', teks)):
        if j:
            if j not in jam:
                masalah.append(f'jam {tok} tidak ada di sumber: "...{konteks.strip()}..."')
        elif nilai is None:
            masalah.append(f'angka {tok} formatnya tidak lazim (pakai 1.035 atau 10,97): "...{konteks.strip()}..."')
        elif not cocok(nilai, desimal, kali, korpus):
            masalah.append(f'angka {tok} tidak ditemukan di sumber atau hitungan: "...{konteks.strip()}..."')
    for b in a.get('blocks', []):
        if b.get('t') != 'quote':
            continue
        if normal(b.get('text', '')) not in korpus_normal:
            masalah.append(f'kutipan tidak sama persis dengan sumber: "{b.get("text", "")[:80]}..."')
        # Nama narasumber (bagian cite sebelum koma pertama) juga harus ada di sumber.
        nama = normal(re.sub(r'\(.*?\)', '', b.get('cite', '')).split(',')[0])
        if nama and nama not in korpus_normal:
            masalah.append(f'narasumber kutipan "{nama}" tidak ditemukan di sumber')
    masalah += cek_hari(teks + '\n' + tanpa_tautan(a.get('caption', '')))
    if tautan:
        urls = [a.get('source_url', '')] + re.findall(r'\]\((https?://[^)\s]+)\)', json.dumps(a, ensure_ascii=False))
        urls += [b.get('url', '') for b in a.get('blocks', []) if b.get('t') == 'embed']
        masalah += [f'tautan tidak bisa dibuka: {x}' for x in cek_tautan([u for u in urls if u])]
    return masalah


def uji():
    assert baca_indonesia('1.035') == (1035.0, 0)
    assert baca_indonesia('10,97') == (10.97, 2)
    assert baca_indonesia('15.30') is None
    assert 10.97 in baca_semua('10.97') and 1035.0 in baca_semua('1.035')
    korpus, jam = nilai_korpus('Nilai limit Rp410.608.140.980, porsi 73.13, bea 117300000, mulai 15:30 WIB')
    assert cocok(410.6, 1, 1e9, korpus)          # Rp410,6 miliar (dibulatkan)
    assert cocok(73.1, 1, 1, korpus)             # 73,1 persen dari hitungan Python
    assert cocok(117.3, 1, 1e6, korpus)          # Rp117,3 juta
    assert not cocok(412.0, 0, 1e9, korpus)      # angka karangan
    assert '15:30' in jam
    a = {'title': 'Uji', 'lead': 'Rp410,6 miliar dibuka pukul 15.30 WIB, Senin (30/11/2026).',
         'blocks': [{'t': 'p', 'text': 'Ada 999 lot misterius.'},
                    {'t': 'quote', 'text': 'Kalimat resmi persis.', 'cite': 'Budi Santoso, Juru Bicara (siaran pers)'}]}
    m = periksa(a, 'Rp410.608.140.980 pada 15:30 tanggal 30/11/2026. "Kalimat resmi, persis." kata Budi Santoso.', tautan=False)
    assert any('999' in x for x in m) and len(m) == 1, m
    m = periksa(a, 'Rp410.608.140.980 pada 15:30 tanggal 30/11/2026. "Kalimat resmi, persis." kata Ahmad.', tautan=False)
    assert any('narasumber' in x for x in m), m
    assert cek_tanggal('Senin (30/11/2026)', 'pada Senin, 30 November 2026') == []
    assert cek_tanggal('Selasa (8/12/2026)', 'pada 9 Desember 2026') != []
    assert cek_hari('Selasa, 8 Desember 2026') == []
    assert cek_hari('Senin, 8 Desember 2026') != []
    print('uji lolos')


if __name__ == '__main__':
    if '--uji' in sys.argv:
        uji()
        sys.exit(0)
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(args) < 2:
        sys.exit('pemakaian: cek_fakta.py naskah.json sumber1.txt [...] hitungan.txt [--tanpa-tautan]')
    data = json.load(open(args[0], encoding='utf-8'))
    korpus_teks = '\n'.join(open(p, encoding='utf-8', errors='replace').read() for p in args[1:])
    total = 0
    for a in data if isinstance(data, list) else [data]:
        m = periksa(a, korpus_teks, tautan='--tanpa-tautan' not in sys.argv)
        total += len(m)
        print(f"{a.get('slug')} | {'MASALAH:' if m else 'lolos cek fakta'}")
        for x in m:
            print('  - ' + x)
    # Tanpa cek tautan, naskah belum dianggap lolos untuk dikirim.
    catat_lolos(args[0], 'fakta', total == 0 and '--tanpa-tautan' not in sys.argv)
    sys.exit(1 if total else 0)
