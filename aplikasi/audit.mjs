/* Data menu Audit: DATA/_audit/<id>.json { rev, waktu, isi }. Terpisah dari isian tamu, jadi tidak pernah ikut tayang.
   isi null = sudah dihapus. Tandanya disimpan supaya HP lain ikut menghapus, dan isi terakhirnya disalin ke _audit/_terhapus. */
import fs from 'node:fs'; import path from 'node:path';
const ID = /^(v[a-z0-9]{6,30}|_saya)$/;
const objek = x => !!x && typeof x === 'object' && !Array.isArray(x);
export function bukaAudit(akar) {
  const dir = path.join(akar, '_audit'), alamat = id => path.join(dir, `${id}.json`);
  const tulis = (f, x) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f + '.tmp', JSON.stringify(x, null, 2) + '\n'); fs.renameSync(f + '.tmp', f); };
  function baca(id) {
    let t; try { t = fs.readFileSync(alamat(id), 'utf8'); } catch (e) { if (e.code === 'ENOENT') return null; throw e; }
    try { const x = JSON.parse(t); if (Number.isInteger(x.rev) && (x.isi === null || objek(x.isi))) return x; } catch { }
    return { rusak: true };
  }
  return {
    kenal: id => ID.test(id),
    /* Berkas rusak disebut, bukan dihilangkan. Kalau hilang, HP mengira datanya dihapus. */
    semua: () => Object.fromEntries((fs.existsSync(dir) ? fs.readdirSync(dir) : []).filter(n => n.endsWith('.json') && ID.test(n.slice(0, -5))).map(n => { const x = baca(n.slice(0, -5)); return [n.slice(0, -5), x.rusak ? x : { rev: x.rev, isi: x.isi }]; })),
    salah(id, isi) {
      if (isi === null) return id === '_saya' ? 'Nama tidak bisa dihapus' : '';
      if (!objek(isi) || typeof isi.nama !== 'string' || isi.nama.length > 120) return 'Data villa tidak dikenal';
      return id !== '_saya' && !isi.nama.trim() ? 'Nama villa kosong' : '';
    },
    /* Hanya ditulis bila pengirim sudah melihat versi terakhir. Kalau belum, versi terakhir dikirim balik. */
    simpan(id, dasar, isi) {
      const x = baca(id); if (x?.rusak) return { rusak: true };
      const rev = x?.rev || 0; if (dasar !== rev) return { bentrok: true, rev, isi: x?.isi ?? null };
      if (isi === null && x?.isi) tulis(path.join(dir, '_terhapus', `${id}-${Date.now()}.json`), x);
      tulis(alamat(id), { rev: rev + 1, waktu: new Date().toISOString(), isi }); return { rev: rev + 1 };
    },
    berkas: () => (fs.existsSync(dir) ? fs.readdirSync(dir) : []).filter(n => n.endsWith('.json')).map(n => [`_audit/${n}`, fs.readFileSync(path.join(dir, n))]),
  };
}
