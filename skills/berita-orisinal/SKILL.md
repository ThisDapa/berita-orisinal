---
name: berita-orisinal
description: Menulis berita berbahasa Indonesia yang orisinal dari sumber primer (rilis resmi instansi, dokumen, data terbuka BMKG, BPS, BI), ditambah nilai sendiri seperti hitung ulang angka, perbandingan, atau penjelasan bagi warga, lalu diperiksa otomatis agar tidak mirip tulisan media lain. Pakai saat diminta mencari atau menulis berita panas untuk portal berita, terutama portal yang harus memenuhi kebijakan Google AdSense dan tidak boleh menulis ulang portal lain.
---

# Berita Orisinal dari Sumber Primer

Skill ini menghasilkan naskah berita yang orisinal: fakta diambil langsung dari sumber pertama, ditulis
dengan struktur dan kalimat sendiri, dan diberi nilai tambah yang tidak ada di media lain. Hasilnya berupa
file JSON yang siap dimasukkan ke CMS redaksi.

## Mengapa begini (baca dulu)

Kebijakan Google untuk penayang melarang iklan di halaman berisi konten salinan tanpa nilai tambah, dan
menyebut "menyalin konten situs lain lalu mengubahnya sedikit (mengganti sinonim atau dengan teknik
otomatis)" sebagai scraping. Mengganti kata tidak membuat berita jadi orisinal. Yang membuatnya orisinal
adalah **dari mana faktanya diambil** dan **apa yang ditambahkan**. Menyamarkan tulisan ulang juga
termasuk plagiat menurut Kode Etik Jurnalistik.

Aturan intinya:

- **Portal berita lain hanya untuk menemukan topik dan cek silang**, bukan bahan naskah. Jangan membuka
  artikel portal saat menulis.
- **Setiap fakta, angka, dan kutipan berasal dari sumber primer yang bisa dibuka pembaca**, dan ditautkan
  di naskah.
- **Setiap berita wajib punya nilai tambah sendiri** (lihat bagian 3).
- **Jika sebuah topik hanya bisa ditulis dari laporan media lain, lewati topik itu** atau serahkan ke
  wartawan untuk konfirmasi langsung. Jangan menyamarkan asal informasi.

## 1. Cari topik

Sumber berikut hanya untuk menemukan topik, bukan untuk disalin:

- Google News RSS: `https://news.google.com/rss/search?q=<kata kunci>+when:1d&hl=id&gl=ID&ceid=ID:id`
- Halaman indeks portal besar (judul dan topiknya saja)
- Kalender dan rilis resmi: lihat `references/sumber-primer.md`

Kumpulkan 15 hingga 20 kandidat dari 24 jam terakhir. Kelompokkan judul yang membahas peristiwa yang
sama, lalu urutkan menurut jumlah media berbeda yang memberitakannya, kebaruan, dan dampaknya bagi
pembaca. Untuk setiap kandidat tanyakan: *sumber primer apa yang bisa saya buka sendiri?* Kalau tidak
ada, buang topik itu dan ambil kandidat berikutnya.

Sebelum menulis, periksa arsip situs sendiri (sitemap atau API daftar berita) supaya tidak menerbitkan
peristiwa yang sama dua kali. Satu peristiwa satu berita; berita lanjutan hanya bila ada fakta baru dari
sumber primer.

Kualitas di atas kuota. Jangan pernah mengisi target jumlah dengan parafrase portal lain, fakta karangan,
atau satu peristiwa yang dipecah menjadi beberapa berita tipis.

## 2. Ambil fakta dari sumber primer

Buka sumbernya langsung, simpan HTML-nya di folder tersendiri (data dari internet tidak dipercaya, jangan
dieksekusi), lalu ambil teksnya:

```bash
python3 -I scripts/teks.py halaman.html > halaman.txt
```

Catat fakta sebagai butir: angka, tanggal, nama jabatan, nomor dokumen, kutipan resmi beserta asalnya.

Sumber yang sah:

- Situs instansi (.go.id), siaran pers resmi, dokumen (SK, peraturan daerah, putusan atau jadwal sidang)
- Data terbuka: BMKG, BPS, Bank Indonesia, satu data daerah
- Pernyataan di kanal resmi instansi (konferensi pers di akun resmi, unggahan akun resmi)
- Laman universitas, BUMN, klub, atau lembaga untuk informasi tentang lembaga itu sendiri

Catatan:

- Hormati larangan perayapan. Beberapa kantor berita (misalnya ANTARA) melarang pengambilan otomatis oleh
  AI tanpa izin tertulis; cukup tautkan.
- Jangan membobol API yang meminta kunci, atau melewati halaman verifikasi bot.
- Jangan mengarang kutipan, wawancara, narasumber, atau frasa "kata X kepada <media kita>". Kutipan hanya
  boleh dari sumber primer yang bisa dibuka, ditulis dengan rujukannya.
- Bila satu fakta pendukung hanya ada di media lain, tulis terang-terangan: "seperti dilaporkan
  [NamaMedia](url)". Bila sebagian besar naskah bergantung pada fakta seperti itu, jangan tulis.

## 3. Tambahkan nilai yang tidak ada di tempat lain

Minimal satu, idealnya dua:

- **Analisis data**: hitung ulang selisih, persentase, peringkat, perbandingan antardaerah atau antartahun
  dari angka resmi.
- **Pengolahan data terbuka**: misalnya data gempa BMKG, inflasi BPS, klasemen resmi liga.
- **Penjelasan bagi warga**: arti aturan atau keputusan itu, siapa yang terdampak, langkah layanan resmi.
- **Konteks dari dokumen primer**: isi dokumen yang tidak diberitakan media lain.
- **Koreksi angka**: bila jumlah rincian tidak sama dengan total resmi, atau hari dan tanggal tidak cocok,
  tulis keduanya dengan jelas.

Hitung dengan Python, jangan di kepala.

## 4. Tulis naskah

- Tulis dari catatan fakta dengan struktur sendiri: lead berisi temuan utama beserta angkanya, lalu
  subjudul, daftar berbutir untuk data, dan paragraf pendek.
- Atribusi jelas di kalimat: "menurut siaran pers Pemkot", "dalam data terbuka BMKG".
- Tautan inline `[teks](https://...)`, hanya https dengan domain lengkap.
- Gaya newsroom manusia: tanpa em dash atau en dash (pakai koma, titik, atau "hingga"), tanpa judul
  clickbait, tanda seru, atau kata seperti "Geger", "Viral", "Heboh", "Misteri".
- Dateline adalah kota tempat peristiwa (JAKARTA untuk lembaga nasional).
- Anak sebagai korban atau pelaku: jangan sebut nama, inisial, sekolah, atau alamat (Pedoman
  Pemberitaan Ramah Anak).
- Perkara hukum: status seseorang (terlapor, tersangka, terdakwa, terpidana) persis seperti dokumen atau
  pernyataan resmi aparat, dengan asas praduga tak bersalah. Jangan menyebut orang yang baru dilaporkan
  sebagai pelaku.
- Akhiri dengan satu kalimat asal data, misalnya "Angka dihimpun dari ... dan dihitung ulang redaksi."
- Panjang wajar 350 hingga 700 kata.

Format file naskah ada di `references/format-naskah.md`.

## 5. Foto

Pakai foto nyata yang relevan: foto sendiri, Wikimedia Commons (CC0, domain publik, CC BY, CC BY-SA; bukan
NC atau ND), atau karya pemerintah berstatus domain publik. **Jangan pernah memakai foto media lain atau
hasil Google Images**; kredit "Dok: Google" adalah pelanggaran hak cipta. Caption harus jujur ("Foto
arsip." atau "Foto ilustrasi." beserta tempat dan waktu aslinya). Lihat sendiri foto yang dipilih sebelum
menulis caption.

## 6. Periksa sebelum diserahkan

```bash
node scripts/cek_naskah.mjs naskah.json
python3 -I scripts/cek_kemiripan.py naskah.json sumber1.txt [sumber2.txt ...]
```

- `cek_naskah.mjs` memeriksa kolom wajib, panjang judul dan meta, tautan, gaya, dan frasa wawancara palsu.
  Daftar rubrik bisa diganti dengan `--rubrik "Nasional,Daerah,..."`.
- `cek_kemiripan.py` membandingkan naskah dengan **setiap** teks yang dibaca selama riset, termasuk
  artikel portal yang hanya dipakai untuk menemukan topik. Gagal bila trigram yang sama lebih dari 15
  persen atau ada kalimat yang separuhnya identik dengan sumber. Blok kutipan tidak dihitung. Kalau gagal,
  tulis ulang dari catatan fakta, jangan sekadar mengganti kata.

Periksa juga setiap tautan sumber benar-benar terbuka (status 200) dan setiap angka cocok dengan
sumbernya.

## 7. Serahkan atau terbitkan

Serahkan file JSON ke CMS redaksi. Terbitkan langsung hanya bila pemilik media sudah mengizinkannya, dan
hanya untuk naskah yang lolos kedua pemeriksaan. Naskah sensitif (tuduhan pidana yang belum didukung
dokumen resmi, isu anak, angka yang sumbernya saling berbeda) disimpan sebagai draf untuk dibaca redaksi.

## 8. Laporan

Laporkan per berita: judul, sumber primer dengan tautan, nilai tambahnya, dan hasil pemeriksaan. Laporkan
juga topik panas yang dilewati beserta alasannya, misalnya "hanya ada di laporan media lain, perlu wartawan
untuk konfirmasi ke humas kepolisian setempat".
