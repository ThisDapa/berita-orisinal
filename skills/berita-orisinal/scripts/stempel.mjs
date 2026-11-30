// Catatan lolos pemeriksaan: <naskah>.lolos.json berisi sidik SHA-256 naskah untuk setiap pemeriksa yang lolos.
// Naskah yang diubah sesudah diperiksa otomatis dianggap belum diperiksa, karena sidiknya tidak cocok lagi.
// Pasangan Python: stempel.py (dipakai cek_kemiripan.py dan cek_fakta.py).
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, rmSync, writeFileSync } from 'node:fs';

export const PEMERIKSA = ['draf', 'kemiripan', 'fakta'];
export const sidik = (file) => createHash('sha256').update(readFileSync(file)).digest('hex');
const catatan = (file) => {
  const p = file + '.lolos.json';
  return { p, isi: existsSync(p) ? JSON.parse(readFileSync(p, 'utf8')) : {} };
};

export function catatLolos(file, nama, lolos) {
  const { p, isi } = catatan(file);
  if (lolos) isi[nama] = sidik(file);
  else delete isi[nama];
  if (Object.keys(isi).length) writeFileSync(p, JSON.stringify(isi, null, 2) + '\n');
  else rmSync(p, { force: true });
}

// Daftar pemeriksa yang belum lolos untuk isi naskah saat ini.
export function belumLolos(file) {
  const { isi } = catatan(file),
    s = sidik(file);
  return PEMERIKSA.filter((n) => isi[n] !== s);
}
