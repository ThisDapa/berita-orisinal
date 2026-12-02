# Format file naskah (masukan untuk cek_naskah.mjs, cek_kemiripan.py, dan cek_fakta.py)

Satu objek, atau array beberapa objek. Simpan satu folder kerja per hari berisi `naskah.json`, `src/` (teks
semua sumber yang dibaca), `hitungan.txt` (keluaran Python dari semua hitungan), dan foto.

```json
{
  "slug": "huruf-kecil-dan-tanda-hubung-unik",
  "title": "Judul faktual tanpa tanda seru, 60 hingga 90 karakter",
  "lead": "Satu atau dua kalimat berisi temuan utama beserta angkanya, 25 hingga 45 kata.",
  "cat": "Sulawesi",
  "tags": ["TagTanpaSpasi", "Tag2"],
  "dateline": "MAKASSAR",
  "image": "foto/nama-foto.jpg",
  "image_commons_url": "https://commons.wikimedia.org/wiki/File:....jpg",
  "caption": "Foto arsip. Keterangan jujur tentang isi foto, tempat, dan waktu aslinya.",
  "credit": "Nama Pemotret / Wikimedia Commons (CC BY-SA 4.0), foto dipotong",
  "alt": "Deskripsi visual singkat untuk pembaca layar",
  "source": "Nama sumber primer utama",
  "source_url": "https://alamat-sumber-primer.go.id/halaman",
  "facts": ["Fakta kunci 1.", "Fakta kunci 2.", "Fakta kunci 3."],
  "meta_title": "Judul untuk mesin pencari, maksimal 60 karakter",
  "meta_desc": "Ringkasan untuk mesin pencari, maksimal 160 karakter.",
  "sensitif": false,
  "blocks": [
    {"t": "p", "text": "Lead. Paragraf pertama selalu blok p."},
    {"t": "p", "text": "Atribusi dan konteks. Tautan ke sumber primer ditulis [nama dokumen](https://...)."},
    {"t": "quote", "text": "Kutipan resmi persis tanpa tanda kutip.", "cite": "Nama, jabatan (sumber kutipan)"},
    {"t": "h2", "text": "Subjudul yang informatif"},
    {"t": "p", "text": "Paragraf pengantar daftar."},
    {"t": "ul", "items": ["Setiap butir daftar berupa kalimat utuh tanpa huruf tebal."]},
    {"t": "readalso", "slug": "slug-berita-terkait-di-situs-sendiri"},
    {"t": "h2", "text": "Subjudul berikutnya"},
    {"t": "p", "text": "Paragraf yang membahas video resmi."},
    {"t": "embed", "url": "https://www.youtube.com/watch?v=XXXXXXXXXXX"},
    {"t": "image", "src": "foto/foto-kedua.jpg", "caption": "Keterangan jujur.", "credit": "Dok. Humas ...", "alt": "Deskripsi visual"},
    {"t": "ol", "items": ["Langkah atau jadwal pertama.", "Langkah atau jadwal kedua."]},
    {"t": "p", "text": "Angka dihimpun dari ... dan dihitung ulang redaksi."}
  ]
}
```

- `image` berisi jalur foto (berkas lokal atau jalur di CMS Anda), misalnya `foto/<nama>.jpg` hasil `sosmed.py foto`.
  Foto berkredit media sosial wajib punya `<foto>.asal.json`. `image_commons_url` dipakai untuk
  mengusulkan foto Commons yang belum diunduh. Isi salah satu.
- `sensitif: true` untuk tuduhan pidana yang belum didukung dokumen resmi, isu anak, atau angka yang sumbernya
  saling berbeda. Naskah seperti ini dibaca redaktur sebelum terbit.
- Jenis blok: `p`, `h2`, `h3`, `ul`, `ol`, `quote`, `image`, `readalso`, `embed`. Fungsi, tempat, dan batas
  minimalnya ada di `references/blok.md`. Tidak ada blok tabel, jadi data disajikan sebagai `ul` berisi kalimat
  utuh atau disebar ke beberapa kalimat.
- Format teks: `*miring*` untuk istilah asing dan `[tautan](https://...)`. Huruf tebal tidak dipakai di isi.
- Rubrik bawaan pemeriksa: Nasional, Daerah, Sulawesi, Makassar, Politik, Hukum, Ekobis, Internasional,
  Teknologi, Pendidikan, Edukasi, Kesehatan, Sosial, Agama, Budaya, Komunitas, Olahraga, Hiburan,
  Lifestyle, Pariwisata, Kuliner. Ganti dengan `--rubrik` sesuai CMS Anda.
