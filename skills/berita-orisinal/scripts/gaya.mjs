// Aturan gaya redaksi yang dipakai cek_naskah.mjs: tanda baca, kepadatan koma, frasa khas tulisan mesin, huruf tebal,
// panjang naskah, dan tautan ke media lain. Kutipan resmi (blok quote) tidak diperiksa karena harus sama persis dengan sumbernya.
import { readFileSync } from 'node:fs';

// Frasa yang jarang dipakai redaktur manusia tetapi sangat sering muncul pada tulisan mesin berbahasa Indonesia.
export const FRASA_MESIN = [
  'tak hanya itu',
  'tidak hanya itu',
  'menariknya',
  'perlu dicatat',
  'patut dicatat',
  'perlu digarisbawahi',
  'menggarisbawahi',
  'hal ini menunjukkan',
  'hal ini menegaskan',
  'hal tersebut menunjukkan',
  'secara keseluruhan',
  'kesimpulannya',
  'sebagai kesimpulan',
  'sebagai penutup',
  'pada akhirnya',
  'pada dasarnya',
  'dengan demikian',
  'tentu saja',
  'dalam konteks ini',
  'di era digital',
  'di era modern',
  'lanskap',
  'krusial',
  'esensial',
  'holistik',
  'memainkan peran',
  'bukti nyata',
  'tidak dapat dipungkiri',
  'tak dapat dipungkiri',
  'tidak bisa dipungkiri',
  'tak bisa dipungkiri',
  'seiring berjalannya waktu',
  'membuka babak baru',
  'menandai babak baru',
  'angin segar',
  'tidak berlebihan jika',
  'mari kita',
  'berikut ulasan',
  'simak selengkapnya',
  'simak ulasan',
  'yuk',
  'lebih dari sekadar'
];

// Waktu relatif cepat basi: berita tetap terbaca berhari-hari, jadi pakai nama hari dan tanggal.
export const WAKTU_RELATIF = ['hari ini', 'kemarin', 'besok', 'lusa', 'tadi pagi', 'tadi siang', 'tadi sore',
  'tadi malam', 'semalam'];
// Frasa yang menandakan bahan diambil dari media lain; fakta harus dari sumber primer.
export const FRASA_MEDIA = ['dilansir', 'melansir', 'dikutip dari', 'seperti diberitakan', 'sebagaimana diberitakan',
  'informasi yang dihimpun', 'dari berbagai sumber', 'menurut pemberitaan'];

// Portal dan kantor berita (references/media-lain.txt, dipakai juga ambil.py). Naskah tidak menautkan media lain.
export const MEDIA_LAIN = readFileSync(new URL('../references/media-lain.txt', import.meta.url), 'utf8')
  .split('\n')
  .map((s) => s.trim())
  .filter((s) => s && !s.startsWith('#'));

const tanpaTautan = (t) => String(t || '').replace(/\[([^\]]+)\]\([^)]*\)/g, '$1');
const kalimat = (t) =>
  tanpaTautan(t)
    .replace(/\*\*/g, '')
    .split(/(?<=[.!?])\s+(?=["(]?[A-Z0-9])/)
    .map((s) => s.trim())
    .filter((s) => s.split(/\s+/).length >= 4);
// Koma desimal (10,97) bukan koma kalimat.
const jumlahKoma = (s) => (s.match(/,(?!\d)/g) || []).length;
export const domainMedia = (url) => {
  try {
    const host = new URL(url).hostname.toLowerCase();
    return MEDIA_LAIN.find((d) => host === d || host.endsWith('.' + d)) || '';
  } catch {
    return '';
  }
};

// Platform yang dirender blok embed: YouTube sebagai pemutar video, lainnya sebagai kartu tautan unggahan.
export const HOST_EMBED = ['youtube.com', 'youtu.be', 'x.com', 'twitter.com', 'instagram.com', 'tiktok.com',
  'facebook.com', 'threads.net'];
const jumlahKata = (t) => tanpaTautan(t).split(/\s+/).filter(Boolean).length;

// Ragam blok editor (Tambah blok) agar berita tidak berupa dinding paragraf. Lihat references/blok.md.
export function periksaBlok(a) {
  const b = a.blocks || [];
  const isi = b.filter((x) => x.t === 'p').reduce((n, x) => n + jumlahKata(x.text), 0);
  const ada = (...t) => b.filter((x) => t.includes(x.t)).length;
  const masalah = [];
  if (b[0]?.t !== 'p') masalah.push('blok pertama harus paragraf (dateline ditempel di paragraf pertama)');
  if (isi >= 400 && ada('h2') < 2) masalah.push(`baru ${ada('h2')} subjudul H2; berita sepanjang ini butuh minimal 2`);
  if (!ada('ul', 'ol')) masalah.push('belum ada daftar berbutir atau bernomor untuk data, jadwal, atau langkah');
  if (!ada('quote', 'image', 'embed'))
    masalah.push('belum ada kutipan resmi, gambar di isi, atau embed; pakai minimal satu agar berita tidak monoton');
  let beruntun = 0;
  for (const [i, x] of b.entries()) {
    beruntun = x.t === 'p' ? beruntun + 1 : 0;
    if (beruntun === 5) masalah.push(`lima paragraf beruntun di blok ${i - 3} hingga ${i + 1}; selipkan subjudul, daftar, kutipan, atau gambar`);
    if (x.t === 'p' && jumlahKata(x.text) > 70) masalah.push(`paragraf blok ${i + 1} berisi ${jumlahKata(x.text)} kata (maks. 70)`);
    if ((x.t === 'h2' || x.t === 'h3') && ['h2', 'h3'].includes(b[i + 1]?.t))
      masalah.push(`subjudul blok ${i + 1} langsung diikuti subjudul lain`);
    if ((x.t === 'h2' || x.t === 'h3') && (x.text || '').length > 80) masalah.push(`subjudul blok ${i + 1} lebih dari 80 karakter`);
    if (x.t === 'quote' && !x.cite?.trim()) masalah.push(`kutipan blok ${i + 1} belum menyebut sumbernya (cite)`);
    if (x.t === 'quote' && /^["“'‘]|["”'’]$/.test((x.text || '').trim()))
      masalah.push(`kutipan blok ${i + 1} tidak perlu tanda kutip; situs menambahkannya sendiri`);
    if (x.t === 'image' && !(x.src && x.caption?.trim() && x.credit?.trim() && x.alt?.trim()))
      masalah.push(`gambar blok ${i + 1} butuh src, caption, kredit, dan alt`);
    if (x.t === 'image' && /\bgoogle\b/i.test(x.credit || '')) masalah.push(`gambar blok ${i + 1} berkredit Google: dilarang`);
    if (x.t === 'embed') {
      let host = '';
      try {
        const u = new URL(x.url);
        host = u.protocol === 'https:' ? u.hostname.replace(/^(www|m)\./, '') : '';
      } catch {}
      if (!HOST_EMBED.includes(host)) masalah.push(`embed blok ${i + 1} harus tautan https YouTube, X, Instagram, TikTok, Facebook, atau Threads`);
    }
    if (x.t === 'readalso' && !/^[a-z0-9]+(-[a-z0-9]+)*$/.test(x.slug || '')) masalah.push(`Baca Juga blok ${i + 1} butuh slug berita`);
  }
  if (ada('readalso') > 2) masalah.push(`${ada('readalso')} blok Baca Juga; cukup satu atau dua`);
  if (ada('image') > 3) masalah.push(`${ada('image')} gambar di isi; cukup satu sampai tiga`);
  return masalah;
}

// Saran yang tidak menggagalkan pemeriksaan.
export function saranBlok(a) {
  const b = a.blocks || [];
  const saran = [];
  if (!b.some((x) => x.t === 'readalso')) saran.push('tambahkan satu blok Baca Juga ke berita terkait yang sudah tayang');
  if (!b.some((x) => x.t === 'quote')) saran.push('kutipan resmi dari sumber primer membuat berita lebih hidup, bila tersedia');
  if (!b.some((x) => x.t === 'image' || x.t === 'embed'))
    saran.push('gambar kedua atau video resmi (embed YouTube) membantu pembaca, bila ada yang sah dipakai');
  return saran;
}

export function periksaGaya(a, { kataMin = 450, kataMaks = 1100 } = {}) {
  const blok = (a.blocks || []).filter((b) => b.t !== 'quote' && b.t !== 'readalso' && b.t !== 'embed');
  const teksIsi = blok.flatMap((b) => b.items || [b.text || '']);
  const semua = [a.title, a.lead, ...(a.facts || []), ...teksIsi, a.caption, a.credit, a.alt, a.meta_title, a.meta_desc]
    .filter(Boolean)
    .map(tanpaTautan);
  const gabung = semua.join('\n');
  const kalimatIsi = [a.lead, ...teksIsi].flatMap(kalimat);
  const kata = teksIsi.map(tanpaTautan).join(' ').split(/\s+/).filter(Boolean).length;
  const masalah = [];
  const tanda = [
    [/;/, 'titik koma (;)'],
    [/--/, 'tanda hubung ganda (--)'],
    [/[—–]/, 'em dash atau en dash'],
    [/…|\.\.\./, 'elipsis (...)'],
    [/[“”‘’]/, 'tanda kutip melengkung; pakai tanda kutip biasa'],
    [/[•→⇒✓✔★]/, 'simbol daftar atau panah'],
    [/\p{Extended_Pictographic}/u, 'emoji'],
    [/!/, 'tanda seru']
  ];
  for (const [re, nama] of tanda) if (re.test(gabung)) masalah.push(`ada ${nama}`);
  const tebal = teksIsi.join('\n').match(/\*\*[^*]+\*\*/g) || [];
  if (tebal.length) masalah.push(`ada ${tebal.length} huruf tebal di isi; redaksi tidak menebalkan teks berita`);
  const label = (a.blocks || [])
    .filter((b) => b.items)
    .flatMap((b) => b.items)
    .filter((i) => /^[^.:]{1,60}:\s/.test(tanpaTautan(i).replace(/\*\*/g, '')));
  if (label.length) masalah.push(`${label.length} butir daftar berpola "Label: isi"; tulis tiap butir sebagai kalimat utuh`);
  const panjang = kalimatIsi.filter((s) => s.split(/\s+/).length > 35);
  for (const s of panjang.slice(0, 3)) masalah.push(`kalimat lebih dari 35 kata: "${s.slice(0, 90)}..."`);
  const banyakKoma = kalimatIsi.filter((s) => jumlahKoma(s) >= 3);
  for (const s of banyakKoma.slice(0, 3)) masalah.push(`kalimat dengan ${jumlahKoma(s)} koma: "${s.slice(0, 90)}..."`);
  const rataKoma = kalimatIsi.reduce((n, s) => n + jumlahKoma(s), 0) / Math.max(1, kalimatIsi.length);
  if (rataKoma > 1) masalah.push(`rata-rata ${rataKoma.toFixed(2)} koma per kalimat (maks. 1,00)`);
  const kecil = gabung.toLowerCase();
  for (const f of FRASA_MESIN)
    if (new RegExp(`(^|[^\\p{L}])${f}([^\\p{L}]|$)`, 'u').test(kecil)) masalah.push(`frasa klise: "${f}"`);
  const ada = (f) => new RegExp(`(^|[^\\p{L}])${f}([^\\p{L}]|$)`, 'u').test(kecil);
  for (const f of WAKTU_RELATIF.filter(ada)) masalah.push(`waktu relatif "${f}"; tulis nama hari dan tanggal`);
  for (const f of FRASA_MEDIA.filter(ada)) masalah.push(`frasa sumber media "${f}"; fakta harus dari sumber primer`);
  const judul = (a.title || '').length,
    lead = tanpaTautan(a.lead).split(/\s+/).filter(Boolean).length;
  if (judul < 50 || judul > 100) masalah.push(`judul ${judul} karakter (wajar 60 hingga 90, batas 50 hingga 100)`);
  if (lead < 20 || lead > 60) masalah.push(`lead ${lead} kata (wajar 25 hingga 45, batas 20 hingga 60)`);
  const pembuka = teksIsi.map((t) => tanpaTautan(t).trim().split(/\s+/)[0]?.toLowerCase()).filter(Boolean);
  const ulang = Object.entries(pembuka.reduce((m, w) => ((m[w] = (m[w] || 0) + 1), m), {})).filter(
    ([w, n]) => n >= 3 && ['selain', 'sementara', 'menurut', 'adapun', 'kemudian', 'lalu'].includes(w)
  );
  for (const [w, n] of ulang) masalah.push(`${n} paragraf dibuka dengan "${w}"`);
  if (kata < kataMin) masalah.push(`isi ${kata} kata; minimal ${kataMin} kata agar informatif`);
  if (kata > kataMaks) masalah.push(`isi ${kata} kata; lebih dari ${kataMaks} kata biasanya berisi pengulangan`);
  const tautan = [a.source_url || "", ...JSON.stringify(a).matchAll(/\]\((https?:[^)\s]+)\)/g)].map((m) =>
    typeof m === 'string' ? m : m[1]
  );
  for (const u of tautan) {
    const d = u && domainMedia(u);
    if (d) masalah.push(`menautkan media lain (${d}); ganti dengan sumber primer atau buang fakta itu`);
  }
  return [...masalah, ...periksaBlok(a)];
}
