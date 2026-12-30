/* Memisahkan data sesuai paket. Dipakai generator, cek-klien.mjs, dan qc-hasil.mjs, supaya aturannya tidak bisa berbeda. */
import fs from 'node:fs';
export const ATURAN = JSON.parse(fs.readFileSync(new URL('./paket.json', import.meta.url), 'utf8'));
export const obj = x => x !== null && typeof x === 'object' && !Array.isArray(x);
export const kosong = x => x == null || (typeof x === 'string' ? !x.trim() : Array.isArray(x) ? x.every(kosong) : obj(x) ? Object.values(x).every(kosong) : x === false);
export const bagianPaket = p => Object.hasOwn(ATURAN.paket, p || '') ? ATURAN.paket[p].bagian : null;
export const boleh = (k, paket) => { const b = bagianPaket(paket), d = Object.hasOwn(ATURAN.data, k) && ATURAN.data[k]; return !!(b && d && d.untuk.some(x => b.includes(x))); };
/* Data berisi yang tidak termasuk paket. Di paket Panduan Tamu, "whatsapp" masih dipakai bila waResepsionis kosong. */
export const diLuarPaket = V => Object.keys(ATURAN.data).filter(k => !boleh(k, V.paket) && !kosong(V[k]) && !(k === 'whatsapp' && boleh('waResepsionis', V.paket) && kosong(V.waResepsionis)));

function pangkas(x, bentuk, jalur, lapor) {
  if (x == null) return undefined;
  if (typeof bentuk === 'string') {
    if (bentuk === 'buang') { if (!kosong(x)) lapor.buang.push(jalur); return undefined; }
    if (bentuk === 'html') return undefined;
    if (bentuk === 'dwi' && obj(x)) { const y = {}; for (const [k, t] of Object.entries(x)) { if (k !== 'en' && k !== 'id') lapor.asing.push(`${jalur}.${k}`); else if (t == null) continue; else if (typeof t !== 'string') lapor.asing.push(`${jalur}.${k}`); else y[k] = t; } return y; }
    if (typeof x === 'object' || typeof x === 'function') { lapor.asing.push(jalur); return undefined; }
    if (bentuk === 'ya') { if (typeof x !== 'boolean') { lapor.asing.push(jalur); return undefined; } return x; }
    if ((bentuk === 'foto' || bentuk === 'gambar') && !kosong(x)) lapor.aset.push({ alamat: String(x), jalur, foto: bentuk === 'foto' });
    return x;
  }
  if (bentuk.daftar) { if (!Array.isArray(x)) { lapor.asing.push(jalur); return undefined; } return x.map((y, i) => pangkas(y, bentuk.daftar, `${jalur} nomor ${i + 1}`, lapor)).filter(y => y !== undefined); }
  if (!obj(x)) { lapor.asing.push(jalur); return undefined; }
  const y = {}; for (const [k, z] of Object.entries(x)) { if (!Object.hasOwn(bentuk, k)) { lapor.asing.push(`${jalur}.${k}`); continue; } const h = pangkas(z, bentuk[k], `${jalur}.${k}`, lapor); if (h !== undefined) y[k] = h; } return y;
}
/* Menghasilkan data baru dari daftar yang diizinkan. Data masuk tidak diubah. */
export function pisahkan(masuk) {
  const V = JSON.parse(JSON.stringify(masuk)), lapor = { asing: [], buang: [], aset: [], luar: diLuarPaket(V) }, hasil = {};
  if (typeof V.fotoUtama === 'string') V.fotoUtama = { foto: V.fotoUtama };
  if (obj(V.fasilitas)) { const a = V.fasilitas.en || [], b = V.fasilitas.id || []; V.fasilitas = Array.from({ length: Math.max(a.length, b.length) }, (_, i) => ({ en: a[i], id: b[i] })); }
  if (boleh('waResepsionis', V.paket) && !boleh('whatsapp', V.paket) && kosong(V.waResepsionis)) V.waResepsionis = V.whatsapp;
  for (const k of Object.keys(V)) if (!Object.hasOwn(ATURAN.data, k)) lapor.asing.push(k);
  for (const [k, d] of Object.entries(ATURAN.data)) if (boleh(k, V.paket)) { const h = pangkas(V[k], d.bentuk, k, lapor); if (h !== undefined) hasil[k] = h; }
  return { data: hasil, lapor };
}
export const tulisan = (x, a = []) => { if (typeof x === 'string') { if (x.trim()) a.push(x.trim()); } else if (x && typeof x === 'object') Object.values(x).forEach(y => tulisan(y, a)); return a; };
