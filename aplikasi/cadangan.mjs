/* Cadangan: satu ZIP berisi isian, foto, dan catatan online tiap penginapan, ditambah data audit. Hasil susunan (contoh, jeda) tidak ikut karena bisa dibuat ulang. */
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib';
function zip(berkas) {
  const lokal = [], pusat = [], t = new Date(); let letak = 0;
  const jam = t.getHours() << 11 | t.getMinutes() << 5 | t.getSeconds() >> 1, tanggal = (t.getFullYear() - 1980) << 9 | (t.getMonth() + 1) << 5 | t.getDate();
  for (const [nama, isi] of berkas) {
    const n = Buffer.from(nama), padat = zlib.deflateRawSync(isi), h = Buffer.alloc(30), c = Buffer.alloc(46);
    h.writeUInt32LE(0x04034b50, 0); h.writeUInt16LE(20, 4); h.writeUInt16LE(0x0800, 6); h.writeUInt16LE(8, 8); h.writeUInt16LE(jam, 10); h.writeUInt16LE(tanggal, 12);
    h.writeUInt32LE(zlib.crc32(isi), 14); h.writeUInt32LE(padat.length, 18); h.writeUInt32LE(isi.length, 22); h.writeUInt16LE(n.length, 26);
    c.writeUInt32LE(0x02014b50, 0); c.writeUInt16LE(20, 4); h.copy(c, 6, 4, 30); c.writeUInt32LE(letak, 42);
    lokal.push(h, n, padat); pusat.push(c, n); letak += 30 + n.length + padat.length;
  }
  const daftar = Buffer.concat(pusat), akhir = Buffer.alloc(22);
  akhir.writeUInt32LE(0x06054b50, 0); akhir.writeUInt16LE(berkas.length, 8); akhir.writeUInt16LE(berkas.length, 10); akhir.writeUInt32LE(daftar.length, 12); akhir.writeUInt32LE(letak, 16);
  return Buffer.concat([...lokal, daftar, akhir]);
}
export function cadangan(data, lain = []) {
  const berkas = [...lain];
  for (const { slug } of data.daftar()) {
    const f = data.folder(slug), foto = path.join(f, 'assets', 'foto');
    const nama = ['isian.json', 'online.json', ...(fs.existsSync(foto) ? fs.readdirSync(foto).map(x => `assets/foto/${x}`) : [])];
    for (const n of nama) if (fs.existsSync(path.join(f, n))) berkas.push([`${slug}/${n}`, fs.readFileSync(path.join(f, n))]);
  }
  return zip(berkas);
}
