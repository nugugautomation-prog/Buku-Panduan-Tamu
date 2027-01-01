/* Halaman isian Panduan Tamu. Hanya untuk jaringan rumah atau Tailscale, jangan dibuka ke internet.
   Lingkungan: SANDI (wajib, minimal 10 huruf), DATA (folder data, di luar proyek), PORT (bawaan 8080). */
import http from 'node:http'; import fs from 'node:fs'; import crypto from 'node:crypto'; import path from 'node:path'; import zlib from 'node:zlib'; import { fileURLToPath } from 'node:url';
import { bukaData } from './data.mjs';
import { bukaAudit } from './audit.mjs';
import { lengkapiInggris } from './terjemah.mjs';
import { buatContoh } from './contoh.mjs';
import { cadangan } from './cadangan.mjs';
import { lihatOnline, onlinekan, balik, mati, hapus, jeda } from './online.mjs';
import { statusOnline } from './terbit.mjs';
import { bersihkanJpg } from '../skrip/cek-data/foto.mjs';
import { buatMasuk, halamanMasuk } from './masuk.mjs';
const DIR = path.dirname(fileURLToPath(import.meta.url));
const { SANDI = '', DATA = '', PORT = '8080' } = process.env;
if (SANDI.length < 10) { console.error('SANDI belum diisi atau terlalu pendek. Pakai minimal 10 huruf.'); process.exit(1); }
if (!DATA) { console.error('DATA belum diisi. Tulis folder tempat menyimpan data.'); process.exit(1); }
const data = bukaData(path.resolve(DATA)), audit = bukaAudit(path.resolve(DATA)), masuk = buatMasuk(SANDI);
/* Dibaca dari catatan di server saja, supaya daftar tampil cepat tanpa menghubungi Cloudflare. */
function keadaan(f, rusak) {
  if (rusak) return 'rusak';
  try { const s = statusOnline(f); return !s || s.takPasti && !s.aktif ? 'belum' : !s.aktif ? 'mati' : s.jeda ? 'jeda' : 'online'; } catch { return 'rusak'; }
}
class Tolak extends Error { constructor(status, pesan) { super(pesan); this.status = status; } }
export const JENIS = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css', '.json': 'application/json', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.webmanifest': 'application/manifest+json' };
/* Terbuka tanpa masuk: browser mengambil manifest dan ikon tanpa kue. Tidak ada data penginapan di dalamnya. */
const BEBAS = ['/manifest.webmanifest', '/sw.js', '/putus.html', '/ikon.svg', '/ikon-192.png', '/ikon-512.png', '/qrcode.js'];
/* Menu Audit juga terbuka tanpa masuk, supaya bisa disimpan di HP dan dibuka saat server mati. Isinya hanya alatnya; datanya tetap lewat sandi. */
const halamanAudit = () => fs.readFileSync(path.join(DIR, '..', 'alat-internal', 'index.html'), 'utf8').replace('<html lang="id">', '<html lang="id" data-server>');
const kirim = (res, status, isi = '', jenis = 'text/plain; charset=utf-8', lain = {}) => {
  /* Teks dipadatkan supaya cepat di HP. Foto sudah padat. */
  if (isi.length > 1400 && /^text\/|json|svg/.test(jenis) && /\bgzip\b/.test(res.req.headers['accept-encoding'] || '')) { isi = zlib.gzipSync(isi); lain = { ...lain, 'content-encoding': 'gzip', vary: 'accept-encoding' }; }
  res.writeHead(status, { 'content-type': jenis, 'x-content-type-options': 'nosniff', 'cache-control': 'no-store', 'referrer-policy': 'same-origin', ...lain }); res.end(isi);
};
const json = (res, status, x) => kirim(res, status, JSON.stringify(x), 'application/json');
/* Nama foto acak dan isinya tidak pernah diganti, jadi boleh disimpan selamanya di HP. */
const SIMPAN = { 'cache-control': 'private, max-age=31536000, immutable' };
const berkas = (res, f, lain) => { if (!fs.existsSync(f) || !fs.statSync(f).isFile()) throw new Tolak(404, 'Tidak ada'); kirim(res, 200, fs.readFileSync(f), JENIS[path.extname(f).toLowerCase()] || 'application/octet-stream', lain); };
function badan(req, batas) {
  return new Promise((ya, tidak) => {
    const p = []; let n = 0, lebih = false;
    req.on('data', x => { n += x.length; if (n > batas) lebih = true; else p.push(x); });
    req.on('end', () => lebih ? tidak(new Tolak(413, 'Kiriman terlalu besar')) : ya(Buffer.concat(p))); req.on('error', tidak);
  });
}
async function isiJson(req, batas = 1_000_000) {
  if (!/^application\/json\b/.test(req.headers['content-type'] || '')) throw new Tolak(415, 'Harus JSON');
  const b = await badan(req, batas); let x; try { x = JSON.parse(b.toString('utf8')); } catch { throw new Tolak(400, 'JSON rusak'); }
  if (!x || typeof x !== 'object' || Array.isArray(x)) throw new Tolak(400, 'Isian tidak dikenal'); return x;
}
async function layani(req, res) {
  let jalur; try { jalur = decodeURIComponent(req.url.split('?')[0]); } catch { throw new Tolak(400, 'Alamat rusak'); }
  const cara = req.method, bagian = jalur.split('/').slice(1);
  if (bagian.some(x => x === '..' || x.includes('\\') || x.includes('\0'))) throw new Tolak(400, 'Alamat tidak dikenal');
  if (cara !== 'GET') { const asal = req.headers.origin; if (asal) { let h = ''; try { h = new URL(asal).host; } catch { } if (h !== req.headers.host) throw new Tolak(403, 'Kiriman dari situs lain ditolak'); } }
  if (jalur === '/masuk' && cara === 'POST') { const r = masuk.coba(req, (await isiJson(req, 2000)).sandi); return kirim(res, r.status, '', undefined, r.kue ? { 'set-cookie': r.kue } : {}); }
  if (jalur === '/' && cara === 'GET') return masuk.sah(req) ? berkas(res, path.join(DIR, 'publik', 'index.html')) : kirim(res, 200, halamanMasuk, JENIS['.html']);
  if (BEBAS.includes(jalur) && cara === 'GET') return berkas(res, path.join(DIR, 'publik', jalur.slice(1)));
  if (jalur === '/audit' && cara === 'GET') return kirim(res, 200, halamanAudit(), JENIS['.html']);
  if (!masuk.sah(req)) throw new Tolak(401, 'Masuk dulu');
  if (jalur === '/keluar' && cara === 'POST') return kirim(res, 204, '', undefined, { 'set-cookie': masuk.keluar(req) });
  if (['/isian.js', '/bantuan.js', '/kartu.js', '/warna.js'].includes(jalur) && cara === 'GET') return berkas(res, path.join(DIR, 'publik', jalur.slice(1)));
  if (jalur === '/cadangan.zip' && cara === 'GET') return kirim(res, 200, cadangan(data, audit.berkas()), 'application/zip', { 'content-disposition': `attachment; filename="cadangan-panduan-tamu-${new Date().toISOString().slice(0, 10)}.zip"` });
  if (jalur === '/api-audit' && cara === 'GET') return json(res, 200, audit.semua());
  if (bagian[0] === 'api-audit' && bagian.length === 2 && cara === 'PUT') {
    const id = bagian[1]; if (!audit.kenal(id)) throw new Tolak(404, 'Tidak ada');
    const { dasar, isi } = await isiJson(req); if (!Number.isInteger(dasar) || dasar < 0 || isi === undefined) throw new Tolak(400, 'Kiriman tidak lengkap');
    const s = audit.salah(id, isi); if (s) throw new Tolak(400, s);
    const h = audit.simpan(id, dasar, isi); if (h.rusak) throw new Tolak(422, 'Berkas audit di server rusak. Jangan ditimpa.');
    return json(res, h.bentrok ? 409 : 200, h);
  }
  if (jalur === '/api/penginapan') {
    if (cara === 'GET') return json(res, 200, data.daftar().map(({ rusak, ...x }) => ({ ...x, keadaan: keadaan(data.folder(x.slug), rusak) })));
    if (cara === 'POST') { const { nama } = await isiJson(req); if (typeof nama !== 'string' || !nama.trim() || nama.length > 80) throw new Tolak(400, 'Isi nama penginapan, paling banyak 80 huruf'); return json(res, 201, { slug: data.buat(nama) }); }
  }
  if (bagian[0] === 'api' && bagian.length === 2) {
    const [, slug] = bagian; if (!data.folder(slug)) throw new Tolak(404, 'Penginapan tidak ada');
    if (cara === 'GET') return json(res, 200, data.baca(slug));
    if (cara === 'PUT') { const isian = await isiJson(req); if (typeof isian.nama !== 'string' || !isian.nama.trim()) throw new Tolak(400, 'Nama penginapan kosong'); /* Disimpan dulu, baru diterjemahkan. Isian tidak hilang walaupun terjemahan gagal. */
      data.simpan(slug, isian); const peringatan = await lengkapiInggris(isian); data.simpan(slug, isian); return json(res, 200, { isian, peringatan }); }
  }
  if (bagian[0] === 'api' && bagian.length === 3 && bagian[2] === 'foto' && cara === 'POST') {
    const f = data.folder(bagian[1]); if (!f) throw new Tolak(404, 'Penginapan tidak ada');
    if (req.headers['content-type'] !== 'image/jpeg') throw new Tolak(415, 'Harus foto JPG');
    let isi = await badan(req, 3_000_000); try { isi = bersihkanJpg(isi); } catch { throw new Tolak(400, 'Berkas itu bukan foto JPG yang utuh'); }
    const alamat = `assets/foto/${crypto.randomBytes(8).toString('hex')}.jpg`; fs.mkdirSync(path.join(f, 'assets', 'foto'), { recursive: true }); fs.writeFileSync(path.join(f, alamat), isi, { flag: 'wx' });
    return json(res, 201, { alamat });
  }
  if (bagian[0] === 'api' && bagian.length === 4 && bagian[2] === 'kecil' && cara === 'POST') {
    const f = data.folder(bagian[1]), nama = bagian[3]; if (!f || !/^[a-f0-9]{16}\.jpg$/.test(nama) || !fs.existsSync(path.join(f, 'assets', 'foto', nama))) throw new Tolak(404, 'Tidak ada');
    if (req.headers['content-type'] !== 'image/jpeg') throw new Tolak(415, 'Harus foto JPG');
    let isi = await badan(req, 300_000); try { isi = bersihkanJpg(isi); } catch { throw new Tolak(400, 'Berkas itu bukan foto JPG yang utuh'); }
    fs.mkdirSync(path.join(f, 'kecil'), { recursive: true }); fs.writeFileSync(path.join(f, 'kecil', nama), isi);
    return kirim(res, 204);
  }
  if (bagian[0] === 'api' && bagian.length === 3 && bagian[2] === 'contoh' && cara === 'POST') {
    await isiJson(req, 2000); const f = data.folder(bagian[1]); if (!f) throw new Tolak(404, 'Penginapan tidak ada');
    return json(res, 200, await buatContoh(f, data.baca(bagian[1])));
  }
  if (bagian[0] === 'api' && bagian.length === 3 && bagian[2] === 'hapus' && cara === 'POST') {
    const slug = bagian[1], f = data.folder(slug); if (!f) throw new Tolak(404, 'Penginapan tidak ada');
    const { setuju } = await isiJson(req, 2000), nama = data.baca(slug).nama;
    if (typeof setuju !== 'string' || setuju.trim() !== nama.trim()) return json(res, 200, { berhasil: false, pesan: ['Nama yang diketik tidak sama. Tidak ada yang dihapus.'] });
    return json(res, 200, await hapus(f, slug, () => data.singkirkan(slug)));
  }
  if (bagian[0] === 'api' && bagian[2] === 'online' && bagian.length <= 4) {
    const [, slug, , aksi] = bagian, f = data.folder(slug); if (!f) throw new Tolak(404, 'Penginapan tidak ada');
    if (cara === 'GET' && !aksi) return json(res, 200, await lihatOnline(f, slug, data.baca(slug)));
    if (cara === 'POST') {
      const x = await isiJson(req, 2000);
      if (!aksi) return json(res, 200, await onlinekan(f, slug, data.baca(slug), x.setuju));
      if (aksi === 'kembali') return json(res, 200, await balik(f, slug));
      if (aksi === 'matikan') return json(res, 200, await mati(f, slug));
      if (aksi === 'jeda') return json(res, 200, await jeda(f, slug, data.baca(slug)));
    }
  }
  if (bagian[0] === 'contoh' && bagian.length >= 3 && cara === 'GET') {
    const f = data.folder(bagian[1]); if (!f) throw new Tolak(404, 'Belum ada contoh');
    const web = path.join(f, 'contoh', 'web'), tuju = path.join(web, bagian.slice(2).join('/') || 'index.html');
    if (!tuju.startsWith(web + path.sep)) throw new Tolak(404, 'Tidak ada');
    return berkas(res, tuju);
  }
  if (bagian[0] === 'foto' && bagian.length === 3 && cara === 'GET') {
    const f = data.folder(bagian[1]); if (!f || !/^[a-f0-9]{16}\.jpg$/.test(bagian[2])) throw new Tolak(404, 'Tidak ada');
    const asli = path.join(f, 'assets', 'foto', bagian[2]);
    if (req.url.split('?')[1] !== 'kecil') return berkas(res, asli, SIMPAN);
    /* Belum ada versi kecilnya: kirim yang asli tanpa disimpan, supaya nanti yang kecil yang terpakai. */
    const kecil = path.join(f, 'kecil', bagian[2]);
    return fs.existsSync(kecil) ? berkas(res, kecil, SIMPAN) : berkas(res, asli);
  }
  throw new Tolak(404, 'Tidak ada');
}
/* Penolakan dikirim setelah kiriman habis dibaca. Kalau tidak, pengirim melihat sambungan putus, bukan pesannya. */
function gagal(req, res, e) {
  if (!e.status) console.error(e);
  const jawab = () => res.headersSent ? res.end() : kirim(res, e.status || 500, e.status ? e.message : 'Ada kesalahan di server. Lihat catatan server.');
  if (req.complete) return jawab(); req.on('end', jawab); req.resume();
}
const server = http.createServer((req, res) => layani(req, res).catch(e => gagal(req, res, e)));
server.listen(+PORT, () => console.log(`Siap di http://localhost:${server.address().port}`));
