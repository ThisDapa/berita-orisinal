# Foto berita: dari mana dan kapan boleh dipakai

Foto ikut menentukan apakah situs lolos AdSense dan aman secara hukum. Kebijakan Program AdSense melarang iklan
di halaman yang memuat materi berhak cipta tanpa izin. Unggahan orang di media sosial tetap milik
pengunggahnya. Menemukan sebuah foto di internet tidak sama dengan boleh memakainya.

Dasar hukum yang dipakai di bawah ini sudah dicocokkan dengan naskah resmi UU Nomor 28 Tahun 2014 tentang Hak
Cipta (salinan BPK, halaman 20):

- Pasal 43 huruf b: tidak dianggap pelanggaran Hak Cipta "Pengumuman, Pendistribusian, Komunikasi, dan/atau
  Penggandaan segala sesuatu yang dilaksanakan oleh atau atas nama pemerintah, kecuali dinyatakan dilindungi
  oleh peraturan perundang-undangan, pernyataan pada Ciptaan tersebut, atau ketika terhadap Ciptaan tersebut
  dilakukan Pengumuman, Pendistribusian, Komunikasi, dan/atau Penggandaan".
- Pasal 43 huruf c: "pengambilan berita aktual, baik seluruhnya maupun sebagian dari kantor berita, Lembaga
  Penyiaran, dan surat kabar atau sumber sejenis lainnya dengan ketentuan sumbernya harus disebutkan secara
  lengkap". Jadi mengambil berita atau foto media lain tanpa menyebut sumbernya tidak dilindungi pasal ini.
- Pasal 43 huruf e: potret Presiden, Wakil Presiden, pimpinan lembaga negara, menteri, dan kepala daerah boleh
  disebarkan "dengan memperhatikan martabat dan kewajaran".

## Urutan pilihan foto

1. **Foto karya wartawan atau kontributor sendiri.** Paling kuat untuk keaslian situs. Kredit: nama pemotret.
2. **Foto resmi instansi pemerintah**, yaitu foto di siaran pers, situs .go.id, atau akun media sosial resmi
   instansi (Humas Pemprov, Pemkot, Polri dan Polda, TNI, kementerian, BMKG, Basarnas, DPR, MPR). Dasarnya
   Pasal 43 huruf b. Syaratnya:
   - akunnya benar akun resmi (ditautkan dari situs resmi instansi atau terverifikasi);
   - tidak ada pernyataan "dilarang mengutip" atau tanda air media lain pada foto;
   - foto memang dari peristiwa yang diberitakan, atau ditulis "Foto arsip" beserta tanggal aslinya;
   - kredit ditulis "Dok. Humas Pemprov Sulsel" atau nama akun resminya.
3. **Foto rilis lembaga non-pemerintah** (BUMN, kampus, klub, perusahaan) yang dibagikan untuk media dalam siaran
   pers. Kredit: "Dok. PLN UIP Sulawesi" atau nama lembaganya.
4. **Wikimedia Commons** berlisensi CC0, domain publik, CC BY, atau CC BY-SA (bukan NC atau ND). Kredit:
   "Nama Pemotret / Wikimedia Commons (LISENSI), foto dipotong".
5. **Unggahan warga di media sosial**, hanya dengan izin tertulis pengunggah. Langkahnya:
   - temukan unggahan aslinya, bukan unggahan ulang;
   - minta izin lewat pesan langsung atau email (templat di bawah); pesan dikirim oleh redaksi, bukan oleh AI;
   - simpan tangkapan layar jawaban izin di `izin-foto/` dengan nama berkas sesuai slug berita;
   - kredit sesuai permintaan pengunggah, misalnya "Dok. Andi Rahman/Instagram @andirahman";
   - sebelum izin tertulis ada, foto tidak boleh dipakai. Pakai foto pilihan 2 sampai 4.

## Yang tidak pernah boleh

- Foto dari portal berita lain (detik, Kompas, Tribun, dan lainnya), termasuk tangkapan layar tayangannya.
- Hasil Google Images. Kredit "Dok. Google" adalah pelanggaran hak cipta, dan `cek_naskah.mjs` menolaknya.
- Foto berbayar dari bank foto tanpa lisensi.
- Foto anak yang menjadi korban atau pelaku, foto korban kekerasan, dan foto jenazah.
- Wajah orang yang baru terlapor atau tersangka dari unggahan warga.
- Foto lama yang disajikan seolah-olah foto peristiwa hari ini.

## Mengambil foto: sosmed.py foto

Satu perintah untuk semua sumber resmi. Perintah ini menolak sumber yang tidak sah, menyimpan foto di
`<folder>/foto/<nama>.jpg` beserta catatan asal `<foto>.asal.json`, dan mencetak saran caption dan kredit.

```bash
S=scripts/sosmed.py
python3 -I $S foto <alamat-halaman-siaran-pers.go.id> <nama> --folder kerja/YYYY-MM-DD
python3 -I $S foto <alamat-unggahan-instagram-x-facebook-tiktok> <nama> --folder kerja/YYYY-MM-DD
python3 -I $S foto <alamat-video-youtube> <nama> --folder kerja/YYYY-MM-DD
python3 -I $S foto <alamat-unggahan> <nama> --folder ... --izin izin-foto/<slug>.png
python3 -I $S foto <alamat-unggahan> <nama> --folder ... --berkas foto-yang-sudah-diunduh.jpg --akun <akun>
```

Urutan yang dianjurkan:

1. **Halaman siaran pers di situs .go.id.** Paling sering berisi foto peristiwa yang asli (pejabat memberi
   keterangan, lokasi proyek, barang bukti). Foto diambil dari `og:image` halaman itu. Ditolak bila keterangan
   fotonya menyebut media lain atau kantor berita, atau lebarnya di bawah 600 piksel.
   Portal instansi sering memuat ulang foto media: Tribratanews, misalnya, menulis "antara", "metrotv", atau
   "Sumber: suarakendari" di bawah foto. Keterangan seperti itu juga membuat foto ditolak. Keterangan kosong
   atau "ilustrasi" lolos, tetapi asalnya tetap tidak terbukti, jadi lihat fotonya sebelum dipakai.
2. **Unggahan akun resmi di Instagram, X, Facebook, atau TikTok** (daftar di `references/akun-resmi.txt`).
   Butuh Agent-Reach yang dipasang dan di-login-kan pemilik komputer. Bila gambar tidak terbaca otomatis,
   unduh manual lalu pakai `--berkas` dan `--akun`.
3. **Video YouTube kanal resmi.** Thumbnail kanal resmi hampir selalu kartu judul bergrafis, bukan foto
   peristiwa, jadi jarang layak jadi foto utama. Video resmi lebih berguna sebagai blok embed dan sumber
   kutipan.
4. **Unggahan akun lain** (warga, komunitas, akun berjenis `lembaga` seperti kampus atau klub): hanya dengan
   `--izin` yang menunjuk bukti izin tertulis pengunggah.

Gerbang lisensinya: akun berjenis `pemerintah` dan `lembaga-negara` serta situs .go.id boleh dipakai dengan
kredit (Pasal 43 huruf b). Selain itu wajib izin. `cek_naskah.mjs` menolak foto berkredit media sosial yang tidak
punya catatan asal. Setelah mengunduh, **lihat fotonya**: foto utama harus foto nyata yang relevan, bukan grafis,
poster, atau kartu judul, dan caption harus menjelaskan isi gambar sebenarnya.

## Agent-Reach untuk X, Instagram, dan Facebook

Agent Reach (https://github.com/Panniantong/agent-reach, lisensi MIT) membaca unggahan publik X, Instagram,
Facebook, YouTube, dan Reddit lewat browser khususnya. Program ini harus dipasang pemilik komputer sendiri,
karena memasang skill ke folder konfigurasi AI dan memakai ulang login media sosial:

```bash
uv tool install https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip
agent-reach setup
agent-reach add twitter && agent-reach add instagram && agent-reach add facebook
agent-reach login twitter      # pemilik login sendiri di jendela yang terbuka; pakai akun cadangan
```

Aturan memakainya: hanya membaca, tidak pernah login atas nama pemilik, tidak meminta kata sandi, dan berhenti
bila platform meminta verifikasi (PLATFORM_BLOCKED, RATE_LIMITED, NEED_LOGIN). Jangan memakai akun utama.

## Templat permintaan izin

> Halo, kami dari redaksi [NAMA MEDIA] di [KOTA]. Kami ingin memakai foto yang Anda unggah pada
> [tanggal] tentang [peristiwa] sebagai ilustrasi berita di [SITUS MEDIA]. Nama Anda akan kami cantumkan
> sebagai pemilik foto. Apakah Anda mengizinkan? Bila ya, mohon balas dengan nama yang ingin dicantumkan.
> Terima kasih.

## Caption, kredit, dan alt

- Caption diawali "Foto arsip." atau "Foto ilustrasi." bila foto bukan dari peristiwa yang diberitakan, lalu
  tempat dan waktu asli foto. Bila foto dari peristiwanya, cukup jelaskan siapa, sedang apa, di mana, kapan.
- Kredit selalu menyebut pemilik foto. Caption tidak boleh menyebut orang yang baru dilaporkan sebagai pelaku.
- Alt menjelaskan isi visual untuk pembaca layar dalam satu kalimat pendek.
- Catat asal setiap foto baru di satu berkas catatan redaksi.
