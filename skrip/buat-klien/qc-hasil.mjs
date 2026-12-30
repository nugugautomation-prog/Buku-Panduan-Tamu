/* Memeriksa folder klien buatan generator. Membaca isi berkasnya, bukan tampilannya. Tidak mengubah apa pun.

     node skrip/buat-klien/qc-hasil.mjs FOLDER-KLIEN
     node skrip/buat-klien/qc-hasil.mjs FOLDER-KLIEN --bahan FOLDER-BAHAN

   Dengan --bahan, setiap tulisan milik produk yang tidak dibeli ikut dicari di semua berkas hasil.
   Kode keluar 1 bila ada ERROR. */
import fs from 'node:fs';import path from 'node:path';import os from 'node:os';import crypto from 'node:crypto';import { fileURLToPath } from 'node:url';
import { ATURAN, pisahkan, bagianPaket, boleh, diLuarPaket, tulisan, kosong } from './pisah.mjs';
import { periksaFolder, jumlah, daftarHasil, nomorWa, hapusKode, alamatSah } from '../cek-data/cek-klien.mjs';
import { bacaKeterangan } from '../cek-data/foto.mjs';
export const AKAR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
export const sidik = b => 'sha256:' + crypto.createHash('sha256').update(b).digest('hex');
export const urutkan = x => JSON.stringify(x, (k, v) => v && typeof v === 'object' && !Array.isArray(v) ? Object.fromEntries(Object.keys(v).sort().map(a => [a, v[a]])) : v);
export const POLA_ID = /^hd-[0-9a-hjkmnp-tv-z]{16}$/;
export const isiManifest = (V, x) => { const b = bagianPaket(V.paket); return { skema: 1, idInstalasi: x.id, nama: V.nama, paket: V.paket, namaPaket: ATURAN.paket[V.paket].nama, fitur: b.map(k => ATURAN.bagian[k].fitur), versiTemplate: x.versi.template, versiGenerator: x.versi.generator, dibuat: x.waktu, sidikKonfigurasi: sidik(urutkan(V)), sidikTemplate: x.sidikTemplate, berkas: x.berkas }; };
/* Daftar semua isi folder. Pintasan (symlink) dicatat terpisah karena tidak boleh ada. */
export function telusuri(d, awal = '') { const b = [], p = [], f = []; for (const e of fs.readdirSync(path.join(d, awal), { withFileTypes: true })) { const n = awal ? `${awal}/${e.name}` : e.name; if (e.isSymbolicLink()) p.push(n); else if (e.isDirectory()) { f.push(n); const x = telusuri(d, n); b.push(...x.berkas); p.push(...x.pintasan); f.push(...x.folder); } else b.push(n); } return { berkas: b.sort(), pintasan: p, folder: f }; }
const TEKS = /\.(html|js|json|md|svg|txt|css)$/i, atribut = (t, a) => { const m = new RegExp(`\\s${a}\\s*=\\s*"([^"]*)"`, 'i').exec(t); return m ? hapusKode(m[1]) : null; };
export const NAMA_CEK = ['Susunan folder', 'Paket sesuai pilihan', 'Data yang tidak dibeli tidak ada', 'Gambar sesuai paket', 'Metadata ditulis di HTML', 'Tidak ada nama atau gambar contoh', 'Tidak ada rahasia yang dikenali polanya', 'Tidak ada alamat folder PC', 'Tidak ada alat internal', 'Manifest sesuai isi sebenarnya', 'Sidik jari berkas cocok', 'Semua gambar yang disebut tersedia', 'Status dan keterangan foto', 'Tidak ada menu ke produk yang tidak dibeli', 'Tidak bergantung pada proyek induk', 'Isi data klien'];

export function periksaHasil(folder, { bahan = null, dasar = '', jalur = [], lengkap = true } = {}) {
  const hasil = [], buka = new Set(); let no = 0, V, M;
  const catat = (t, isi, saran = '') => hasil.push({ t, no, di: NAMA_CEK[no - 1], isi, saran }), ERROR = (...a) => catat('ERROR', ...a);
  const cek = (n, f) => { no = n; try { f(); buka.add(n); } catch (e) { ERROR(`Tidak bisa diperiksa: ${e.message}`); } };
  const web = path.join(folder, 'web'); let isi = { berkas: [], pintasan: [], folder: [] }, teks = {}, html = '', luar = [];
  const selesai = () => ({ hasil, V, M, cek: NAMA_CEK.map((nama, i) => ({ no: i + 1, nama, lolos: buka.has(i + 1) && !hasil.some(x => x.no === i + 1 && x.t === 'ERROR') })) });
  cek(1, () => {
    if (!fs.existsSync(folder) || !fs.statSync(folder).isDirectory()) return ERROR(`Folder "${path.basename(folder)}" tidak ditemukan`);
    const ada = fs.readdirSync(folder), perlu = ['web', 'manifest.json', ...(lengkap ? ['laporan-qc.md', 'catatan-alat.json'] : [])];
    for (const x of perlu) if (!ada.includes(x)) ERROR(`"${x}" tidak ada`, x === 'manifest.json' ? 'Folder ini belum selesai dibuat atau bukan buatan generator' : ''); for (const x of ada) if (!perlu.includes(x)) ERROR(`"${x}" bukan bagian folder klien`);
    if (!ada.includes('web')) return; luar = perlu.filter(x => x !== 'web' && ada.includes(x)); for (const x of [...luar, 'web']) if (fs.lstatSync(path.join(folder, x)).isSymbolicLink()) ERROR(`"${x}" berupa pintasan`); isi = telusuri(web); for (const x of isi.pintasan) ERROR(`"web/${x}" berupa pintasan`);
    for (const x of isi.berkas) if (!/^(index\.html|villa\.js|assets\/.+\.(jpe?g|png|webp|svg|ico))$/i.test(x)) ERROR(`"web/${x}" tidak boleh ikut tayang`); for (const x of ['index.html', 'villa.js']) if (!isi.berkas.includes(x)) ERROR(`"web/${x}" tidak ada`);
    for (const x of isi.berkas) if (TEKS.test(x)) teks['web/' + x] = fs.readFileSync(path.join(web, x), 'utf8'); for (const x of luar) teks[x] = fs.readFileSync(path.join(folder, x), 'utf8'); html = teks['web/index.html'] || '';
  });
  if (!isi.berkas.includes('villa.js') || !html) return selesai();
  const dalam = periksaFolder(web, 'hasil'); V = dalam.V;
  try { M = JSON.parse(teks['manifest.json']); if (!M || typeof M !== 'object') M = null; } catch { M = null; }
  if (!V || !bagianPaket(V.paket)) { no = 16; hasil.push(...dalam.hasil.map(x => ({ ...x, no: 16 }))); return selesai(); }
  const B = bagianPaket(V.paket), { data, lapor } = pisahkan(V), semua = Object.entries(teks), polos = Object.entries(teks).filter(([k]) => k.startsWith('web/'));
  cek(2, () => { if (!M) return ERROR('Manifest tidak bisa dibaca'); if (M.paket !== V.paket) ERROR(`Manifest menulis "${M.paket}", tetapi datanya "${V.paket}"`); if (bahan && bahan.paket !== V.paket) ERROR(`Bahan menulis "${bahan.paket}", tetapi hasilnya "${V.paket}"`); });
  cek(3, () => {
    for (const k of Object.keys(V)) if (!Object.hasOwn(ATURAN.data, k)) ERROR(`"${k}" tidak dikenal`); else if (!boleh(k, V.paket)) ERROR(`Bagian "${k}" ada di villa.js, padahal di luar paket`); for (const k of lapor.asing) if (Object.hasOwn(V, k) === false) ERROR(`"${k}" tidak dikenal`);
    if (urutkan(data) !== urutkan(V)) ERROR('villa.js memuat data di luar daftar yang diizinkan');
    const js = teks['web/villa.js'], m = /^\/\*[^*]*\*\/\nconst VILLA = (\{[\s\S]*\});\n$/.exec(js); let j; try { j = m && JSON.parse(m[1]); } catch {} if (!j || urutkan(j) !== urutkan(V)) ERROR('villa.js memuat catatan atau kode tambahan', 'Berkas ini harus dibuat generator, bukan disalin dari bahan');
    if (!bahan) { hasil.push({ t: 'INFO', no, di: NAMA_CEK[no - 1], isi: 'Diperiksa dari nama bagiannya. Isi tulisannya tidak dibandingkan dengan bahan', saran: 'Tambahkan --bahan untuk pemeriksaan penuh' }); return; }
    /* Setiap tulisan yang hanya dimiliki produk lain dicari di semua berkas hasil */
    const sah = (urutkan(V) + JSON.stringify(bahan.metadata || {}) + dasar + ATURAN.paket[V.paket].nama).toLowerCase(), rahasia = new Set(); for (const k of diLuarPaket(bahan)) for (const s of tulisan(bahan[k])) { rahasia.add(s); const n = /wa|tel|whats/i.test(k) && nomorWa(s); if (n) rahasia.add(n); }
    for (const s of rahasia) if (s.length >= 4) { const bentuk = [s, JSON.stringify(s).slice(1, -1)].map(x => x.toLowerCase()); if (bentuk.some(x => sah.includes(x))) continue; for (const [n, t] of semua) if (bentuk.some(x => t.toLowerCase().includes(x) || hapusKode(t).toLowerCase().includes(x))) ERROR(`Tulisan milik produk lain ditemukan di ${n}: "${s.slice(0, 30)}"`); }
  });
  const dipakai = new Set(lapor.aset.map(x => x.alamat)), og = /<meta property="og:image" content="([^"]*)"/.exec(html)?.[1], kanon = /<link rel="canonical" href="([^"]*)"/.exec(html)?.[1], alamat = kanon ? hapusKode(kanon).replace(/\/$/, '') : '';
  const ogU = og ? hapusKode(og) : '', ogLokal = ogU && alamat && ogU.startsWith(alamat + '/') ? decodeURIComponent(ogU.slice(alamat.length + 1)) : ''; if (ogLokal) dipakai.add(ogLokal);
  cek(4, () => { for (const x of isi.berkas) if (x.startsWith('assets/') && !dipakai.has(x)) ERROR(`"web/${x}" tidak dipakai oleh paket ini`); if (bahan) { const sahA = new Set([...pisahkan({ ...bahan, paket: V.paket }).lapor.aset.map(x => x.alamat), ogLokal]); for (const x of isi.berkas) if (x.startsWith('assets/') && !sahA.has(x)) ERROR(`"web/${x}" bukan gambar paket ini`); } });
  cek(5, () => {
    const L = V.bahasaUtama === 'id' ? 'id' : 'en', buka = /<html([^>]*)>/i.exec(html)?.[1] || '', kepala = html.slice(0, html.search(/<\/head>|<style>/i)); if (atribut(buka, 'lang') !== L) ERROR(`Bahasa dokumen seharusnya "${L}"`); if (!/\sdata-statis\b/.test(buka)) ERROR('Penanda metadata statis tidak ada');
    const jml = r => (html.match(r) || []).length, satu = (n, r, wajib = true) => { const m = kepala.match(r) || []; if (m.length > 1 || (wajib && !m.length)) ERROR(`${n} ${m.length ? 'tertulis lebih dari sekali' : 'tidak ada'}`); const x = m[0] ? atribut(m[0], 'content') ?? atribut(m[0], 'href') : null; if (m[0] && !x?.trim()) ERROR(`${n} kosong`); return x; };
    const j = hapusKode(/<title>([^<]*)<\/title>/.exec(kepala)?.[1] || '').trim(); if (!j) ERROR('Judul kosong'); if (jml(/<title>/g) !== 1) ERROR('Judul tertulis lebih dari sekali');
    satu('Deskripsi', /<meta name="description"[^>]*>/g); satu('og:title', /<meta property="og:title"[^>]*>/g); satu('og:description', /<meta property="og:description"[^>]*>/g); if (satu('og:site_name', /<meta property="og:site_name"[^>]*>/g) !== V.nama) ERROR('og:site_name bukan nama klien');
    satu('og:image', /<meta property="og:image"[^>]*>/g, false); const c = satu('Alamat kanonis', /<link rel="canonical"[^>]*>/g, false); if (c && alamatSah(c) === null) ERROR('Alamat kanonis tidak benar'); if (!c) catat('WARNING', 'Alamat kanonis belum ada karena domain belum diisi', 'Isi metadata.alamat di bahan, lalu buat ulang');
    const ik = satu('Favicon', /<link rel="icon"[^>]*>/g, false); if ((ik || '') !== (V.tema?.favicon || '')) ERROR('Favicon tidak sama dengan data');
  });
  cek(6, () => { for (const c of ATURAN.namaContoh) for (const [n, t] of semua) if (n !== 'laporan-qc.md' && hapusKode(t).toLowerCase().includes(c.toLowerCase())) ERROR(`"${c}" masih ada di ${n}`); for (const x of isi.berkas) if (ATURAN.sidikGambarContoh.includes(sidik(fs.readFileSync(path.join(web, x))).slice(7))) ERROR(`"web/${x}" adalah gambar contoh bawaan proyek`); if (/<!--contoh-->|\/\*contoh\*\//.test(html)) ERROR('Ilustrasi contoh masih ada di HTML'); });
  cek(7, () => { const P = JSON.parse(fs.readFileSync(path.join(AKAR, 'skrip/cek-data/pola.json'), 'utf8')); for (const [n, t] of semua) for (const p of P) { if (p.kontak && !n.startsWith('manifest')) continue; const s = n === 'manifest.json' ? t.replace(/"(sidik\w*|idInstalasi)": "[^"]*"/g, '') : t; if (new RegExp(p.pola, p.abaikanHurufBesar ? 'i' : '').test(s)) ERROR(`Kemungkinan ${p.jenis} di ${n}. Isinya tidak ditampilkan di sini`); } });
  cek(8, () => { const J = [...jalur, AKAR, os.homedir()].filter(x => x && x.length > 3).flatMap(x => [x, x.replace(/\\/g, '/'), JSON.stringify(x).slice(1, -1)]); for (const [n, t] of semua) { if (n === 'catatan-alat.json') continue; if (/file:\/\/|(^|[\s"'(=])\/(home|Users|mnt|tmp|root|var)\/[^\s"']|[^a-z][a-z]:\\{1,2}[a-z0-9_]/i.test(t) || J.some(x => t.includes(x))) ERROR(`Alamat folder PC ditemukan di ${n}`); } });
  cek(9, () => { for (const [n, t] of polos) if (/audit-villa|Alat Villa Siap Tamu|qrcode\(0|HASIL CEK \$|catatan-instalasi/.test(t)) ERROR(`Bagian alat internal ditemukan di ${n}`); });
  const daftar = isi.berkas.map(n => { const b = fs.readFileSync(path.join(web, n)); return { nama: n, ukuran: b.length, sidik: sidik(b) }; });
  cek(10, () => {
    if (!M) return ERROR('Manifest tidak bisa dibaca'); const h = isiManifest(V, { id: M.idInstalasi, versi: { template: M.versiTemplate, generator: M.versiGenerator }, waktu: M.dibuat, sidikTemplate: M.sidikTemplate, berkas: M.berkas });
    for (const k of new Set([...Object.keys(h), ...Object.keys(M)])) if (urutkan(h[k]) !== urutkan(M[k])) ERROR(Object.hasOwn(h, k) ? `Isi "${k}" tidak sesuai` : `"${k}" tidak seharusnya ada`);
    if (!POLA_ID.test(M.idInstalasi)) ERROR('ID instalasi tidak benar'); for (const k of ['versiTemplate', 'versiGenerator']) if (!/^\d+\.\d+\.\d+(-[a-z0-9.]+)?$/.test(M[k])) ERROR(`"${k}" tidak benar`); if (isNaN(Date.parse(M.dibuat))) ERROR('Waktu pembuatan tidak benar'); if (!/^sha256:[0-9a-f]{64}$/.test(M.sidikTemplate)) ERROR('Sidik template tidak benar');
    if (teks['catatan-alat.json']) { const c = JSON.parse(teks['catatan-alat.json']); for (const k of ['nama', 'idInstalasi', 'paket', 'dibuat', 'versiTemplate', 'versiGenerator']) if (c[k] !== M[k]) ERROR(`"${k}" di catatan-alat.json berbeda dengan manifest`); }
  });
  cek(11, () => { const a = new Map((Array.isArray(M?.berkas) ? M.berkas : []).map(x => [x.nama, x])); if (!a.size) return ERROR('Daftar berkas tidak ada'); for (const x of daftar) { const y = a.get(x.nama); a.delete(x.nama); if (!y) ERROR(`"web/${x.nama}" tidak tercatat di manifest`); else if (y.sidik !== x.sidik || y.ukuran !== x.ukuran) ERROR(`"web/${x.nama}" berubah setelah dibuat`, 'Ubah di folder bahan, lalu buat instalasi baru'); } for (const n of a.keys()) ERROR(`"web/${n}" tercatat di manifest, tetapi tidak ada`); });
  cek(12, () => { for (const x of dipakai) if (!isi.berkas.includes(x)) ERROR(`"${x}" disebut di data, tetapi berkasnya tidak ada`); });
  cek(13, () => { for (const x of dalam.hasil) if (/foto|galeri/i.test(x.di) && x.t === 'ERROR') ERROR(`${x.di}: ${x.isi}`, x.saran); for (const n of isi.berkas) if (/\.jpe?g$/i.test(n)) { const k = bacaKeterangan(fs.readFileSync(path.join(web, n)), '.jpg'); if (k.gps) ERROR(`"web/${n}" masih menyimpan titik lokasi GPS`); else if (k.lain.length || k.takTerbaca) ERROR(`"web/${n}" masih menyimpan keterangan tersembunyi`); } });
  cek(14, () => {
    for (const b of Object.keys(ATURAN.bagian)) if (!B.includes(b)) { const id = b, m = new RegExp(`<main id="${id}"([^>]*)>`).exec(html); if (!m || !/\shidden\b/.test(m[1])) ERROR(`Halaman ${ATURAN.bagian[b].nama} tidak disembunyikan`); }
    let h = html; for (const b of Object.keys(ATURAN.bagian)) if (!B.includes(b)) h = h.replace(new RegExp(`<main id="${b}"[\\s\\S]*?</main>`), ''); h = h.replace(/<script[\s\S]*?<\/script>/g, '');
    for (const m of h.matchAll(/href="#([^"]*)"/g)) for (const b of Object.keys(ATURAN.bagian)) if (!B.includes(b) && ATURAN.alamatHalaman[b].includes(m[1])) ERROR(`Ada tautan ke #${m[1]}, padahal ${ATURAN.bagian[b].nama} tidak dibeli`);
  });
  cek(15, () => {
    const h = html.replace(/<script>[\s\S]*?<\/script>/g, ''); for (const m of h.matchAll(/\s(?:src|href)\s*=\s*"([^"]*)"/g)) { const u = hapusKode(m[1]); if (u.startsWith('#') || u === kanon || (kanon && u === hapusKode(kanon)) || u === 'villa.js' || isi.berkas.includes(u)) continue; if (/^https:\/\/fonts\.(googleapis|gstatic)\.com\//.test(u)) continue; ERROR(`HTML mengambil "${u}" dari luar folder klien`); }
    /* Tulisan klien boleh memuat garis miring. Yang dicari hanya alamat berkas milik proyek. */ for (const [n, t] of polos) if (/[\"'`(]\.\.\/[\w.]|alat-internal\/|skrip\/(buat-klien|cek-data|tes)|dokumen\/(panduan|laporan|arsitektur|desain)/.test(t)) ERROR(`${n} menunjuk ke folder proyek induk`); hasil.push({ t: 'INFO', no, di: NAMA_CEK[no - 1], isi: 'Huruf masih diambil dari Google Fonts (T19). Bila tidak terjangkau, huruf bawaan HP dipakai', saran: '' });
  });
  cek(16, () => hasil.push(...dalam.hasil.map(x => ({ ...x, no: 16 }))));
  return selesai();
}
export function tulisLaporan(r, x) {
  const e = jumlah(r.hasil, 'ERROR'), w = jumlah(r.hasil, 'WARNING');
  return [`# Laporan QC ${x.nama}`, '', `- Paket: ${ATURAN.paket[x.paket]?.nama || x.paket} (\`${x.paket}\`)`, `- ID instalasi: \`${x.id}\``, `- Dibuat: ${x.waktu}`, `- Versi template ${x.versi.template}, versi generator ${x.versi.generator}`, '', `**${e ? `BELUM SIAP. Ada ${e} ERROR.` : `Lolos pemeriksaan otomatis. ${w ? `Ada ${w} WARNING yang perlu dilihat pemilik.` : 'Tidak ada WARNING.'}`}**`, '', '## Pemeriksaan', '', '| No | Yang diperiksa | Hasil |', '| --- | --- | --- |', ...r.cek.map(c => `| ${c.no} | ${c.nama} | ${c.lolos ? 'Lolos' : '**ERROR**'} |`), '', ...daftarHasil(r.hasil),
    '## Tetap harus dicek orang', '', '- [ ] Nomor WhatsApp dan telepon dicoba satu per satu', '- [ ] Harga, jam, dan waktu tempuh dibaca pemilik', '- [ ] Foto benar milik penginapan ini dan pemilik mengizinkan', ...(bagianPaket(x.paket)?.includes('tamu') ? ['- [ ] Nomor darurat dicoba dari lokasi penginapan', '- [ ] Bahan pemicu alergi diperiksa dapur'] : []), '- [ ] Dibuka di HP sungguhan', '- [ ] Pratinjau link di WhatsApp dicoba setelah tayang', '', 'Hanya isi folder `web` yang diunggah ke hosting.', ''].join('\n');
}
if (process.argv[1] && fs.existsSync(process.argv[1]) && fs.realpathSync(process.argv[1]) === fs.realpathSync(fileURLToPath(import.meta.url))) {
  const a = process.argv.slice(2), i = a.indexOf('--bahan'), fb = i >= 0 ? a.splice(i, 2)[1] : null;
  if (!a[0] || (i >= 0 && !fb)) { console.error('Tulis folder klien yang mau diperiksa. Contoh: node skrip/buat-klien/qc-hasil.mjs ../klien-nama-villa'); process.exit(2); }
  const bahan = fb ? periksaFolder(fb, 'bahan').V : null; if (fb && !bahan) { console.error('Folder bahan tidak bisa dibaca.'); process.exit(2); }
  const r = periksaHasil(a[0], { bahan, dasar: fs.readFileSync(path.join(AKAR, 'template/index.html'), 'utf8') }), M = r.M || {};
  console.log(tulisLaporan(r, { nama: r.V?.nama || '(belum terbaca)', paket: r.V?.paket || '(belum terbaca)', id: M.idInstalasi || '-', waktu: M.dibuat || '-', versi: { template: M.versiTemplate || '-', generator: M.versiGenerator || '-' } }));
  process.exitCode = r.cek.every(c => c.lolos) && !jumlah(r.hasil, 'ERROR') ? 0 : 1;
}
