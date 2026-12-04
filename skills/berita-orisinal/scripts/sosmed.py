"""Berita dan foto dari media sosial, berpusat pada akun resmi lembaga (references/akun-resmi.txt).

Pemakaian (dari root repo):
  python3 -I scripts/sosmed.py akun [--lembaga "kata"]
  python3 -I scripts/sosmed.py terbaru [--jam 72] [--lembaga "kata"]
  python3 -I scripts/sosmed.py cari "kata kunci" [--platform x|youtube|facebook] [--batas 10]
  python3 -I scripts/sosmed.py foto <url-unggahan-atau-halaman-.go.id> <nama> --folder <folder-kerja>
        [--izin <berkas-bukti-izin>] [--berkas <foto-yang-sudah-diunduh> --akun <akun-pengunggah>]
  python3 -I scripts/sosmed.py --uji

Tanpa Agent-Reach, yang berjalan: kanal YouTube resmi lewat RSS (terbaru, dan cari di judul video kanal resmi),
serta foto dari video YouTube. X, Instagram, Facebook, dan pencarian YouTube penuh memakai Agent-Reach
(https://github.com/Panniantong/agent-reach) yang dipasang dan di-login-kan sendiri oleh pemilik komputer.
Skrip ini tidak pernah login, tidak meminta kata sandi, dan berhenti bila platform meminta verifikasi.

Gerbang lisensi foto (UU 28/2014 Pasal 43 huruf b): gambar hanya diunduh bila pengunggahnya akun berjenis
pemerintah atau lembaga-negara di akun-resmi.txt, atau bila --izin menunjuk bukti izin tertulis pengunggah.
Setiap foto disertai <foto>.asal.json; cek_naskah.mjs menolak foto berkredit media sosial tanpa catatan itu.
"""
import datetime
import html
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request

UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36'
WITA = datetime.timezone(datetime.timedelta(hours=8))
DAFTAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references', 'akun-resmi.txt')
CACHE = os.path.join(os.path.expanduser('~'), '.cache', 'berita-orisinal', 'youtube-id.json')
BOLEH = ('pemerintah', 'lembaga-negara')
CDN = re.compile(r'https://[^\s"\'<>)]+?(?:\.(?:jpe?g|png|webp)(?:\?[^\s"\'<>)]*)?|pbs\.twimg\.com/media/[^\s"\'<>)]+|'
                 r'cdninstagram\.com/[^\s"\'<>)]+|fbcdn\.net/[^\s"\'<>)]+)', re.I)


def akun_resmi():
    out = []
    for baris in open(DAFTAR, encoding='utf-8'):
        if baris.strip() and not baris.startswith('#'):
            p, a, lembaga, jenis, bukti = [x.strip() for x in baris.split('|')]
            out.append({'platform': p, 'akun': a, 'lembaga': lembaga, 'jenis': jenis, 'bukti': bukti})
    return out


def unduh(url, batas=15_000_000):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'id,en;q=0.8'})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read(batas + 1)
    if len(data) > batas:
        raise ValueError('berkas terlalu besar')
    return data


# ── YouTube: RSS kanal, metadata video, dan thumbnail, semuanya tanpa login ──

def yt_kanal_id(akun):
    """ID kanal (UC...) dari isian akun-resmi.txt; hasil penelusuran disimpan di cache."""
    if akun.startswith('channel/UC'):
        return akun.split('/', 1)[1]
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    if akun not in cache:
        jalur = akun if akun.startswith(('@', 'user/', 'c/')) else akun
        m = re.search(r'"externalId":"(UC[\w-]+)"', unduh(f'https://www.youtube.com/{jalur}').decode('utf-8', 'replace'))
        if not m:
            raise ValueError(f'ID kanal YouTube {akun} tidak ditemukan')
        cache[akun] = m.group(1)
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        json.dump(cache, open(CACHE, 'w'))
    return cache[akun]


def yt_feed(kanal_id):
    s = unduh(f'https://www.youtube.com/feeds/videos.xml?channel_id={kanal_id}').decode('utf-8', 'replace')
    out = []
    for e in re.findall(r'<entry>(.*?)</entry>', s, re.S):
        vid = re.search(r'<yt:videoId>(.*?)</yt:videoId>', e).group(1)
        out.append({'judul': html.unescape(re.search(r'<title>(.*?)</title>', e).group(1)),
                    'waktu': datetime.datetime.fromisoformat(re.search(r'<published>(.*?)</published>', e).group(1)),
                    'url': f'https://www.youtube.com/watch?v={vid}', 'vid': vid})
    return out


def yt_video(vid):
    s = unduh(f'https://www.youtube.com/watch?v={vid}').decode('utf-8', 'replace')
    o = json.loads(unduh(f'https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json'))
    kanal = re.search(r'"channelId":"(UC[\w-]+)"', s)
    tgl = re.search(r'"publishDate":"([^"]+)"', s)
    return {'kanal_id': kanal.group(1) if kanal else '', 'tanggal': tgl.group(1) if tgl else '',
            'judul': o.get('title', ''), 'pemilik': o.get('author_name', ''), 'pemilik_url': o.get('author_url', '')}


def id_video(url):
    u = urllib.parse.urlparse(url)
    if u.hostname and u.hostname.endswith('youtu.be'):
        return u.path.strip('/')[:11]
    q = urllib.parse.parse_qs(u.query).get('v')
    return q[0][:11] if q else (u.path.rstrip('/').split('/')[-1][:11] if '/shorts/' in u.path else '')


# ── Platform lain lewat Agent-Reach ──

def agent_reach(*args):
    if not shutil.which('agent-reach'):
        raise RuntimeError('Agent-Reach belum dipasang. Pemilik komputer memasangnya sendiri: lihat references/foto.md.')
    r = subprocess.run(['agent-reach', *args], capture_output=True, text=True, timeout=240)
    try:
        hasil = json.loads(r.stdout)
    except json.JSONDecodeError:
        raise RuntimeError(f'Agent-Reach tidak memberi JSON: {(r.stderr or r.stdout)[-300:]}')
    if not hasil.get('ok'):
        e = hasil.get('error') or {}
        # NEED_LOGIN, PLATFORM_BLOCKED, RATE_LIMITED: berhenti, jangan mencoba jalur lain.
        raise RuntimeError(f"{e.get('code')}: {e.get('message')} ({e.get('hint')})")
    return hasil.get('items', [])


def platform_dari(url):
    host = (urllib.parse.urlparse(url).hostname or '').lower().removeprefix('www.').removeprefix('m.')
    return {'youtube.com': 'youtube', 'youtu.be': 'youtube', 'x.com': 'x', 'twitter.com': 'x',
            'instagram.com': 'instagram', 'facebook.com': 'facebook', 'tiktok.com': 'tiktok'}.get(host, '')


def akun_dari(url):
    """Nama akun yang tertulis di alamat unggahan (X, Facebook, TikTok). Instagram tidak menuliskannya."""
    p = platform_dari(url)
    seg = [s for s in urllib.parse.urlparse(url).path.split('/') if s]
    if p == 'x' and len(seg) >= 3 and seg[1] == 'status':
        return seg[0]
    if p == 'tiktok' and seg and seg[0].startswith('@'):
        return seg[0][1:]
    if p == 'facebook' and seg and seg[0] not in ('photo', 'photo.php', 'watch', 'share', 'story.php', 'reel'):
        return seg[0]
    return ''


def cari_resmi(platform, akun='', kanal_id=''):
    for a in akun_resmi():
        if a['platform'] != platform:
            continue
        if platform == 'youtube' and kanal_id:
            try:
                if yt_kanal_id(a['akun']) == kanal_id:
                    return a
            except Exception:  # satu kanal gagal ditelusuri tidak menggagalkan pencarian
                continue
        elif akun and a['akun'].lower().lstrip('@') == akun.lower().lstrip('@'):
            return a
    return None


def gerbang(resmi, izin):
    """Dasar pemakaian foto, atau alasan penolakan."""
    if resmi and resmi['jenis'] in BOLEH:
        return 'resmi', ''
    if izin:
        if not os.path.exists(izin):
            return '', f'berkas bukti izin {izin} tidak ada'
        return 'izin', ''
    if resmi:
        return '', (f'{resmi["lembaga"]} berjenis {resmi["jenis"]}: fotonya butuh izin tertulis. '
                    'Minta izin dengan templat di references/foto.md, simpan buktinya, lalu ulangi dengan --izin.')
    return '', ('pengunggah bukan akun resmi di akun-resmi.txt. Foto unggahan orang lain hanya boleh dipakai '
                'dengan izin tertulis pengunggahnya (--izin).')


def gambar_dari(item):
    """Alamat gambar pertama di hasil Agent-Reach (data mentah atau teks markdown)."""
    teks = json.dumps(item.get('raw', {}), ensure_ascii=False) + ' ' + (item.get('text') or '')
    for u in CDN.findall(teks.replace('\\/', '/')):
        if not re.search(r'(profile|avatar|emoji|static|logo)', u, re.I):
            return u
    return ''


def jenis_gambar(data):
    if data[:3] == b'\xff\xd8\xff':
        return 'jpg'
    if data[:8] == b'\x89PNG\r\n\x1a\n':
        return 'png'
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        return 'webp'
    return ''


def ukuran_gambar(data):
    """Lebar dan tinggi gambar JPG, PNG, atau WebP dari header berkasnya."""
    import struct
    if data[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', data[16:24])
    if data[:4] == b'RIFF' and data[12:16] == b'VP8X':
        return 1 + int.from_bytes(data[24:27], 'little'), 1 + int.from_bytes(data[27:30], 'little')
    if data[:4] == b'RIFF' and data[12:16] == b'VP8 ':
        w, h = struct.unpack('<HH', data[26:30])
        return w & 0x3FFF, h & 0x3FFF
    i = 2
    while data[:2] == b'\xff\xd8' and i + 9 <= len(data):
        penanda, panjang = data[i + 1], struct.unpack('>H', data[i + 2:i + 4])[0]
        if penanda in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack('>HH', data[i + 5:i + 9])
            return w, h
        i += 2 + panjang
    return 0, 0


# Kredit foto milik media lain atau kantor berita di halaman instansi: foto itu bukan karya instansinya.
KREDIT_MEDIA = re.compile(r'(?i)\b(foto|dok|sumber)\s*[:.]\s*(antara|kompas|detik|tribun|tempo|liputan6|okezone|'
                          r'cnn|cnbc|reuters|ap photo|afp|getty|shutterstock|istock)|\bantara\s+foto\b')


# Keterangan foto yang hanya berisi nama media, mis. Tribratanews: <div class="article-featured-caption"><span>antara</span>.
MEDIA_KETERANGAN = re.compile(r'(?i)\b(antara(?!\s+lain)|metro\s?tv|kompas|detik|tribun|tempo|liputan6|okezone|cnn|cnbc|'
                              r'reuters|afp|getty|shutterstock|istock|kumparan|suara(?!nya)[a-z]{3,}|tvone|inews|sindo|'
                              r'jpnn|republika|viva|beritasatu|idn\s?times)\b')


def kredit_media(halaman):
    """True bila halaman menyebut foto milik media lain, di teks atau di elemen keterangan foto."""
    teks = re.sub(r'<[^>]+>', ' ', re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', halaman))
    keterangan = re.findall(r'(?is)<[^>]*class="[^"]*caption[^"]*"[^>]*>(.*?)</(?:div|p)>', halaman)
    keterangan += re.findall(r'(?is)<figcaption[^>]*>(.*?)</figcaption>', halaman)
    return bool(KREDIT_MEDIA.search(teks)) or any(MEDIA_KETERANGAN.search(re.sub(r'<[^>]+>', ' ', k)) for k in keterangan)


def foto_situs(url):
    """Foto utama halaman siaran pers situs .go.id: og:image, lalu gambar isi pertama yang bukan logo."""
    halaman = unduh(url).decode('utf-8', 'replace')
    judul = re.search(r'<title[^>]*>(.*?)</title>', halaman, re.S)
    calon = re.findall(r'<meta[^>]+(?:og:image|twitter:image)"[^>]+content="([^"]+)"', halaman)
    calon += re.findall(r'<img[^>]+src="([^"]+)"', halaman)
    if kredit_media(halaman):
        raise PermissionError('keterangan foto di halaman ini menyebut media lain atau kantor berita; jangan dipakai')
    for c in calon:
        c = urllib.parse.urljoin(url, html.unescape(c))
        if re.search(r'(?i)(logo|icon|favicon|avatar|sprite|banner|\.svg)', c):
            continue
        try:
            data = unduh(c)
        except Exception:  # calon berikutnya
            continue
        if jenis_gambar(data) and ukuran_gambar(data)[0] >= 600:
            return data, c, html.unescape(judul.group(1)).strip() if judul else ''
    raise ValueError('tidak ada foto berukuran layak (lebar minimal 600 piksel) di halaman itu')


def simpan_foto(data, nama, folder, asal):
    ext = jenis_gambar(data)
    if not ext:
        raise ValueError('berkas yang diunduh bukan gambar JPG, PNG, atau WebP')
    os.makedirs(os.path.join(folder, 'foto'), exist_ok=True)
    path = os.path.join(folder, 'foto', f'{nama}.{ext}')
    with open(path, 'wb') as f:
        f.write(data)
    with open(path + '.asal.json', 'w', encoding='utf-8') as f:
        json.dump(asal, f, ensure_ascii=False, indent=1)
    return path


BULAN = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober',
         'November', 'Desember']


def tanggal_id(iso):
    try:
        d = datetime.datetime.fromisoformat(iso).astimezone(WITA)
        return f'{d.day} {BULAN[d.month - 1]} {d.year}'
    except (TypeError, ValueError):
        return ''


def foto(url, nama, folder, izin='', berkas='', akun=''):
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', nama):
        raise ValueError('nama berkas: huruf kecil, angka, dan tanda hubung')
    p = platform_dari(url)
    host = (urllib.parse.urlparse(url).hostname or '').lower()
    if not p and host.endswith('.go.id') and url.startswith('https://'):
        p = 'situs'
    if not p:
        raise ValueError('alamat harus unggahan YouTube, X, Instagram, Facebook, TikTok, atau halaman situs .go.id')
    info = {'judul': '', 'tanggal': '', 'pemilik': ''}
    if p == 'situs':
        # Karya instansi pemerintah dan lembaga negara di situsnya sendiri (Pasal 43 huruf b).
        data_situs, sumber_situs, info['judul'] = foto_situs(url)
        lembaga_situs = next((a['lembaga'] for a in akun_resmi() if urllib.parse.urlparse(a['bukti']).hostname == host), host)
        resmi = {'akun': host, 'lembaga': lembaga_situs, 'jenis': 'pemerintah'}
    elif p == 'youtube':
        vid = id_video(url)
        if not re.fullmatch(r'[\w-]{11}', vid):
            raise ValueError('ID video YouTube tidak dikenali')
        info = yt_video(vid)
        resmi = cari_resmi('youtube', kanal_id=info['kanal_id'])
    else:
        akun = akun or akun_dari(url)
        item = None
        if not berkas:
            item = (agent_reach('read', url) or [{}])[0]
            akun = akun or (item.get('author') or '')
            info.update(judul=(item.get('text') or item.get('title') or '')[:200], tanggal=item.get('published_at') or '')
        if not akun:
            raise ValueError('akun pengunggah tidak diketahui; isi --akun setelah memeriksa unggahannya')
        resmi = cari_resmi(p, akun=akun)
        teks = (info['judul'] or '').lower()
        if re.search(r'©|hak cipta|dilarang (mengambil|menggunakan|mengutip)|all rights reserved', teks):
            raise ValueError('unggahan menyatakan isinya dilindungi; jangan dipakai')
    dasar, alasan = gerbang(resmi, izin)
    if not dasar:
        raise PermissionError(alasan)
    if berkas:
        data, sumber = open(berkas, 'rb').read(), berkas
    elif p == 'situs':
        data, sumber = data_situs, sumber_situs
    elif p == 'youtube':
        data, sumber = b'', ''
        for mutu in ('maxresdefault', 'hqdefault'):
            try:
                data, sumber = unduh(f'https://i.ytimg.com/vi/{vid}/{mutu}.jpg'), f'https://i.ytimg.com/vi/{vid}/{mutu}.jpg'
                break
            except urllib.error.HTTPError:
                continue
    else:
        sumber = gambar_dari(item)
        if not sumber:
            raise ValueError('gambar tidak ditemukan di unggahan; unduh manual lalu ulangi dengan --berkas dan --akun')
        data = unduh(sumber)
    asal = {'platform': p, 'url_unggahan': url, 'akun': (resmi or {}).get('akun') or akun,
            'lembaga': (resmi or {}).get('lembaga', ''), 'jenis': (resmi or {}).get('jenis', ''), 'dasar': dasar,
            'bukti_izin': izin, 'url_gambar': sumber, 'judul_unggahan': info['judul'],
            'tanggal_unggah': info['tanggal'], 'diambil': datetime.datetime.now(WITA).isoformat(timespec='minutes')}
    path = simpan_foto(data, nama, folder, asal)
    nama_platform = {'youtube': 'YouTube', 'x': 'X', 'instagram': 'Instagram', 'facebook': 'Facebook', 'tiktok': 'TikTok',
                     'situs': 'situs'}[p]
    lembaga = asal['lembaga'] or asal['akun']
    print(path)
    print(f'dasar pemakaian: {dasar} ({lembaga})')
    if p == 'situs':
        print(f'saran caption: Foto arsip. <isi foto>, dari siaran pers {lembaga} "{info["judul"][:90]}".')
        print(f'saran kredit: Dok. {lembaga}')
        print('Lihat dulu fotonya, lalu tulis caption yang menjelaskan isi gambar sebenarnya.')
        return
    if p == 'youtube':
        print('Thumbnail YouTube resmi sering berupa kartu judul bergrafis. Jangan jadikan foto utama bila begitu;')
        print('pakai foto dari halaman siaran pers (.go.id) atau unggahan Instagram/X akun resmi.')
        print(f'saran caption: Foto arsip. Tangkapan layar video "{info["judul"]}" di kanal YouTube {info["pemilik"]}, '
              f'{tanggal_id(info["tanggal"])}.')
    else:
        print(f'saran caption: Foto arsip. Unggahan {nama_platform} {lembaga}, {tanggal_id(info["tanggal"]) or "<tanggal unggah>"}.')
    print(f'saran kredit: Dok. {nama_platform} {lembaga}' + (f' (@{asal["akun"]})' if p != 'youtube' else ''))
    print('Lihat dulu fotonya, lalu tulis caption yang menjelaskan isi gambar sebenarnya.')


def terbaru(jam, lembaga=''):
    batas = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=jam)
    baris, gagal = [], []
    for a in akun_resmi():
        if lembaga and lembaga.lower() not in a['lembaga'].lower():
            continue
        try:
            if a['platform'] == 'youtube':
                for v in yt_feed(yt_kanal_id(a['akun'])):
                    if v['waktu'] >= batas:
                        baris.append((v['waktu'], a, 'YouTube', v['judul'], v['url']))
            elif lembaga and a['platform'] in ('x', 'instagram') and shutil.which('agent-reach'):
                # Unggahan X dan Instagram hanya untuk lembaga yang diminta, agar tidak membanjiri platform.
                aksi = ['twitter', 'tweets'] if a['platform'] == 'x' else ['instagram', 'posts']
                for it in agent_reach(*aksi, a['akun'], '--limit', '5'):
                    try:
                        w = datetime.datetime.fromisoformat((it.get('published_at') or '').replace('Z', '+00:00'))
                    except ValueError:
                        continue
                    if w.tzinfo and w >= batas:
                        baris.append((w, a, a['platform'].upper() if a['platform'] == 'x' else 'Instagram',
                                      (it.get('text') or it.get('title') or '')[:120], it.get('url') or ''))
        except Exception as e:  # satu akun gagal tidak menghentikan yang lain
            gagal.append(f"{a['lembaga']} {a['platform']} ({type(e).__name__})")
    for w, a, p, judul, url in sorted(baris, key=lambda x: x[0], reverse=True):
        print(f"{w.astimezone(WITA).strftime('%d/%m %H.%M')} | {a['lembaga']} | {p} | {judul} | {url}")
    print(f'\n{len(baris)} unggahan dalam {jam:g} jam terakhir.')
    if not shutil.which('agent-reach'):
        print('Hanya YouTube: Agent-Reach belum dipasang, jadi X dan Instagram tidak ikut dipantau.')
    if gagal:
        print('Gagal: ' + ', '.join(gagal), file=sys.stderr)


def cari(kata, platform, batas):
    resmi = {(a['platform'], a['akun'].lower().lstrip('@')) for a in akun_resmi()}
    if shutil.which('agent-reach'):
        kanal = {'x': 'twitter', 'youtube': 'youtube', 'facebook': 'facebook'}[platform]
        for it in agent_reach(kanal, 'search', kata, '--limit', str(batas)):
            tanda = 'RESMI' if (platform, (it.get('author') or '').lower().lstrip('@')) in resmi else '     '
            print(f"{tanda} | {it.get('published_at') or '-'} | {it.get('author') or '-'} | "
                  f"{(it.get('title') or it.get('text') or '')[:110]} | {it.get('url') or ''}")
        print('\nRESMI = akun di akun-resmi.txt. Unggahan akun lain hanya petunjuk topik, bukan sumber fakta.')
        return
    kata_kecil = kata.lower().split()
    print('Agent-Reach belum dipasang: mencari di judul video kanal YouTube resmi (30 hari terakhir).\n')
    batas_waktu = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=30)
    for a in akun_resmi():
        if a['platform'] != 'youtube':
            continue
        try:
            for v in yt_feed(yt_kanal_id(a['akun'])):
                if v['waktu'] >= batas_waktu and all(k in v['judul'].lower() for k in kata_kecil):
                    print(f"RESMI | {v['waktu'].astimezone(WITA).strftime('%d/%m')} | {a['lembaga']} | {v['judul']} | {v['url']}")
        except Exception as e:  # kanal yang gagal dilewati
            print(f"(lewati {a['lembaga']}: {type(e).__name__})", file=sys.stderr)


def uji():
    daftar = akun_resmi()
    assert daftar and all(a['jenis'] in ('pemerintah', 'lembaga-negara', 'lembaga') for a in daftar), 'jenis tidak dikenal'
    assert all(a['bukti'].startswith('https://') for a in daftar)
    assert platform_dari('https://youtu.be/2E8m9LJwqgA') == 'youtube' and id_video('https://youtu.be/2E8m9LJwqgA') == '2E8m9LJwqgA'
    assert id_video('https://www.youtube.com/watch?v=2E8m9LJwqgA&t=3') == '2E8m9LJwqgA'
    assert akun_dari('https://x.com/ktsulsel/status/123') == 'ktsulsel'
    assert akun_dari('https://www.tiktok.com/@sulselprov/video/1') == 'sulselprov'
    assert akun_dari('https://www.instagram.com/p/ABC/') == ''
    assert cari_resmi('x', akun='KTSULSEL')['lembaga'] == 'Kejati Sulsel'
    assert gerbang(cari_resmi('instagram', akun='kejati_sulsel'), '')[0] == 'resmi'
    assert gerbang(cari_resmi('instagram', akun='psm_makassar'), '')[0] == ''      # lembaga: butuh izin
    assert gerbang(None, '')[0] == ''                                               # akun pribadi: ditolak
    assert gerbang(None, DAFTAR)[0] == 'izin'                                       # ada bukti izin
    item = {'raw': {'media': [{'url': 'https://pbs.twimg.com/profile_images/a.jpg'},
                              {'url': 'https://pbs.twimg.com/media/Gx1.jpg?format=jpg'}]}, 'text': ''}
    assert gambar_dari(item) == 'https://pbs.twimg.com/media/Gx1.jpg?format=jpg', gambar_dari(item)
    assert jenis_gambar(b'\xff\xd8\xff\xe0') == 'jpg' and jenis_gambar(b'<html>') == ''
    import struct
    png = b'\x89PNG\r\n\x1a\n' + b'\x00\x00\x00\rIHDR' + struct.pack('>II', 1200, 630)
    assert ukuran_gambar(png) == (1200, 630)
    jpg = b'\xff\xd8' + b'\xff\xe0' + struct.pack('>H', 4) + b'ab' + b'\xff\xc0' + struct.pack('>HBHH', 17, 8, 720, 1280)
    assert ukuran_gambar(jpg) == (1280, 720), ukuran_gambar(jpg)
    assert KREDIT_MEDIA.search('Foto: ANTARA/Arnas Padda') and KREDIT_MEDIA.search('ANTARA FOTO/Hafidz Mubarak')
    assert not KREDIT_MEDIA.search('Foto: Humas Pemprov Sulsel') and not KREDIT_MEDIA.search('sumber antara lain APBD')
    for buruk in ('<div class="article-featured-caption"> <span>antara</span> </div>', '<figcaption>Sumber:suarakendari</figcaption>',
                  '<div class="article-featured-caption"><span>metrotv</span></div>'):
        assert kredit_media(buruk), buruk
    for baik in ('<figcaption>Foto: Humas Polda Sultra</figcaption>', '<div class="article-featured-caption"> <span>-</span> </div>',
                 '<figcaption>Gubernur bertemu tokoh adat, antara lain Lembaga Adat Tolaki, dan menyampaikan suaranya</figcaption>'):
        assert not kredit_media(baik), baik
    print('uji lolos')


def main():
    arg = sys.argv[1:]

    def nilai(nama, bawaan=''):
        return arg[arg.index(nama) + 1] if nama in arg else bawaan
    posisi = [a for i, a in enumerate(arg) if not a.startswith('--') and (i == 0 or not arg[i - 1].startswith('--'))]
    perintah = posisi[0] if posisi else ''
    try:
        if '--uji' in arg:
            uji()
        elif perintah == 'akun':
            for a in akun_resmi():
                if nilai('--lembaga').lower() in a['lembaga'].lower():
                    print(f"{a['lembaga']} | {a['platform']} | {a['akun']} | {a['jenis']}")
        elif perintah == 'terbaru':
            terbaru(float(nilai('--jam', 72)), nilai('--lembaga'))
        elif perintah == 'cari' and len(posisi) >= 2:
            cari(posisi[1], nilai('--platform', 'x'), int(nilai('--batas', 10)))
        elif perintah == 'foto' and len(posisi) >= 3:
            foto(posisi[1], posisi[2], nilai('--folder', '.'), nilai('--izin'), nilai('--berkas'), nilai('--akun'))
        else:
            sys.exit(__doc__)
    except (PermissionError, ValueError, RuntimeError, OSError) as e:
        sys.exit(f'berhenti: {e}')


if __name__ == '__main__':
    main()
