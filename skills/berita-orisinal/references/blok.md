# Ragam blok: membuat berita hidup dan informatif

Format naskah mendukung sembilan jenis blok, sama dengan menu "Tambah blok" di banyak CMS berita. Berita yang hanya berisi paragraf terasa seperti
dinding teks dan cepat ditinggalkan pembaca. Berita yang baik memakai blok sesuai fungsinya: subjudul untuk
memandu, daftar untuk data, kutipan untuk suara narasumber, gambar dan video untuk bukti visual, dan Baca Juga
untuk konteks. `cek_naskah.mjs` menegakkan batas minimalnya (lihat bagian terakhir).

## Sembilan blok dan tampilannya di situs

| Blok | Kode | Tampil sebagai | Pakai untuk |
| --- | --- | --- | --- |
| Paragraf | `p` | teks biasa; paragraf pertama mendapat dateline | lead, penjelasan, konteks |
| Subjudul H2 | `h2` | judul bagian | memecah berita per pokok bahasan |
| Subjudul H3 | `h3` | judul sub-bagian | rincian di dalam satu bagian H2 |
| Daftar berbutir | `ul` | daftar bertitik | data, rincian, perbandingan |
| Daftar bernomor | `ol` | daftar bernomor | langkah, jadwal, kronologi, peringkat |
| Kutipan | `quote` | kotak kutipan dengan tanda kutip dan nama sumber | pernyataan resmi persis |
| Gambar | `image` | foto di tengah berita dengan caption dan kredit | bukti visual kedua |
| Baca Juga | `readalso` | kartu bergambar ke berita lain di situs | konteks dari berita yang sudah tayang |
| Embed | `embed` | pemutar YouTube (dimuat saat diputar) atau kartu tautan X, Instagram, TikTok, Facebook, Threads | video atau unggahan akun resmi |

## Aturan pemakaian

**Subjudul.** Satu H2 setiap tiga atau empat paragraf, minimal dua untuk berita 400 kata ke atas. Tulis
sebagai frasa berita yang informatif ("Porsi terbesar untuk jalan Buranga"), bukan label ("Analisis").
Subjudul tidak langsung diikuti subjudul lain dan paling panjang 80 karakter. H3 hanya di dalam bagian H2.

**Daftar.** Minimal satu daftar per berita. `ol` untuk urutan (langkah, jadwal, kronologi, peringkat), `ul`
untuk rincian yang setara. Setiap butir kalimat utuh, tanpa huruf tebal dan tanpa pola "Label: isi". Tiga
hingga tujuh butir paling nyaman dibaca. Daftar selalu didahului paragraf yang menjelaskan isinya.

**Kutipan.** Pakai bila sumber primer memuat pernyataan langsung pejabat atau narasumber: siaran pers,
transkrip, putusan, video konferensi pers di kanal resmi, atau unggahan akun resmi. Teksnya persis sama dengan
sumber (diperiksa `cek_fakta.py`), tanpa tanda kutip karena situs menambahkannya, dan `cite` berisi nama,
jabatan, dan asal kutipan. Taruh sesudah paragraf yang memperkenalkan narasumbernya. Jangan pernah membuat
kutipan dari parafrase.

**Gambar di isi.** Foto kedua yang benar-benar menambah informasi: lokasi proyek, dokumen, suasana acara dari
akun resmi, peta dari Commons. Aturan lisensinya sama dengan foto utama (`references/foto.md`). Taruh sesudah
paragraf ketiga atau keempat, jangan di awal dan jangan dua gambar berdampingan. Isi `src` dengan berkas
lokal atau jalur foto di CMS Anda, lalu `caption`, `credit`, `alt`.

**Embed.** Hanya dari akun atau kanal resmi pihak yang diberitakan: kanal YouTube Sekretariat Presiden, DPR,
MPR, Polri, BMKG, Pemprov, klub, atau akun resmi instansi di X, Instagram, TikTok, Facebook, dan Threads.
Bukan kanal media lain. Kandidatnya bisa dicari dengan `sosmed.py terbaru` (video terbaru semua kanal YouTube resmi). Menyematkan berarti kontennya tetap dimuat dari platform aslinya, jadi tidak menyalin
berkas. Pastikan video atau unggahan itu memang tentang peristiwa yang diberitakan. Judul dan pemilik video
YouTube bisa dicek tanpa kunci API lewat
`https://www.youtube.com/oembed?url=<alamat video>&format=json` (lihat `title` dan `author_name`). Taruh embed
sesudah paragraf yang membahasnya.

**Baca Juga.** Satu, paling banyak dua, ke berita di situs Anda sendiri yang sudah tayang dan topiknya
benar-benar terkait. Cari kandidat lewat sitemap situs. Isi `slug` saja. Taruh sesudah paragraf kedua hingga
keempat, atau sebelum bagian terakhir. Pastikan beritanya masih tayang sebelum naskah dikirim, dan jangan
memaksakan Baca Juga ke berita yang tidak terkait.

**Paragraf.** Dua hingga empat kalimat, paling banyak 70 kata. Tidak lebih dari empat paragraf beruntun tanpa
blok lain di antaranya.

## Pola susunan menurut jenis berita

Pola ini titik awal, bukan cetakan. Sesuaikan dengan bahan yang benar-benar ada.

**Berita data atau analisis** (anggaran, upah, inflasi, klasemen)
1. `p` lead dengan angka utama, `p` atribusi dan konteks
2. `h2` angka utama, `p` pengantar, `ul` rincian angka
3. `readalso` berita terkait yang sudah tayang
4. `h2` hitungan redaksi, `p` temuan, `quote` pernyataan resmi bila ada
5. `h2` arti bagi warga, `p`, `ol` langkah atau jadwal berikutnya
6. `p` asal data

**Berita kebijakan atau peristiwa** (keputusan pemerintah, sidang, proyek)
1. `p` lead, `p` atribusi, `quote` pernyataan resmi
2. `h2` apa yang diputuskan atau terjadi, `p`, `ol` kronologi atau tahapan
3. `image` atau `embed` dari kanal resmi
4. `h2` siapa yang terdampak, `p`, `ul`
5. `readalso`, `h2` langkah berikutnya, `p`, `p` asal data

**Panduan bagi warga** (pendaftaran, lelang, layanan)
1. `p` lead dengan tenggat atau syarat utama, `p` konteks
2. `h2` siapa yang bisa ikut, `ul` syarat
3. `h2` caranya, `ol` langkah demi langkah
4. `embed` video tata cara dari kanal resmi bila ada, `h2` biaya atau hal yang perlu diwaspadai, `p`
5. `readalso`, `p` asal data

**Olahraga**
1. `p` lead dengan hasil dan posisi klasemen, `p` jalannya laga dari laporan resmi
2. `quote` pelatih atau pemain dari laman resmi liga atau klub
3. `h2` statistik, `ul` angka penting
4. `h2` jadwal berikutnya, `ol` laga berikutnya
5. `readalso` laga sebelumnya, `p` asal data

## Batas minimal yang diperiksa cek_naskah.mjs

- Blok pertama paragraf.
- Minimal dua H2 untuk isi 400 kata ke atas. Subjudul tidak berdempetan dan paling panjang 80 karakter.
- Minimal satu daftar (`ul` atau `ol`).
- Minimal satu dari kutipan, gambar di isi, atau embed.
- Tidak ada lima paragraf beruntun dan tidak ada paragraf di atas 70 kata.
- Kutipan punya `cite` dan tidak diapit tanda kutip. Gambar di isi punya src, caption, kredit, dan alt.
- Embed hanya dari platform yang didukung, Baca Juga paling banyak dua, gambar di isi paling banyak tiga.

`cek_naskah.mjs` juga memberi saran (tidak menggagalkan) bila belum ada Baca Juga, kutipan, atau visual kedua.
