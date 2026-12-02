# Sumber primer (fokus Indonesia, contoh Sulawesi Selatan)

Daftar awal. Selalu buka halamannya sendiri dan pastikan isinya memang memuat fakta yang dikutip.
Tambahkan sumber baru yang terbukti berguna.

## Data terbuka (bahan analisis paling kuat)

| Topik | Sumber | Catatan |
| --- | --- | --- |
| Gempa | `https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json`, `gempadirasakan.json`, `autogempa.json` | 15 kejadian terbaru; waktu dalam WIB; koordinat bisa dipakai menghitung jarak |
| Skala intensitas | `https://www.bmkg.go.id/gempabumi/skala-mmi` | Penjelasan skala MMI resmi |
| Cuaca | `https://data.bmkg.go.id/prakiraan-cuaca/` | Prakiraan per wilayah |
| Statistik daerah | `https://sulsel.bps.go.id`, `https://makassarkota.bps.go.id`, `https://www.bps.go.id` | Berita Resmi Statistik (inflasi, kemiskinan, pengangguran, ekspor-impor) terbit terjadwal |
| Moneter | `https://www.bi.go.id` | BI Rate, statistik |
| Harga pangan | Panel Harga Badan Pangan Nasional, PIHPS Bank Indonesia | Harga per provinsi dan kota |

## Instansi dan dokumen

| Topik | Sumber |
| --- | --- |
| Pemprov Sulsel | `https://sulselprov.go.id` (berita, siaran pers), JDIH Sulsel untuk Pergub. Isi berita dimuat JavaScript; teksnya bisa diambil dari `https://sulselprov.go.id/berita/<slug>/__data.json` |
| Pemkot Makassar | `https://makassarkota.go.id` (berita resmi), JDIH Makassar untuk Perwali |
| Provinsi lain di Sulawesi | `berita.gorontaloprov.go.id`, situs resmi Pemprov Sulut, Sulteng, Sulbar, Sultra |
| Kepolisian | `https://tribratanews.polri.go.id` dan subdomain Polda (rilis resmi) |
| Pengadilan | SIPP pengadilan negeri (mis. `sipp.pn-makassar.go.id`), Direktori Putusan Mahkamah Agung |
| Kejaksaan | situs Kejati Sulsel dan Kejaksaan Agung (siaran pers) |
| DPR / MPR | `https://www.dpr.go.id`, `https://www.mpr.go.id` |
| Kementerian | situs resmi kementerian terkait (siaran pers, regulasi) |
| Pengadaan | LPSE dan SiRUP (paket dan nilai pengadaan pemerintah daerah) |
| Kampus | laman resmi universitas (Unhas, UNM, dll.) untuk kabar tentang kampus itu sendiri |
| Sepak bola | `https://ileague.id` (operator liga): klasemen `/table/index/BRI_SUPER_LEAGUE_2026-27`, halaman klub berisi hasil dan jadwal, laporan pertandingan |
| Lelang negara | `https://lelang.go.id` dan halaman lelang instansi (KPK, Kejaksaan, DJKN) |

## Cara cepat menemukan rilis resmi sebuah topik

```bash
python3 -I scripts/rss.py --primer "kata kunci"                      # semua go.id
python3 -I scripts/rss.py --primer "kata kunci" --domain polri.go.id
```

Hasilnya judul, lembaga, dan domain halaman resmi dari tujuh hari terakhir (`--hari` untuk mengubahnya). Buka
domain itu dan cari judulnya. Pakai kata kunci yang khas (nama orang, nama program, nomor perkara), bukan kata
umum, karena kata umum memunculkan halaman yang tidak berkaitan.

## Domain resmi yang teruji bisa diambil skrip (2 Desember 2026)

| Lembaga | Domain |
| --- | --- |
| Kejati Sulsel | `https://kejati-sulawesiselatan.kejaksaan.go.id` (berita terbaru di beranda) |
| Polri | `https://tribratanews.polri.go.id`, `https://portal.divhumas.polri.go.id` |
| KPK | `https://www.kpk.go.id/id/ruang-informasi/berita` |
| MPR | `https://www.mpr.go.id/berita` |
| Bank Indonesia | `https://www.bi.go.id/id/publikasi/ruang-media/news-release/default.aspx` |
| LPS | `https://lps.go.id` |
| BMKG | `https://data.bmkg.go.id` (JSON), `https://www.bmkg.go.id` |
| Pemprov Sulsel | `https://sulselprov.go.id/berita/<slug>` (ambil.py mengurus JavaScript-nya), `https://ppid.sulselprov.go.id` |
| KPU Sulsel | `https://sulsel.kpu.go.id` |
| Basarnas | `https://www.basarnas.go.id` |
| BKN, Kemenkes, BPK | `https://www.bkn.go.id`, `https://www.kemkes.go.id`, `https://www.bpk.go.id` |
| Unhas | `https://www.unhas.ac.id` |
| Kanal informasi pemerintah | `https://indonesiabaik.id`, `https://infopublik.id` |
| Liga sepak bola | `https://ileague.id` |
| Lelang negara | `https://lelang.go.id` |

Tidak bisa diambil skrip (Cloudflare, verifikasi bot, atau isi dimuat JavaScript): `makassarkota.go.id`,
`sipp.pn-makassar.go.id`, `dpr.go.id`, `mkri.id`, `presidenri.go.id`, `kejaksaan.go.id`, dan halaman rilis
`bps.go.id`. Jangan mencoba menembusnya. Cari rilis yang sama lewat `--primer`, kanal media sosial resmi
instansinya, atau lewati topiknya.

## Kanal resmi di media sosial

Akun media sosial resmi lembaga sah sebagai sumber primer untuk pernyataan dan foto lembaga itu sendiri.
Daftarnya di `references/akun-resmi.txt`: hanya akun yang ditautkan dari situs resmi lembaganya dan masih
berfungsi (contoh yang dibuang: tautan YouTube InfoPublik yang sudah 404, sedangkan nama mirip `@InfoPublik`
ternyata milik pihak lain). Pantau dengan `sosmed.py terbaru`, cari dengan `sosmed.py cari`, ambil foto dengan
`sosmed.py foto`. Kutip isi unggahan persis dan tautkan unggahannya. Video konferensi pers di kanal resmi juga
sah; catat menit kutipan di catatan fakta.

## Hanya untuk menemukan topik dan verifikasi (tidak pernah dikutip atau ditautkan)

- `scripts/rss.py` membaca RSS 20 portal di `rss-portal.txt` dan mengelompokkan judul menurut peristiwa.
  Jumlah portal yang memberitakan menunjukkan seberapa panas topiknya. Tambahkan `--google "kata kunci"` untuk
  Google News.
- Laporan portal boleh dibaca untuk memastikan peristiwanya nyata (minimal dua media berbeda) dan untuk
  menemukan dokumen atau kanal resmi yang menjadi sumbernya. Teks portal yang dibaca disimpan dan diikutkan ke
  `cek_kemiripan.py`, tetapi tidak diikutkan ke `cek_fakta.py` dan tidak ditautkan di naskah.
- ANTARA melarang pengambilan otomatis oleh AI tanpa izin tertulis. Jangan mengambil halamannya.

## Kapan topik dilewati

- Tidak ada satu pun sumber primer yang bisa dibuka (misalnya kejadian kriminal yang hanya diberitakan portal,
  dengan kutipan polisi hasil wawancara wartawan media itu). Catat sebagai tugas wartawan: siapa yang perlu
  dikonfirmasi (Humas Polrestabes Makassar, Humas Pemkot, dan seterusnya).
- Fakta pentingnya hanya ada di laporan media lain. Fakta seperti itu tidak boleh disamarkan menjadi fakta
  kita sendiri. UU Hak Cipta Pasal 43 huruf c hanya membolehkan pengambilan berita aktual dari media lain bila
  sumbernya disebutkan lengkap, dan aturan redaksi ini tidak menautkan media lain. Jadi faktanya dibuang atau
  topiknya dilewati.
- Sumber primernya hanya bisa diparafrasekan tanpa nilai tambah (rilis seremonial). Lebih baik tidak ditulis.
