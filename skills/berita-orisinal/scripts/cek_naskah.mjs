// Pemeriksa naskah: kolom wajib, tautan, gaya redaksi, dan frasa wawancara palsu.
// Pemakaian: node cek_naskah.mjs naskah.json [--rubrik "Nasional,Daerah,..."]
// naskah.json berisi satu objek berita atau array berita (format: references/format-naskah.md). Exit 1 bila ada masalah.
import { readFileSync } from 'node:fs';

const args = process.argv.slice(2);
const at = args.indexOf('--rubrik');
const rubrik = (
  at >= 0
    ? args[at + 1]
    : 'Nasional,Daerah,Sulawesi,Makassar,Politik,Hukum,Ekobis,Internasional,Teknologi,Pendidikan,Edukasi,' +
      'Kesehatan,Sosial,Agama,Budaya,Komunitas,Olahraga,Hiburan,Lifestyle,Pariwisata,Kuliner'
)
  .split(',')
  .map((s) => s.trim());
const file = args.find((a, i) => !a.startsWith('--') && (at < 0 || i !== at + 1));
if (!file) {
  console.error('pemakaian: node cek_naskah.mjs naskah.json [--rubrik "A,B,C"]');
  process.exit(2);
}

const plain = (t) =>
  String(t || '')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/\*/g, '');
const isUrl = (u) => {
  try {
    const { protocol, hostname } = new URL(u);
    return protocol === 'https:' && /\.[a-z]{2,}$/i.test(hostname); // tolak host tanpa titik seperti "https://a"
  } catch {
    return false;
  }
};
const words = (a) =>
  (a.blocks || [])
    .flatMap((b) => b.items || [b.text || ''])
    .map(plain)
    .join(' ')
    .split(/\s+/)
    .filter(Boolean).length;

const input = JSON.parse(readFileSync(file, 'utf8'));
let total = 0;
for (const a of Array.isArray(input) ? input : [input]) {
  const text = JSON.stringify(a);
  const body = JSON.stringify(a.blocks || []);
  const links = [...text.matchAll(/\]\((https?:[^)\s]+)\)/g)].map((m) => m[1]);
  const paragraphs = (a.blocks || []).filter((b) => b.t === 'p' && plain(b.text).trim().length >= 20).length;
  const n = words(a);
  const rules = [
    ['judul minimal 10 karakter', (a.title || '').trim().length >= 10],
    ['lead minimal 40 karakter', (a.lead || '').trim().length >= 40],
    ['dateline terisi dan huruf kapital', !!a.dateline?.trim() && a.dateline === a.dateline.toUpperCase()],
    ['minimal 2 paragraf', paragraphs >= 2],
    [`rubrik harus salah satu dari: ${rubrik.join(', ')}`, rubrik.includes(a.cat)],
    ['minimal 1 tag', (a.tags || []).length > 0],
    [
      'foto utama dengan caption, kredit, dan alt',
      !!((a.image || a.image_commons_url) && a.caption?.trim() && a.credit?.trim() && a.alt?.trim())
    ],
    ['sumber primer dengan tautan https', !!(a.source?.trim() && isUrl(a.source_url))],
    ['tepat 3 butir fakta', (a.facts || []).filter((f) => f?.trim()).length === 3],
    ['slug huruf kecil, angka, dan tanda hubung', /^[a-z0-9]+(-[a-z0-9]+)*$/.test(a.slug || '')],
    ['meta_title terisi, maksimal 60 karakter', !!a.meta_title && a.meta_title.length <= 60],
    ['meta_desc terisi, maksimal 160 karakter', !!a.meta_desc && a.meta_desc.length <= 160],
    ['tanpa em dash/en dash (pakai koma, titik, atau "hingga")', !/[—–]/.test(text)],
    ['judul tanpa tanda seru atau kata clickbait', !/!|\b(geger|viral|heboh|misteri|wow)\b/i.test(a.title || '')],
    ['foto bukan dari Google Images', !/\bgoogle\b/i.test(a.credit || '')],
    [
      'tanpa frasa wawancara yang tidak pernah terjadi',
      !/kepada (redaksi|wartawan kami)|dihubungi redaksi/i.test(body)
    ],
    [`minimal 250 kata (sekarang ${n})`, n >= 250]
  ];
  const bad = [
    ...rules.filter(([, ok]) => !ok).map(([k]) => k),
    ...links.filter((u) => !isUrl(u)).map((u) => 'tautan bukan https dengan domain lengkap: ' + u)
  ];
  total += bad.length;
  console.log(`${a.slug} | ${n} kata | ${links.length} tautan | ${bad.length ? 'MASALAH:' : 'lolos'}`);
  for (const b of bad) console.log('  - ' + b);
}
process.exit(total ? 1 : 0);
