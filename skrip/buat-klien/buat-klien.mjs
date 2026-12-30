/* Client Generator. Membuat folder klien dari template dan folder bahan.

     node skrip/buat-klien/buat-klien.mjs
     node skrip/buat-klien/buat-klien.mjs BAHAN --paket complete --tujuan TEMPAT [--folder klien-nama]

   Tanpa keterangan, generator bertanya satu per satu.
   Kode keluar: 0 berhasil, 1 gagal, 2 perintah kurang lengkap, 130 dihentikan.
   Folder yang sudah ada tidak pernah ditimpa. Panduan: dokumen/panduan-client-generator.md */
import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import readline from 'node:readline';import { fileURLToPath } from 'node:url';
import { ATURAN, pisahkan, bagianPaket, kosong } from './pisah.mjs';
import { periksaFolder, jumlah, daftarHasil, amankan, alamatSah } from '../cek-data/cek-klien.mjs';
import { bersihkanJpg, bacaKeterangan } from '../cek-data/foto.mjs';
import { AKAR, periksaHasil, tulisLaporan, isiManifest, sidik, telusuri } from './qc-hasil.mjs';
class Gagal extends Error { constructor(pesan, kode = 1) { super(pesan); this.kode = kode; } }
const tulis = (f, isi) => fs.writeFileSync(f, isi, { flag: 'wx' }), baca = f => fs.readFileSync(f, 'utf8');
const idBaru = () => 'hd-' + [...crypto.randomBytes(16)].map(b => '0123456789abcdefghjkmnpqrstvwxyz'[b & 31]).join('');
const slug = s => s.normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40).replace(/-+$/, '');
const didalam = (anak, induk) => { const r = path.relative(induk, anak); return r === '' || (!r.startsWith('..' + path.sep) && r !== '..' && !path.isAbsolute(r)); };
/* Windows menganggap Klien-A dan klien-a sama, jadi di sini juga dianggap sama */
const sudahAda = (tempat, n) => fs.readdirSync(tempat).find(x => x.toLowerCase() === n.toLowerCase());
const namaLain = (tempat, n) => { const d = n.replace(/-\d+$/, ''); for (let i = 2; ; i++) if (!sudahAda(tempat, `${d}-${i}`)) return `${d}-${i}`; };
let berhenti = false, lepasTanya = null; for (const s of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(s, () => { berhenti = true; lepasTanya?.(); });
const jeda = async () => { await new Promise(r => setImmediate(r)); if (berhenti) throw new Gagal('Dihentikan sebelum selesai.', 130); };
/* Windows bisa memegang folder sesaat (antivirus, Explorer), jadi pemindahan dicoba ulang sekitar 3 detik */
const SIBUK = ['EPERM', 'EACCES', 'EBUSY'], TUNGGU = [100, 200, 400, 800, 1600];
const SARAN = ' Windows sedang memegang atau melarang folder itu. Tutup jendela atau program yang membukanya, pastikan tempat hasil tidak di dalam OneDrive, lalu ulangi. Bila tetap gagal, buka Windows Security lalu Protection history. Jangan mematikan antivirus.';
async function pindah(dari, ke) { for (let i = 0; ; i++) try { return fs.renameSync(dari, ke); } catch (e) { if (!SIBUK.includes(e.code) || i === TUNGGU.length) throw e; await new Promise(r => setTimeout(r, TUNGGU[i])); await jeda(); } }
/* T35: folder tujuan tidak dihapus utuh. Hanya berkas yang dipindah proses ini, lalu folder yang sudah kosong. */
function batalkanTujuan(tujuan, milik) {
  const induk = new Set(['.']); let gagalHapus = false; for (const f of milik) for (let d = path.dirname(f); d !== '.'; d = path.dirname(d)) induk.add(d);
  for (const f of milik) try { fs.rmSync(path.join(tujuan, f), { force: true }); } catch { gagalHapus = true; }
  for (const d of [...induk].sort((a, b) => b.length - a.length)) try { fs.rmdirSync(path.join(tujuan, d)); } catch (e) { if (!['ENOTEMPTY', 'ENOENT', 'EEXIST'].includes(e.code)) gagalHapus = true; }
  if (!fs.existsSync(tujuan)) return '';
  return gagalHapus ? `\nFolder "${tujuan}" belum terhapus. Itu bukan folder klien yang jadi, boleh Anda hapus sendiri.` : `\nFolder "${tujuan}" tidak dihapus karena berisi berkas yang bukan buatan proses ini. Itu bukan folder klien yang jadi. Periksa isinya dulu.`;
}

/* ---------- PERTANYAAN ---------- */
function penanya() {
  const rl = readline.createInterface({ input: process.stdin }), baris = [], tunggu = []; let tutup = false;
  rl.on('line', x => tunggu.length ? tunggu.shift()(x) : baris.push(x)); rl.on('close', () => { tutup = true; tunggu.splice(0).forEach(f => f(null)); });
  lepasTanya = () => rl.close();
  return { tanya: async t => { process.stdout.write(t); const x = baris.length ? baris.shift() : tutup ? null : await new Promise(r => tunggu.push(r)); if (x === null || berhenti) throw new Gagal('Dibatalkan. Tidak ada yang dibuat.', 2); return x.trim().replace(/^(["'])(.*)\1$/, '$2'); }, tutup: () => rl.close() };
}
const PAKET = Object.keys(ATURAN.paket);
function bacaPerintah(a) {
  const o = { sisa: [] }; for (let i = 0; i < a.length; i++) { const x = a[i]; if (['--paket', '--tujuan', '--folder'].includes(x)) { if (a[i + 1] === undefined || a[i + 1].startsWith('--')) throw new Gagal(`${x} belum diisi.`, 2); if (o[x.slice(2)] !== undefined) throw new Gagal(`${x} ditulis dua kali.`, 2); o[x.slice(2)] = a[++i]; } else if (x.startsWith('--')) throw new Gagal(`"${x}" tidak dikenal. Pilihan yang ada: --paket, --tujuan, --folder.`, 2); else o.sisa.push(x); }
  if (o.sisa.length > 1) throw new Gagal('Folder bahan hanya boleh satu. Bila namanya memakai spasi, beri tanda kutip.', 2); o.bahan = o.sisa[0]; return o;
}

/* ---------- PEMERIKSAAN TEMPAT ---------- */
function cekBahan(f) { if (!fs.existsSync(f) || !fs.statSync(f).isDirectory()) throw new Gagal(`Folder bahan "${f}" tidak ditemukan.`); const r = fs.realpathSync(f); if (didalam(r, fs.realpathSync(AKAR))) throw new Gagal('Folder bahan berada di dalam proyek ini. Simpan data klien di luar proyek, supaya tidak ikut tersimpan ke Git.'); return r; }
function cekTempat(f, bahan) {
  if (!fs.existsSync(f) || !fs.statSync(f).isDirectory()) throw new Gagal(`Tempat hasil "${f}" tidak ditemukan. Buat foldernya dulu.`); const r = fs.realpathSync(f);
  if (didalam(r, fs.realpathSync(AKAR))) throw new Gagal('Tempat hasil berada di dalam proyek ini. Pilih folder lain di luar proyek.'); if (didalam(r, bahan)) throw new Gagal('Tempat hasil berada di dalam folder bahan. Pilih folder lain.');
  for (let d = r; ; d = path.dirname(d)) { if (fs.existsSync(path.join(d, 'manifest.json')) && fs.existsSync(path.join(d, 'web'))) throw new Gagal('Tempat hasil berada di dalam folder klien lain. Pilih folder lain.'); if (path.dirname(d) === d) break; } return r;
}
function cekNama(n) { if (!/^[a-z0-9][a-z0-9-]{0,59}$/.test(n) || /-$/.test(n) || /^(con|prn|aux|nul|com\d|lpt\d)$/.test(n)) throw new Gagal(`Nama folder "${n}" tidak bisa dipakai. Pakai huruf kecil, angka, dan tanda hubung, misalnya klien-nama-villa.`, 2); return n; }

/* ---------- HTML ---------- */
function buatHtml(T, V, asal) {
  const L = V.bahasaUtama === 'id' ? 'id' : 'en', B = bagianPaket(V.paket), M = asal.metadata || {}, rapi = s => String(s ?? '').replace(/\s+/g, ' ').trim(), v = x => rapi(x && typeof x === 'object' ? (kosong(x[L]) ? x[L === 'id' ? 'en' : 'id'] : x[L]) : x);
  const tamu = L === 'id' ? `Panduan Tamu ${V.nama}` : `${V.nama} Guest Directory`, judul = v(M.judul) || (B.includes('web') ? rapi(V.nama) : tamu), desk = v(M.deskripsi) || v(V.ringkas) || (B.includes('web') ? rapi(V.nama) : L === 'id' ? `Info dan bantuan untuk tamu ${V.nama}.` : `Information and help for guests of ${V.nama}.`);
  const alamat = kosong(M.alamat) ? '' : alamatSah(M.alamat), g = M.ogGambar, gl = g && typeof g === 'object' ? g.foto : typeof g === 'string' && !/^https:/.test(g) ? g : '', gambar = gl ? (alamat ? `${alamat}/${gl.split('/').map(encodeURIComponent).join('/')}` : '') : typeof g === 'string' ? g.trim() : '';
  const meta = (a, n, x) => x ? `<meta ${a}="${n}" content="${amankan(x)}">` : '', kepala = [`<title>${amankan(judul)}</title>`, meta('name', 'description', desk), meta('property', 'og:type', 'website'), meta('property', 'og:site_name', V.nama), meta('property', 'og:title', v(M.ogJudul) || judul), meta('property', 'og:description', v(M.ogDeskripsi) || desk), meta('property', 'og:locale', L === 'id' ? 'id_ID' : 'en_US'), alamat && meta('property', 'og:url', alamat + '/'), meta('property', 'og:image', gambar), alamat && `<link rel="canonical" href="${amankan(alamat + '/')}">`, V.tema?.favicon && `<link rel="icon" href="${amankan(V.tema.favicon)}">`].filter(Boolean).join('\n');
  let h = T; const ganti = (cari, isi) => { const n = h.split(cari).length - 1; if (n !== 1) throw new Gagal(`Template tidak sesuai dengan generator: "${cari.slice(0, 40)}" ditemukan ${n} kali.`); h = h.replace(cari, () => isi); }, antara = (a, b, isi) => { const i = h.indexOf(a), j = h.indexOf(b, i); if (i < 0 || j < 0) throw new Gagal(`Template tidak sesuai dengan generator: penanda ${a} tidak ada.`); h = h.slice(0, i) + isi + h.slice(j + b.length); };
  ganti('<html lang="en">', `<html lang="${L}" data-statis>`); ganti('<title>Nama Penginapan</title>', kepala); antara('<!--contoh-->', '<!--/contoh-->', '<i id="gbr" hidden></i>'); antara('/*contoh*/', '/*/contoh*/', 'const G={};'); h = h.split('>Nama Penginapan<').join(`>${amankan(V.nama)}<`);
  /* Halaman yang tidak dibeli sudah tertutup sebelum JavaScript berjalan, dan menunya tidak punya alamat */
  if (!B.includes('web')) { ganti('<body>', '<body class="pd">'); ganti('<main id="web">', '<main id="web" hidden>'); ganti('<main id="tamu" hidden>', '<main id="tamu">'); ganti('<a class="nm" href="#home"', '<a class="nm" href="#guest"'); }
  if (!B.includes('tamu')) ganti('<body>', '<body class="wo">');
  const i = h.indexOf('<nav>'), j = h.indexOf('</nav>'); h = h.slice(0, i) + h.slice(i, j).replace(/<a class="l([^"]*)" href="#(\w+)"/g, (s, k, u) => Object.keys(ATURAN.bagian).some(b => !B.includes(b) && ATURAN.alamatHalaman[b].includes(u)) ? `<a class="l${k}" hidden` : s) + h.slice(j);
  if (h.includes('Nama Penginapan')) throw new Gagal('Template masih menyisakan tulisan "Nama Penginapan".'); return { html: h, gambarPratinjau: gl && alamat ? gl : '' };
}
/* Menyalin satu gambar. Alamat sebenarnya dicek lagi tepat sebelum dibaca. */
function salinGambar(bahan, u, web, info) {
  const asal = path.join(bahan, u), asli = fs.realpathSync(asal); if (!didalam(asli, path.join(bahan, 'assets'))) throw new Gagal(`"${u}" menunjuk ke luar folder bahan.`);
  let b = fs.readFileSync(asli); const ek = path.extname(u).toLowerCase(); if (ek === '.jpg' || ek === '.jpeg') { const k = bacaKeterangan(b, ek); if (k.gps) info.gps.push(u); b = bersihkanJpg(b); }
  const ke = path.join(web, u); fs.mkdirSync(path.dirname(ke), { recursive: true }); tulis(ke, b); if (!fs.readFileSync(ke).equals(b)) throw new Gagal(`Salinan "${u}" tidak sama dengan yang ditulis.`);
}

async function jalankan() {
  const o = bacaPerintah(process.argv.slice(2)), lengkap = o.bahan && o.paket && o.tujuan, q = lengkap ? null : penanya(); let sementara = '', tujuan = '', dibuatTujuan = false, catatan = null; const milik = [];
  try {
    /* 1. Bahan, paket, dan tempat */
    if (q) console.log('Client Generator. Jawab satu per satu. Tekan Ctrl+C untuk batal.\n');
    const bahan = cekBahan(path.resolve(o.bahan ?? await q.tanya('Folder bahan klien: ')));
    let paket = o.paket; if (paket === undefined) { PAKET.forEach((k, i) => console.log(`  ${i + 1}. ${ATURAN.paket[k].nama} (${k})`)); const j = await q.tanya('Paket yang dibeli, 1 sampai 3: '); paket = PAKET[+j - 1] ?? j; }
    if (!PAKET.includes(paket)) throw new Gagal(`Paket "${paket}" tidak dikenal. Pilih: ${PAKET.join(', ')}.`, 2);
    const tempat = cekTempat(path.resolve(o.tujuan ?? await q.tanya('Tempat menyimpan hasil: ')), bahan); if (o.folder !== undefined) cekNama(o.folder);
    for (const x of fs.readdirSync(tempat)) if (x.startsWith('.sementara-')) console.log(`Catatan: ada sisa proses lama yang tidak selesai, "${x}". Boleh Anda hapus sendiri bila tidak ada generator lain yang sedang berjalan.`);
    /* 2. Periksa bahan. Belum ada yang ditulis. */
    const versi = JSON.parse(baca(path.join(AKAR, 'versi.json'))), T = baca(path.join(AKAR, 'template/index.html')), id = idBaru(), waktu = new Date().toISOString(), r = periksaFolder(bahan, 'bahan'), asal = r.V;
    catatan = { skema: 1, jenis: 'catatan-instalasi', nama: typeof asal?.nama === 'string' ? asal.nama : '', idInstalasi: id, paket, dibuat: waktu, versiTemplate: versi.template, versiGenerator: versi.generator, status: 'gagal', lokasi: '', qc: { status: 'belum', error: jumlah(r.hasil, 'ERROR'), warning: jumlah(r.hasil, 'WARNING') }, catatan: '' };
    if (asal && bagianPaket(asal.paket) && asal.paket !== paket) throw new Gagal(`Paket tidak sama. Anda memilih "${paket}", tetapi villa.js di folder bahan menulis "${asal.paket}". Samakan dulu sesuai yang dibeli klien.`);
    if (jumlah(r.hasil, 'ERROR')) { console.log(daftarHasil(r.hasil).join('\n')); throw new Gagal(`Bahan belum siap. Ada ${jumlah(r.hasil, 'ERROR')} ERROR yang harus diperbaiki di folder bahan.`); }
    console.log(`Bahan ${asal.nama} lolos pemeriksaan awal, dengan ${jumlah(r.hasil, 'WARNING')} WARNING.`); await jeda();
    /* 3. Nama folder */
    let nama = o.folder ?? (slug(asal.nama) ? cekNama('klien-' + slug(asal.nama)) : null); if (!nama) { if (!q) throw new Gagal('Nama folder tidak bisa dibuat dari nama penginapan. Tulis sendiri dengan --folder.', 2); nama = cekNama(await q.tanya('Nama folder, misalnya klien-nama-villa: ')); }
    for (let a; (a = sudahAda(tempat, nama));) { const l = namaLain(tempat, nama); if (!q) throw new Gagal(`Folder "${a}" sudah ada dan tidak disentuh. Untuk membuat folder baru, tambahkan: --folder ${l}`); console.log(`Folder "${a}" sudah ada dan tidak disentuh.`); nama = cekNama(await q.tanya(`Nama folder baru, kosongkan untuk memakai ${l}: `) || l); }
    /* 4. Susun di folder sementara */
    sementara = path.join(tempat, `.sementara-${nama}-${id.slice(3, 9)}`); fs.mkdirSync(sementara); tulis(path.join(sementara, 'BELUM-JADI.txt'), 'Folder ini sisa proses yang belum selesai. Bukan folder klien. Boleh dihapus.\n');
    const kerja = path.join(sementara, 'isi'), web = path.join(kerja, 'web'); fs.mkdirSync(path.join(web, 'assets'), { recursive: true }); const { data, lapor } = pisahkan(asal), info = { gps: [] }, { html, gambarPratinjau } = buatHtml(T, data, asal); await jeda();
    tulis(path.join(web, 'index.html'), html); tulis(path.join(web, 'villa.js'), `/* Data penginapan. Dibuat otomatis. Untuk mengubah isi, ubah folder bahan lalu buat instalasi baru. */\nconst VILLA = ${JSON.stringify(data, null, 2)};\n`);
    for (const u of new Set([...lapor.aset.map(x => x.alamat), gambarPratinjau].filter(Boolean))) { salinGambar(bahan, u, web, info); await jeda(); } if (!fs.readdirSync(path.join(web, 'assets')).length) fs.rmdirSync(path.join(web, 'assets'));
    const berkas = telusuri(web).berkas.map(n => { const b = fs.readFileSync(path.join(web, n)); return { nama: n, ukuran: b.length, sidik: sidik(b) }; }), x = { id, versi, waktu, sidikTemplate: sidik(T), berkas, nama: data.nama, paket };
    tulis(path.join(kerja, 'manifest.json'), JSON.stringify(isiManifest(data, x), null, 2) + '\n'); await jeda();
    /* 5. QC. Diulang setelah laporan ditulis, supaya yang diperiksa benar-benar isi akhirnya. */
    const atur = { bahan: asal, dasar: T, jalur: [bahan, tempat, sementara] }, periksa = l => { const h = periksaHasil(kerja, { ...atur, lengkap: l }), e = jumlah(h.hasil, 'ERROR'); catatan.qc = { status: e ? 'gagal' : 'lolos', error: e, warning: jumlah(h.hasil, 'WARNING') }; if (e || !h.cek.every(c => c.lolos)) { console.log(daftarHasil(h.hasil.filter(y => y.t === 'ERROR')).join('\n')); throw new Gagal('Hasil tidak lolos QC, jadi folder klien tidak dibuat.'); } return h; }, h = periksa(false);
    if (info.gps.length) h.hasil.push({ t: 'INFO', di: 'Foto', isi: `Titik lokasi GPS dihapus dari ${info.gps.length} salinan foto: ${info.gps.join(', ')}`, saran: 'Foto asli di folder bahan tidak diubah' }); if (lapor.luar.length) h.hasil.push({ t: 'INFO', di: 'Paket', isi: `Tidak diikutkan karena di luar paket: ${lapor.luar.join(', ')}`, saran: '' });
    for (const y of r.hasil) if (y.t === 'WARNING' && !h.hasil.some(z => z.t === 'WARNING' && z.di === y.di && z.isi === y.isi)) h.hasil.push({ ...y, di: `Bahan, ${y.di}` }); catatan.qc.warning = jumlah(h.hasil, 'WARNING');
    tujuan = path.join(tempat, nama); Object.assign(catatan, { status: 'berhasil', lokasi: tujuan }); tulis(path.join(kerja, 'laporan-qc.md'), tulisLaporan(h, x)); tulis(path.join(kerja, 'catatan-alat.json'), JSON.stringify(catatan, null, 2) + '\n'); const w = catatan.qc.warning; periksa(true); catatan.qc.warning = w; await jeda();
    /* 6. Pindahkan. mkdir gagal bila nama sudah dipakai, jadi tidak mungkin menimpa. Manifest dipindah terakhir sebagai tanda selesai. */
    try { fs.mkdirSync(tujuan); } catch (e) { throw Object.assign(new Gagal(e.code === 'EEXIST' ? `Folder "${nama}" baru saja dibuat oleh proses lain dan tidak disentuh.` : `Folder tujuan tidak bisa dibuat: ${e.message}`), { sistem: e.code }); } dibuatTujuan = true;
    for (const n of ['web', 'laporan-qc.md', 'catatan-alat.json', 'manifest.json']) { await pindah(path.join(kerja, n), path.join(tujuan, n)); milik.push(...(n === 'web' ? berkas.map(b => path.join('web', b.nama)) : [n])); } dibuatTujuan = false;
    try { fs.rmSync(sementara, { recursive: true }); } catch { console.log(`Folder sementara "${path.basename(sementara)}" tidak bisa dihapus. Hapus sendiri. Folder klien tetap aman.`); } sementara = '';
    console.log(`\nBERHASIL. Folder klien: ${tujuan}\nPaket: ${ATURAN.paket[paket].nama}\nID instalasi: ${id}\nWARNING: ${w}. Baca laporan-qc.md bersama pemilik.\n\nBerikutnya: tempel isi catatan-alat.json ke alat internal. Yang diunggah ke hosting hanya folder web.`); return 0;
  } catch (e) {
    /* Hanya membersihkan yang dibuat proses ini */
    let sisa = dibuatTujuan ? batalkanTujuan(tujuan, milik) : ''; for (const f of [sementara]) if (f) try { fs.rmSync(f, { recursive: true, force: true }); } catch { sisa += `\nFolder "${f}" belum terhapus. Itu bukan folder klien yang jadi, boleh Anda hapus sendiri.`; }
    const pesan = e instanceof Gagal ? e.message : `Proses gagal: ${e.message}`; console.error(`\nTIDAK JADI. ${pesan}${SIBUK.includes(e.sistem ?? e.code) ? SARAN : ''}${sisa}`);
    if (catatan && !(e instanceof Gagal && e.kode === 2)) { Object.assign(catatan, { status: 'gagal', lokasi: '', catatan: pesan.replaceAll(tujuan || '\0', '').slice(0, 300) }); console.log(`\nBila ingin mencatat kegagalan ini di alat internal, tempel teks berikut:\n${JSON.stringify(catatan)}`); } return e.kode ?? 1;
  } finally { q?.tutup(); }
}
process.exitCode = await jalankan().catch(e => { console.error(`\nTIDAK JADI. ${e.message}`); return e.kode ?? 1; });
