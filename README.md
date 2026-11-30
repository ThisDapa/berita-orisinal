# berita-orisinal

Agent skill untuk menulis berita berbahasa Indonesia yang **orisinal dari sumber primer**: rilis resmi
instansi, dokumen, dan data terbuka (BMKG, BPS, Bank Indonesia), ditambah nilai sendiri seperti hitung
ulang angka, perbandingan, atau penjelasan bagi warga. Setiap naskah diperiksa otomatis supaya tidak mirip
tulisan media lain, sesuai kebijakan Google untuk penayang (AdSense) dan Kode Etik Jurnalistik.

## Pasang

```bash
npx skills add ThisDapa/berita-orisinal --skill berita-orisinal
```

Bisa dipakai di Claude Code, Codex, Cursor, dan agen lain yang didukung CLI `skills`
([skills.sh](https://skills.sh)).

## Isi

| Berkas | Fungsi |
| --- | --- |
| `skills/berita-orisinal/SKILL.md` | Alur kerja: cari topik, ambil fakta dari sumber primer, tambah nilai, tulis, periksa |
| `scripts/teks.py` | Ambil teks paragraf dari halaman HTML sumber |
| `scripts/cek_naskah.mjs` | Periksa kolom wajib, tautan, gaya redaksi, dan kredit foto |
| `scripts/cek_kemiripan.py` | Bandingkan naskah dengan setiap teks sumber; gagal bila trigram sama lebih dari 15 persen atau ada kalimat terangkat |
| `references/sumber-primer.md` | Daftar sumber primer di Indonesia |
| `references/format-naskah.md` | Format JSON naskah |

## Contoh

```bash
node skills/berita-orisinal/scripts/cek_naskah.mjs naskah.json
python3 -I skills/berita-orisinal/scripts/cek_kemiripan.py naskah.json sumber/*.txt
```

Butuh Node.js 18 atau lebih baru dan Python 3.

## Lisensi

MIT. Lihat `LICENSE`.
