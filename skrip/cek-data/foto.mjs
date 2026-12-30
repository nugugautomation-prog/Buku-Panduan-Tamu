/* Membaca dan membersihkan keterangan tersembunyi di foto. Tanpa paket tambahan.
   JPG: semua keterangan dihapus, termasuk GPS, kecuali profil warna dan arah foto (supaya foto tidak miring).
   PNG, WEBP, SVG: hanya diperiksa. Hasilnya dilaporkan, tidak diubah. */
import zlib from 'node:zlib';
const GPS = /GPS(Latitude|Longitude|Position|Coordinates)|geo:lat|ICRBGPS/i;
/* Isi EXIF: apakah ada bagian GPS, dan arah fotonya */
function tiff(b) {
  const h = { gps: false, arah: 1, rusak: false };
  try { const le = b.toString('latin1', 0, 2) === 'II', u2 = i => le ? b.readUInt16LE(i) : b.readUInt16BE(i), u4 = i => le ? b.readUInt32LE(i) : b.readUInt32BE(i);
    if (u2(2) !== 42) throw 0; let p = u4(4), n = 0;
    while (p && n++ < 8) { const j = u2(p); for (let i = 0; i < j; i++) { const e = p + 2 + i * 12, t = u2(e); if (t === 0x8825) h.gps = true; if (t === 0x0112 && n === 1) { const a = u2(e + 8); if (a >= 1 && a <= 8) h.arah = a; } } p = u4(p + 2 + j * 12); } } catch { h.rusak = true; }
  return h;
}
const exif = b => tiff(b.toString('latin1', 0, 6) === 'Exif\0\0' ? b.subarray(6) : b);
/* Membagi JPG menjadi potongan sampai akhir gambar utama. Yang ada setelahnya bukan bagian foto. */
function potong(b) {
  if (b[0] !== 0xff || b[1] !== 0xd8) throw Error('bukan foto JPG'); const p = []; let i = 2;
  for (;;) {
    if (i + 1 >= b.length) throw Error('foto terpotong'); if (b[i] !== 0xff) throw Error('susunan foto rusak'); while (b[i + 1] === 0xff) i++;
    const m = b[i + 1]; if (m === 0xd9) return { p, akhir: i + 2 }; if (m === 0x01 || (m >= 0xd0 && m <= 0xd7)) { i += 2; continue; }
    if (i + 4 > b.length) throw Error('foto terpotong'); const l = b.readUInt16BE(i + 2); if (l < 2) throw Error('susunan foto rusak'); let j = i + 2 + l; if (j > b.length) throw Error('foto terpotong');
    if (m === 0xda) { while (j < b.length - 1 && !(b[j] === 0xff && b[j + 1] !== 0 && b[j + 1] !== 0xff && !(b[j + 1] >= 0xd0 && b[j + 1] <= 0xd7))) j++; if (j >= b.length - 1) throw Error('foto terpotong'); }
    p.push({ m, isi: b.subarray(i + 4, i + 2 + l), utuh: b.subarray(i, j) }); i = j;
  }
}
const icc = x => x.m === 0xe2 && x.isi.toString('latin1', 0, 11) === 'ICC_PROFILE', adobe = x => x.m === 0xee && x.isi.toString('latin1', 0, 5) === 'Adobe', jfif = x => x.m === 0xe0 && x.isi.toString('latin1', 0, 4) === 'JFIF';
const ket = x => (x.m >= 0xe0 && x.m <= 0xef || x.m === 0xfe) && !icc(x) && !adobe(x) && !jfif(x);
function arahSaja(n) { const b = Buffer.from('ffe100224578696600004d4d002a00000008000101120003000000010000000000000000', 'hex'); b.writeUInt16BE(n, 28); return b; }
export function bersihkanJpg(b) {
  const { p } = potong(b); let arah = 1; for (const x of p) if (x.m === 0xe1 && x.isi.toString('latin1', 0, 6) === 'Exif\0\0') { arah = exif(x.isi).arah; break; }
  const sisa = p.filter(x => !ket(x)).map(x => x.utuh); if (arah !== 1) sisa.splice(jfif(p[0] || {}) ? 1 : 0, 0, arahSaja(arah));
  const h = Buffer.concat([b.subarray(0, 2), ...sisa, Buffer.from([0xff, 0xd9])]), c = bacaKeterangan(h, '.jpg'); if (c.gps || c.lain.length || c.takTerbaca) throw Error('keterangan foto tidak berhasil dihapus'); return h;
}
/* gps: ada titik lokasi. lain: jenis keterangan lain. takTerbaca: ada keterangan yang tidak bisa dipastikan isinya. */
export function bacaKeterangan(b, ek) {
  const h = { gps: false, lain: [], takTerbaca: false }, cek = e => { if (e.gps) h.gps = true; if (e.rusak) h.takTerbaca = true; };
  if (ek === '.jpg' || ek === '.jpeg') {
    const { p, akhir } = potong(b); const kecil = arahSaja(1).length - 4;
    for (const x of p) if (ket(x)) { const e = x.m === 0xe1 && x.isi.toString('latin1', 0, 6) === 'Exif\0\0'; if (e) { const t = exif(x.isi); if (x.isi.length === kecil && !t.gps && !t.rusak) continue; cek(t); h.lain.push('EXIF'); } else { if (GPS.test(x.isi.toString('latin1'))) h.gps = true; h.lain.push(x.m === 0xe1 ? 'XMP' : x.m === 0xed ? 'IPTC' : x.m === 0xfe ? 'komentar' : `APP${x.m - 0xe0}`); } }
    const ekor = b.subarray(akhir); if (ekor.length) { h.lain.push('data tambahan di belakang foto'); let i = -1; while ((i = ekor.indexOf('Exif\0\0', i + 1, 'latin1')) >= 0) cek(exif(ekor.subarray(i))); if (GPS.test(ekor.toString('latin1'))) h.gps = true; }
  } else if (ek === '.png') {
    for (let i = 8; i + 12 <= b.length;) { const l = b.readUInt32BE(i), t = b.toString('latin1', i + 4, i + 8), d = b.subarray(i + 8, i + 8 + l); i += 12 + l;
      if (t === 'eXIf') { cek(exif(d)); h.lain.push('EXIF'); } else if (['tEXt', 'zTXt', 'iTXt'].includes(t)) { h.lain.push('tulisan tersembunyi'); let s = d.toString('latin1'); if (/^Raw profile type/i.test(s)) h.takTerbaca = true; const z = d.indexOf(0); if (t === 'zTXt' || (t === 'iTXt' && d[z + 1] === 1)) { try { const k = t === 'zTXt' ? z + 2 : d.indexOf(0, d.indexOf(0, z + 3) + 1) + 1; s = zlib.inflateSync(d.subarray(k), { maxOutputLength: 1e7 }).toString('latin1'); } catch { h.takTerbaca = true; } } if (GPS.test(s)) h.gps = true; }
      if (t === 'IEND') { if (i < b.length) { h.lain.push('data tambahan di belakang gambar'); h.takTerbaca = true; } break; } }
  } else if (ek === '.webp') {
    for (let i = 12; i + 8 <= b.length;) { const t = b.toString('latin1', i, i + 4), l = b.readUInt32LE(i + 4), d = b.subarray(i + 8, i + 8 + l); i += 8 + l + (l & 1); if (t === 'EXIF') { cek(exif(d)); h.lain.push('EXIF'); } if (t === 'XMP ') { h.lain.push('XMP'); if (GPS.test(d.toString('latin1'))) h.gps = true; } }
  } else if (ek === '.svg') { const s = b.toString('utf8'); if (GPS.test(s)) h.gps = true; if (/<metadata[\s>]/i.test(s)) h.lain.push('metadata SVG'); }
  h.lain = [...new Set(h.lain)]; return h;
}
/* SVG bisa berisi program. Yang seperti itu ditolak. */
export const svgBerbahaya = s => /<script|<foreignObject|\son\w+\s*=|javascript:|<!ENTITY|(href|src)\s*=\s*["']?\s*(https?:|\/\/|file:|data:text)|url\(\s*["']?\s*(https?:|\/\/|file:)|@import/i.test(s);
