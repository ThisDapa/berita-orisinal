---
name: berita-orisinal
description: Menulis berita berbahasa Indonesia yang orisinal dari sumber primer (rilis dan dokumen instansi, data terbuka BMKG, BPS, BI, serta media sosial akun resmi di YouTube, Instagram, X, dan Facebook), lengkap dengan foto resmi yang sah dipakai, dengan bahasa newsroom yang natural, cek fakta otomatis terhadap teks sumber, dan pemeriksaan kemiripan agar tidak menjadi tulisan ulang media lain. Pakai saat diminta mencari berita panas (termasuk lewat media sosial), mencari foto berita, menulis atau menambah berita untuk portal berita, mengisi kuota berita harian, atau membuat konten berita yang harus memenuhi kebijakan Google AdSense, walaupun permintaannya tidak menyebut "orisinal".
---

# Berita Orisinal dari Sumber Primer

Skill ini menghasilkan berita yang benar-benar milik redaksi: fakta diambil langsung dari sumber pertama,
ditulis dengan struktur dan kalimat sendiri dalam bahasa Indonesia yang natural, diberi nilai tambah, lalu
diperiksa faktanya secara otomatis. Hasilnya berupa file JSON yang siap dimasukkan ke CMS redaksi.

## Mengapa begini (baca dulu)

Kebijakan Google untuk penayang melarang iklan di halaman berisi konten salinan tanpa nilai tambah, dan
menyebut menyalin konten situs lain lalu mengubahnya sedikit sebagai scraping. UU Hak Cipta (UU 28/2014)
Pasal 43 huruf c hanya membolehkan pengambilan berita aktual dari media lain bila sumbernya disebutkan
lengkap. Jadi ada dua jalan yang sah: mengutip media lain secara terbuka, atau tidak memakai bahan media lain
sama sekali. Skill ini memakai jalan kedua:

- **Fakta datang dari sumber primer**, sehingga naskah tidak perlu menautkan portal lain.
- **Portal lain hanya untuk menemukan topik dan memastikan peristiwanya nyata.** Fakta yang hanya ada di
  laporan media lain dibuang atau topiknya dilewati, tidak pernah disamarkan menjadi fakta sendiri.
- **Setiap berita punya nilai tambah** (bagian 4).
- **Tidak ada fakta tanpa bukti.** Setiap angka, kutipan, tanggal, dan tautan diperiksa `cek_fakta.py`
  terhadap teks sumber yang benar-benar diunduh.
- **Tidak ada liputan palsu.** Naskah tidak mengaku hadir di lokasi atau mewawancarai bila itu tidak terjadi.

## 1. Temukan topik panas

```bash
python3 -I scripts/rss.py --jam 24 --teratas 30 --arsip https://situs-anda/sitemap.xml
python3 -I scripts/rss.py --sulsel
python3 -I scripts/rss.py --google "Makassar"
python3 -I scripts/rss.py --primer "kata kunci khas" [--domain polri.go.id]
```

`rss.py` membaca RSS 20 portal (`references/rss-portal.txt`, ganti sesuai wilayah Anda), membuang judul yang
bukan peristiwa, dan mengelompokkan judul menurut peristiwa. "[n portal]" menunjukkan berapa media berbeda yang
memberitakannya. `--arsip` menandai topik yang sudah pernah tayang di situs Anda. Untuk setiap kandidat
tanyakan: sumber primer apa yang bisa saya buka sendiri? `--primer` mencari halaman instansi resmi tentang
topik itu lewat Google News yang dibatasi ke domain go.id (atau domain lain lewat `--domain`). Domain yang teruji
ada di `references/sumber-primer.md`. Kalau tidak ada sumber primer, lewati topiknya.

Kualitas di atas kuota. Jangan mengisi target jumlah dengan parafrase, fakta karangan, atau satu peristiwa
yang dipecah menjadi beberapa berita tipis.

## 1b. Pantau media sosial akun resmi

Banyak berita panas pertama muncul di kanal resmi lembaga: konferensi pers di YouTube, unggahan Instagram
humas, utas X. `references/akun-resmi.txt` mendaftar akun yang ditautkan dari situs resmi lembaganya (contoh
untuk Sulawesi Selatan dan lembaga nasional; tambahkan akun wilayah Anda dengan cara yang sama).

```bash
python3 -I scripts/sosmed.py terbaru --jam 48                      # video terbaru semua kanal YouTube resmi (RSS)
python3 -I scripts/sosmed.py terbaru --jam 48 --lembaga "Kejati"   # ditambah X dan Instagram lembaga itu
python3 -I scripts/sosmed.py cari "kata kunci" --platform x        # pencarian media sosial
```

Tanpa Agent-Reach, YouTube kanal resmi tetap terpantau lewat RSS. X, Instagram, Facebook, dan pencarian penuh
butuh Agent Reach (https://github.com/Panniantong/agent-reach) yang dipasang dan di-login-kan pemilik komputer
sendiri; lihat `references/foto.md`. Unggahan akun resmi adalah sumber primer untuk pernyataan lembaga itu
(kutip persis, tautkan unggahannya). Unggahan akun lain hanya petunjuk topik. Simpan teks unggahan yang dipakai
ke `src/` agar `cek_fakta.py` bisa mencocokkannya.

## 2. Pastikan peristiwanya nyata

Peristiwa harus dilaporkan minimal dua media berbeda dan punya sumber primer yang bisa dibuka. Bila media
saling berbeda, yang dipakai adalah angka di dokumen resmi. Bila dokumen resmi belum ada, tandai
`"sensitif": true`.

## 3. Ambil fakta dari sumber primer

Unduh setiap sumber dengan `ambil.py`: unduhan mentah di `dl/` (tidak dieksekusi), teks di `src/<nama>.txt`,
dan daftar alamat di `src/_sumber.tsv`. Alat ini mengurus situs yang isinya dimuat JavaScript (SvelteKit) dan
data JSON, memberi awalan `portal-` pada teks portal berita, dan menolak ANTARA.

```bash
python3 -I scripts/ambil.py <url> <nama> --folder kerja/YYYY-MM-DD
```

Pastikan tanggal peristiwa di sumber memang baru; rilis lama bukan berita panas. Catat fakta sebagai butir: angka, tanggal, jabatan, nomor dokumen, kutipan resmi persis.
Hormati larangan perayapan (ANTARA melarang pengambilan otomatis oleh AI tanpa izin tertulis) dan jangan
membobol API yang meminta kunci.

## 4. Tambahkan nilai yang tidak ada di tempat lain

Minimal satu, idealnya dua: analisis data (selisih, persen, peringkat, perbandingan), pengolahan data
terbuka, penjelasan bagi warga, konteks dari dokumen primer, atau koreksi angka. Hitung dengan Python dan
simpan keluarannya ke `hitungan.txt`.

## 5. Tulis naskah

Baca `references/gaya-bahasa.md` dan `references/blok.md` sebelum menulis naskah pertama. Berita memakai ragam
blok, bukan dinding paragraf: subjudul H2 setiap tiga atau empat paragraf, minimal satu daftar, kutipan resmi
persis bila sumber memuatnya, gambar kedua atau embed dari kanal resmi, dan Baca Juga ke berita terkait di situs
sendiri. Gaya bahasanya, ringkasnya: suara redaktur berpengalaman,
lead 25 hingga 45 kata, isi 500 hingga 900 kata, tanpa titik koma, tanda hubung ganda, em dash, elipsis,
tanda seru, huruf tebal, dan butir "Label: isi". Rata-rata paling banyak satu koma per kalimat. Tanpa frasa
klise khas tulisan mesin. Atribusi ke dokumen dan tautan hanya ke sumber primer. Format file:
`references/format-naskah.md`.

## 6. Foto

Baca `references/foto.md`. Ambil foto dengan `sosmed.py foto <alamat> <nama> --folder <folder>`, yang menolak
sumber tidak sah dan menyimpan catatan asal di samping fotonya. Sumber terbaik adalah halaman siaran pers situs
.go.id (foto peristiwa yang asli), lalu unggahan Instagram, X, atau Facebook akun resmi. Thumbnail YouTube kanal
resmi biasanya kartu judul bergrafis, jadi jarang layak jadi foto utama. Unggahan akun lain hanya dengan izin
tertulis (`--izin`). Foto media lain dan Google Images tidak pernah dipakai. Lihat sendiri fotonya sebelum
menulis caption.

## 7. Cek fakta dan periksa (gerbang sebelum diserahkan)

```bash
node scripts/cek_naskah.mjs naskah.json
python3 -I scripts/cek_kemiripan.py naskah.json src/*.txt
python3 -I scripts/cek_fakta.py naskah.json $(ls src/*.txt | grep -v /portal-) hitungan.txt
```

- `cek_naskah.mjs`: kolom wajib, tautan, gaya bahasa dan ragam blok (`scripts/gaya.mjs`), panjang judul dan
  lead, kata waktu relatif, frasa sumber media ("dilansir"), kredit foto, dan tautan ke media lain. Saran (Baca Juga, kutipan, visual kedua) dicetak tanpa menggagalkan.
- `cek_kemiripan.py`: kemiripan dengan setiap teks yang dibaca, termasuk portal. Gagal bila trigram sama lebih
  dari 15 persen atau ada kalimat yang separuhnya identik.
- `cek_fakta.py`: setiap angka harus ada di sumber primer atau `hitungan.txt`, kutipan harus persis dan nama
  narasumbernya ada di sumber, tanggal harus ada di sumber, nama hari harus cocok dengan kalender, dan tautan
  harus terbuka. Teks `portal-*.txt` tidak diikutkan di sini.

Ketiganya mencatat hasil lolos di `naskah.json.lolos.json` dengan sidik isi naskah. Fungsi `belumLolos`
(`stempel.mjs`) atau `belum_lolos` (`stempel.py`) bisa dipakai klien CMS Anda untuk menolak naskah yang
belum lolos atau diubah sesudah diperiksa. Pemeriksa angka tidak menangkap semuanya, jadi baca ulang setiap
kalimat fakta terhadap catatan fakta.

## 8. Serahkan

Serahkan file JSON ke CMS redaksi. Terbitkan langsung hanya bila pemilik media mengizinkannya dan naskahnya
tidak sensitif. Laporkan per berita: judul, sumber primer dengan tautan, nilai tambah, dan hasil pemeriksaan,
serta topik panas yang dilewati beserta alasannya.
