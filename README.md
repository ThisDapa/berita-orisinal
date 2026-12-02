# berita-orisinal

Agent skill untuk menulis berita berbahasa Indonesia yang **orisinal dari sumber primer**: rilis resmi
instansi, dokumen, dan data terbuka (BMKG, BPS, Bank Indonesia). Setiap naskah diberi nilai tambah sendiri,
ditulis dengan bahasa newsroom yang natural, lalu diperiksa otomatis:

- **cek fakta**: setiap angka, kutipan, tanggal, dan tautan dicocokkan dengan teks sumber yang diunduh;
- **cek kemiripan**: naskah tidak boleh mirip teks sumber atau portal lain;
- **cek gaya**: tanpa titik koma, em dash, huruf tebal berlabel, frasa klise, dan koma berlebihan;
- **cek ragam blok**: subjudul, daftar, kutipan, gambar, embed, dan Baca Juga agar berita tidak monoton.

Sesuai kebijakan Google untuk penayang (AdSense), UU Hak Cipta Pasal 43, dan Kode Etik Jurnalistik.

## Pasang

```bash
npx skills add ThisDapa/berita-orisinal --skill berita-orisinal
```

Bisa dipakai di Claude Code, Codex, Cursor, dan agen lain yang didukung CLI `skills`
([skills.sh](https://skills.sh)).

## Isi

| Berkas | Fungsi |
| --- | --- |
| `skills/berita-orisinal/SKILL.md` | Alur kerja: cari topik, pastikan nyata, ambil fakta, tambah nilai, tulis, cek |
| `scripts/rss.py` | Topik panas dari RSS 20 portal per peristiwa; `--arsip` menandai topik yang sudah tayang; `--primer` mencari rilis resmi di domain go.id |
| `scripts/sosmed.py` | Media sosial akun resmi: unggahan terbaru, pencarian (YouTube tanpa login; X, Instagram, Facebook lewat Agent-Reach), dan foto dengan gerbang lisensi |
| `scripts/ambil.py` | Unduh sumber dan simpan teksnya (termasuk situs JavaScript dan JSON), awalan `portal-` untuk portal berita |
| `scripts/teks.py` | Ambil teks paragraf dari berkas HTML yang sudah ada di disk |
| `scripts/cek_naskah.mjs` + `scripts/gaya.mjs` | Kolom wajib, tautan, dan aturan gaya bahasa |
| `scripts/cek_kemiripan.py` | Kemiripan trigram dan kalimat terangkat terhadap setiap teks yang dibaca |
| `scripts/cek_fakta.py` | Angka, kutipan dan narasumbernya, tanggal, nama hari, dan tautan terhadap sumber primer dan hitungan |
| `scripts/stempel.mjs`, `scripts/stempel.py` | Catatan lolos pemeriksaan berbasis sidik isi naskah |
| `references/gaya-bahasa.md` | Panduan gaya bahasa redaksi berbahasa Indonesia |
| `references/blok.md` | Fungsi tiap blok (subjudul, daftar, kutipan, gambar, embed, Baca Juga) dan pola susunan per jenis berita |
| `references/foto.md` | Sumber foto yang sah, termasuk akun resmi di media sosial dan izin pengunggah |
| `references/rss-portal.txt` | Daftar RSS 20 portal yang sudah diuji |
| `references/akun-resmi.txt` | Akun media sosial resmi yang ditautkan dari situs lembaganya, beserta jenisnya untuk gerbang lisensi foto |
| `references/media-lain.txt` | Domain portal berita yang tidak boleh ditautkan atau dijadikan sumber fakta |
| `PROMPT.md` | Prompt siap pakai, termasuk berita panas harian minimal 8 berita |
| `contoh/` | Naskah contoh yang lolos ketiga pemeriksa, beserta teks sumber dan hitungannya |
| `uji.sh` | Uji mandiri semua skrip dan contoh naskah, tanpa jaringan |
| `references/sumber-primer.md` | Daftar sumber primer di Indonesia |
| `references/format-naskah.md` | Format JSON naskah |

## Contoh

```bash
python3 -I skills/berita-orisinal/scripts/rss.py --teratas 20
python3 -I skills/berita-orisinal/scripts/rss.py --primer "bibit nanas"
python3 -I skills/berita-orisinal/scripts/ambil.py https://instansi.go.id/berita/x rilis-x --folder kerja
node skills/berita-orisinal/scripts/cek_naskah.mjs naskah.json
python3 -I skills/berita-orisinal/scripts/cek_kemiripan.py naskah.json src/*.txt
python3 -I skills/berita-orisinal/scripts/cek_fakta.py naskah.json src/rilis.txt hitungan.txt
./uji.sh
```

Butuh Node.js 18 atau lebih baru dan Python 3. Tidak ada dependensi tambahan.

## Lisensi

MIT. Lihat `LICENSE`.
