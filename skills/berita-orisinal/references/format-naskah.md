# Format file naskah (masukan untuk cek_naskah.mjs dan cek_kemiripan.py)

Satu objek, atau array beberapa objek.

```json
{
  "slug": "huruf-kecil-dan-tanda-hubung-unik",
  "title": "Judul faktual tanpa tanda seru, 60 hingga 90 karakter",
  "lead": "Satu atau dua kalimat berisi temuan utama beserta angkanya.",
  "cat": "Sulawesi",
  "tags": ["TagTanpaSpasi", "Tag2"],
  "dateline": "MAKASSAR",
  "image": "/media/nama-foto.webp",
  "image_commons_url": "https://commons.wikimedia.org/wiki/File:....jpg",
  "caption": "Foto arsip. Keterangan jujur tentang isi foto, tempat, dan waktu aslinya.",
  "credit": "Nama Pemotret / Wikimedia Commons, CC BY-SA 4.0; foto dipotong",
  "alt": "Deskripsi visual singkat untuk pembaca layar",
  "source": "Nama sumber primer utama",
  "source_url": "https://alamat-sumber-primer.go.id/halaman",
  "facts": ["Fakta kunci 1.", "Fakta kunci 2.", "Fakta kunci 3."],
  "meta_title": "Judul untuk mesin pencari, maksimal 60 karakter",
  "meta_desc": "Ringkasan untuk mesin pencari, maksimal 160 karakter.",
  "blocks": [
    {"t": "p", "text": "Paragraf. Tautan ditulis [nama sumber](https://...)."},
    {"t": "h2", "text": "Subjudul"},
    {"t": "ul", "items": ["**Butir tebal**: isi butir."]},
    {"t": "quote", "text": "Kutipan resmi persis.", "cite": "Nama, jabatan (sumber kutipan)"},
    {"t": "p", "text": "Angka dihimpun dari ... dan dihitung ulang redaksi."}
  ]
}
```

- `image` dipakai bila foto sudah ada di server situs; `image_commons_url` dipakai untuk mengusulkan foto
  Commons yang belum diunduh. Isi salah satu.
- Jenis blok: `p`, `h2`, `h3`, `ul`, `ol`, `quote`. Tidak ada blok tabel, jadi sajikan data sebagai `ul`.
- Format teks: `**tebal**`, `*miring*`, `[tautan](https://...)`.
- Rubrik bawaan pemeriksa: Nasional, Daerah, Sulawesi, Makassar, Politik, Hukum, Ekobis, Internasional,
  Teknologi, Pendidikan, Edukasi, Kesehatan, Sosial, Agama, Budaya, Komunitas, Olahraga, Hiburan,
  Lifestyle, Pariwisata, Kuliner. Ganti dengan `--rubrik` sesuai CMS Anda.
- Slug harus unik di situs Anda; periksa sebelum menerbitkan.
