# Prompt siap pakai

Salin prompt di bawah ke agen yang sudah memasang skill ini (`npx skills add ThisDapa/berita-orisinal`).
Ganti bagian dalam kurung siku sesuai media Anda.

## Berita panas harian, minimal 8 berita

```
Gunakan skill berita-orisinal.

Cari berita yang sedang panas dalam 24 jam terakhir dan tulis minimal 8 berita orisinal untuk [NAMA MEDIA].
Utamakan yang penting bagi pembaca [WILAYAH, contoh: Makassar dan Sulawesi Selatan], ditambah topik nasional
yang paling ramai.

1. Jalankan rss.py --teratas 30 --arsip [ALAMAT SITEMAP SITUS] dan rss.py --sulsel. Kumpulkan 15 sampai 20
   kandidat dengan jumlah portal terbanyak. Lewati kandidat bertanda SUDAH ADA DI SITUS, kecuali ada fakta
   baru dari sumber primer. Jalankan juga sosmed.py terbaru --jam 48 untuk melihat unggahan terbaru kanal
   resmi lembaga (YouTube, serta X dan Instagram bila Agent-Reach sudah dipasang).
2. Untuk setiap kandidat, cari sumber primernya dengan rss.py --primer "kata kunci khas" (tambahkan --domain
   bila perlu, misalnya polri.go.id atau kejaksaan.go.id). Unduh semua sumber dengan ambil.py ke folder kerja
   hari ini. Kalau tidak ada sumber primer yang bisa dibuka, lewati topiknya dan catat alasannya. Portal berita
   hanya untuk menemukan topik dan memastikan peristiwanya nyata; isinya tidak dipakai dan tidak disamarkan.
   Ambil foto utama dengan sosmed.py foto dari halaman siaran pers .go.id atau unggahan akun resmi, lalu lihat
   fotonya: harus foto peristiwa yang nyata, bukan kartu judul atau grafis.
3. Baca references/gaya-bahasa.md, references/blok.md, dan references/foto.md. Tulis tiap berita 500 sampai
   900 kata dengan bahasa newsroom yang natural dan nilai tambah sendiri (simpan hitungan Python di
   hitungan.txt). Pakai ragam blok: subjudul, daftar, kutipan resmi persis, gambar kedua atau embed kanal
   resmi, dan Baca Juga ke berita terkait di situs sendiri. Satu peristiwa satu berita.
4. Jalankan cek_naskah.mjs, cek_kemiripan.py (semua src/*.txt), dan cek_fakta.py (src/*.txt tanpa portal-,
   ditambah hitungan.txt). Perbaiki dari catatan fakta sampai ketiganya lolos.
5. Kalau yang lolos kurang dari 8, ambil kandidat berikutnya. Kalau tetap kurang, serahkan yang ada dan
   jelaskan kekurangannya. Kuota tidak boleh diisi dengan parafrase, fakta karangan, atau satu peristiwa yang
   dipecah menjadi beberapa berita.

Serahkan semua berita dalam satu file naskah.json sesuai references/format-naskah.md. Laporkan per berita:
judul, sumber primer beserta tautannya, nilai tambahnya, dan hasil ketiga pemeriksa. Laporkan juga topik panas
yang dilewati beserta alasannya, dan berita yang sebaiknya dibaca redaktur dulu (perkara hukum, isu anak,
angka yang sumbernya berbeda).
```

## Satu berita dari topik tertentu

```
Gunakan skill berita-orisinal.

Tulis satu berita tentang [TOPIK] dari sumber primer resmi. Cari sumbernya dengan rss.py --primer
"[KATA KUNCI]", unduh dengan ambil.py, tambahkan nilai sendiri (hitung ulang angka atau penjelasan bagi
warga), lalu jalankan ketiga pemeriksa sampai lolos. Serahkan naskah.json dan laporan sumbernya.
```
