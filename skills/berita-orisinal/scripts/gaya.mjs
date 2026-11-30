// Aturan gaya redaksi yang dipakai cek_naskah.mjs: tanda baca, kepadatan koma, frasa khas tulisan mesin, huruf tebal,
// panjang naskah, dan tautan ke media lain. Kutipan resmi (blok quote) tidak diperiksa karena harus sama persis dengan sumbernya.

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

// Portal dan kantor berita. Naskah tidak menautkan media lain: fakta diambil dari sumber primer.
export const MEDIA_LAIN = [
  'detik.com', 'kompas.com', 'kompas.id', 'kompas.tv', 'kompasiana.com', 'cnnindonesia.com', 'cnbcindonesia.com',
  'tempo.co', 'tribunnews.com', 'liputan6.com', 'okezone.com', 'sindonews.com', 'republika.co.id', 'jpnn.com',
  'kumparan.com', 'viva.co.id', 'fajar.co.id', 'antaranews.com', 'idntimes.com', 'suara.com', 'merdeka.com',
  'inews.id', 'katadata.co.id', 'bisnis.com', 'kontan.co.id', 'mediaindonesia.com', 'jawapos.com', 'rakyatku.com',
  'terkini.id', 'herald.id', 'tirto.id', 'beritasatu.com', 'metrotvnews.com', 'tvonenews.com', 'rri.co.id',
  'tvrinews.com', 'mediasulsel.com', 'news.google.com', 'msn.com', 'yahoo.com'
];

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
  const pembuka = teksIsi.map((t) => tanpaTautan(t).trim().split(/\s+/)[0]?.toLowerCase()).filter(Boolean);
  const ulang = Object.entries(pembuka.reduce((m, w) => ((m[w] = (m[w] || 0) + 1), m), {})).filter(
    ([w, n]) => n >= 3 && ['selain', 'sementara', 'menurut', 'adapun', 'kemudian', 'lalu'].includes(w)
  );
  for (const [w, n] of ulang) masalah.push(`${n} paragraf dibuka dengan "${w}"`);
  if (kata < kataMin) masalah.push(`isi ${kata} kata; minimal ${kataMin} kata agar informatif`);
  if (kata > kataMaks) masalah.push(`isi ${kata} kata; lebih dari ${kataMaks} kata biasanya berisi pengulangan`);
  const tautan = [a.source_url, ...JSON.stringify(a).matchAll(/\]\((https?:[^)\s]+)\)/g)].map((m) =>
    typeof m === 'string' ? m : m[1]
  );
  for (const u of tautan) {
    const d = u && domainMedia(u);
    if (d) masalah.push(`menautkan media lain (${d}); ganti dengan sumber primer atau buang fakta itu`);
  }
  return masalah;
}
