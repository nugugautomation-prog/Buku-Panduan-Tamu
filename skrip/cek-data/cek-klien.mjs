/* Pemeriksa konfigurasi penginapan, dijalankan sebelum tayang.

     node skrip/cek-data/cek-klien.mjs FOLDER
     node skrip/cek-data/cek-klien.mjs FOLDER --laporan hasil.md
     node skrip/cek-data/cek-klien.mjs FOLDER --bahan       folder bahan untuk generator

   FOLDER berisi index.html, villa.js, dan assets.
   ERROR   = tidak boleh dipakai untuk tamu
   WARNING = perlu dilihat pemilik
   INFO    = keterangan tambahan
   Kode keluar 1 bila ada ERROR. Skrip ini hanya membaca, tidak mengubah apa pun.
   Lolos di sini belum berarti isinya benar. Harga, nomor, foto, dan info darurat tetap harus dicek orang. */
import fs from 'node:fs';import path from 'node:path';import vm from 'node:vm';import { fileURLToPath } from 'node:url';
import crypto from 'node:crypto';
import { ATURAN, pisahkan, diLuarPaket, bagianPaket, boleh, kosong } from '../buat-klien/pisah.mjs'; import { bacaKeterangan, svgBerbahaya } from './foto.mjs';
const DIR = path.dirname(fileURLToPath(import.meta.url));
let folder, mode, hasil, nama, paket;
const catat = (t, di, isi, saran = '') => hasil.push({ t, di, isi, saran });
const ERROR = (...a) => catat('ERROR', ...a), WARNING = (...a) => catat('WARNING', ...a), INFO = (...a) => catat('INFO', ...a);

/* Aturan nomor. Harus sama dengan template/index.html dan alat-internal/index.html. Dijaga oleh skrip/tes/data.py */
export const nomorWa=s=>{const a=String(s??'').trim(),d=a.replace(/\D/g,'');if(!a)return'';if(!/^\+?[\d\s().-]+$/.test(a))return null;const n=d.startsWith('0')&&a[0]!=='+'?'62'+d.slice(1):a[0]==='+'||d.startsWith('62')?d:null;if(!n)return null;return n.startsWith('62')?/^62(8[1-9]\d{7,10}|[2-7]\d{7,10})$/.test(n)?n:null:/^[1-9]\d{7,14}$/.test(n)?n:null};
export const nomorTel=s=>{const a=String(s??'').trim(),d=a.replace(/\D/g,'');if(!a)return'';if(!/^\+?[\d\s().-]+$/.test(a)||d.length<3||d.length>15)return null;return a[0]==='+'?'+'+d:d.startsWith('0')&&d.length>6?'+62'+d.slice(1):d.startsWith('62')&&d.length>9?'+'+d:d};

const PLACEHOLDER = ['Nama Penginapan', 'Your slogan here', 'Slogan penginapan di sini', 'One sentence about the place.', 'Satu kalimat tentang penginapan.', 'Room name', 'Nama kamar', 'Bed type, view, bathroom.', 'Jenis kasur, pemandangan, kamar mandi.', 'Facility', 'Fasilitas', 'Place', 'Nama tempat', 'Question', 'Pertanyaan', 'Answer', 'Jawaban', 'Time and place', 'Jam dan tempat', 'How to use it', 'Cara memakainya', 'House rule', 'Aturan penginapan', 'Dish', 'Nama makanan', 'Contents and allergens', 'Isi dan bahan pemicu alergi', 'What to see', 'Apa yang menarik', 'Advice', 'Saran', 'Transport', 'Transportasi', 'How to book', 'Cara memesan'];
const obj = x => x && typeof x === 'object' && !Array.isArray(x), ada = x => typeof x === 'string' ? x.trim() !== '' : x != null;

/* Sama dengan template/index.html */
export const linkUlasan=s=>/^https:\/\/(g\.page|maps\.app\.goo\.gl|goo\.gl|([a-z0-9-]+\.)*google\.(com|co\.id))\/[^\s"'<>]+$/i.test(String(s??'').trim())?String(s).trim():'';
export const alamatSah = s => { let u; try { u = new URL(String(s).trim()); } catch { return null; } return u.protocol === 'https:' && !u.search && !u.hash && !u.username && !u.port && /^([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+[a-z][a-z0-9-]+$/i.test(u.hostname) && !/[<>"'\s]/.test(String(s).trim()) ? (u.origin + u.pathname).replace(/\/+$/, '') : null; };
export const amankan = s => String(s ?? '').replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';'), hapusKode = s => s.replace(/&#(\d+);/g, (_, n) => String.fromCharCode(n)).replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
/* Ukuran dan keutuhan gambar dibaca dari isinya, bukan dari nama berkasnya */
function gambar(f) {
  const b = fs.readFileSync(f), ek = path.extname(f).toLowerCase(), awal = b.subarray(0, 12);
  if (!b.length) return 'berkasnya kosong';
  if (ek === '.svg') return /<svg[\s>]/i.test(b.toString('utf8')) && /<\/svg>\s*$/i.test(b.toString('utf8')) ? '' : 'isinya bukan SVG yang utuh';
  if (ek === '.jpg' || ek === '.jpeg') return b[0] !== 0xff || b[1] !== 0xd8 ? 'isinya bukan foto JPG' : b.lastIndexOf(Buffer.from([0xff, 0xd9])) < 2 ? 'fotonya terpotong' : '';
  if (ek === '.png') return awal.subarray(0, 8).toString('hex') !== '89504e470d0a1a0a' ? 'isinya bukan gambar PNG' : !b.includes('IEND') ? 'gambarnya terpotong' : '';
  if (ek === '.webp') return awal.toString('latin1', 0, 4) !== 'RIFF' || awal.toString('latin1', 8, 12) !== 'WEBP' ? 'isinya bukan gambar WEBP' : b.readUInt32LE(4) + 8 > b.length ? 'gambarnya terpotong' : '';
  if (ek === '.ico') return awal.readUInt32LE(0) === 0x10000 ? '' : 'isinya bukan ikon';
  return `jenis berkas ${ek || 'tanpa akhiran'} tidak didukung, pakai JPG, PNG, WEBP, atau SVG`;
}
function berkasGambar(di, u) {
  if (typeof u !== 'string') return ERROR(di, 'Alamat gambar harus berupa tulisan'), false;
  if (/^https:\/\//.test(u)) return (mode ? ERROR : WARNING)(di, 'Gambar diambil dari web lain, jadi tidak bisa diperiksa dan bisa hilang sewaktu-waktu', 'Simpan gambarnya di assets/foto/'), true;
  if (/^[a-z]+:|^\/|\.\.|\\/i.test(u)) return ERROR(di, `Alamat "${u}" tidak bisa dipakai`, 'Tulis seperti assets/foto/depan.jpg'), false;
  if (mode && !/^assets\//.test(u)) return ERROR(di, `Gambar "${u}" harus berada di folder assets`), false;
  if (mode && !/^[\p{L}\p{N} ._()\/-]+$/u.test(u)) return ERROR(di, `Nama berkas "${u}" memakai tanda yang tidak aman untuk alamat web`, 'Ganti namanya dengan huruf, angka, dan tanda hubung'), false;
  if (u.split('/').some(x => /^(con|prn|aux|nul|com\d|lpt\d) *(\.|$)| +\.|[. ]$/i.test(x))) return ERROR(di, `Nama "${u}" tidak bisa dipakai di Windows`, 'Hindari nama con, prn, aux, nul, com1, atau lpt1, dan spasi atau titik di ujung nama'), false;
  const f = path.join(folder, u); if (!fs.existsSync(f) || !fs.statSync(f).isFile()) return ERROR(di, `Berkas "${u}" tidak ditemukan`, 'Periksa nama berkas dan huruf besar kecilnya'), false;
  let k = folder; for (const x of u.split('/')) { if (!fs.readdirSync(k).includes(x)) return ERROR(di, `Huruf besar kecil "${u}" tidak sama dengan nama berkasnya`, 'Di internet, Foto.jpg dan foto.jpg dianggap berbeda'), false; if (fs.readdirSync(k).filter(y => y.toLowerCase() === x.toLowerCase()).length > 1) return ERROR(di, `Ada dua berkas yang hanya beda huruf besar kecil di "${u}"`, 'Di Windows salah satunya akan hilang. Ganti nama salah satu'), false; k = path.join(k, x); }
  if (!path.relative(fs.realpathSync(folder), fs.realpathSync(f)).match(/^assets[\\/]/)) return ERROR(di, `"${u}" menunjuk ke luar folder klien`, 'Simpan gambar aslinya di dalam assets, bukan pintasan'), false;
  const s = gambar(f); if (s) return ERROR(di, `"${u}" tidak bisa ditampilkan: ${s}`, 'Ganti dengan berkas aslinya'), false;
  const isi = fs.readFileSync(f), ek = path.extname(f).toLowerCase();
  if (ek === '.svg' && svgBerbahaya(isi.toString('utf8'))) return ERROR(di, `"${u}" berisi program atau alamat luar`, 'Minta berkas SVG yang bersih, atau pakai PNG'), false;
  if (mode && ATURAN.sidikGambarContoh.includes(crypto.createHash('sha256').update(isi).digest('hex'))) return ERROR(di, `"${u}" adalah gambar contoh bawaan proyek, walaupun ditulis sebagai foto asli`, 'Ganti dengan milik klien'), false;
  let k2; try { k2 = bacaKeterangan(isi, ek); } catch (e) { k2 = null; if (mode) return ERROR(di, `Keterangan "${u}" tidak bisa dibaca: ${e.message}`, 'Simpan ulang fotonya sebagai JPG'), false; }
  if (k2 && ['.jpg', '.jpeg'].includes(ek)) { if (k2.gps) (mode === 'hasil' ? ERROR : mode ? INFO : WARNING)(di, `"${u}" menyimpan titik lokasi GPS`, mode === 'bahan' ? 'Dihapus otomatis dari salinannya. Foto asli tidak diubah' : 'Hapus sebelum tayang'); else if (mode === 'hasil' && k2.lain.length) ERROR(di, `"${u}" masih menyimpan keterangan tersembunyi: ${k2.lain.join(', ')}`); }
  else if (k2?.gps || k2?.takTerbaca) WARNING(di, `"${u}" ${k2.gps ? 'menyimpan titik lokasi GPS' : 'menyimpan keterangan yang tidak bisa dipastikan isinya'}. Format ${ek.slice(1).toUpperCase()} tidak dibersihkan otomatis`, 'Simpan ulang sebagai JPG, lalu ganti berkasnya'); else if (mode && k2?.lain.length) INFO(di, `"${u}" menyimpan keterangan tersembunyi (${k2.lain.join(', ')}), tanpa titik lokasi`);
  const kb = Math.round(fs.statSync(f).size / 1024); if (kb > 600) WARNING(di, `"${u}" berukuran ${kb} KB, halaman bisa lambat`, 'Perkecil sampai di bawah 400 KB'); return true;
}
function foto(di, u, contoh, ket) {
  if (!berkasGambar(di, u)) return;
  if (mode && contoh !== false) ERROR(di, contoh === true ? 'Ini gambar contoh, jadi tidak boleh ikut ke klien' : 'Foto ini belum dipastikan asli', 'Pastikan ke pemilik lalu tulis contoh: false, atau kosongkan fotonya');
  else if (contoh === true) WARNING(di, 'Ini gambar contoh. Tamu akan melihat tanda "Gambar contoh"', 'Ganti dengan foto asli sebelum diserahkan');
  else if (contoh !== false) WARNING(di, 'Status foto belum jelas. Tamu akan melihat tanda "Belum dipastikan foto asli"', 'Tulis contoh: false bila pemilik sudah memastikan ini foto asli, atau contoh: true bila gambar contoh');
  if (ket !== undefined && !(obj(ket) && (ada(ket.en) || ada(ket.id)))) INFO(di, 'Foto belum punya keterangan', 'Keterangan membantu tamu yang memakai pembaca layar');
}
const dwi = (di, x, wajib = true) => { if (typeof x === 'string') { if (!x.trim() && wajib) ERROR(di, 'Masih kosong'); return; }
  if (!obj(x) || (!ada(x.en) && !ada(x.id))) { if (wajib) ERROR(di, 'Masih kosong'); return; }
  for (const [k, n] of [['en', 'Inggris'], ['id', 'Indonesia']]) if (!ada(x[k])) WARNING(di, `Tulisan bahasa ${n} kosong. Yang tampil bahasa satunya`); };
const hargaCek = (di, h, min) => { if (h === undefined || h === '' || h === null || h === 0) WARNING(di, 'Harga kosong. Tamu tidak melihat harga'); else if (typeof h === 'string') WARNING(di, `Harga ditulis sebagai tulisan: "${h}"`, 'Pastikan memang disengaja'); else if (typeof h !== 'number' || !Number.isFinite(h) || h < 0) ERROR(di, 'Harga harus angka'); else if (h < min) WARNING(di, `Harga Rp${h.toLocaleString('id-ID')} terlihat terlalu kecil`, 'Tulis lengkap, misalnya 850000'); };
const daftar = (V, k, wajib) => { const x = V[k]; if (x == null) { if (wajib) INFO(k, 'Bagian ini tidak ada, jadi tidak tampil'); return []; }
  if (k === 'fasilitas' && obj(x)) { INFO(k, 'Masih memakai bentuk lama. Tetap bisa dipakai'); return (x.en || []).map((e, i) => ({ en: e, id: x.id?.[i] })); }
  if (!Array.isArray(x)) { ERROR(k, 'Harus berupa daftar [ … ]'); return []; } if (!x.length && wajib) INFO(k, 'Kosong, jadi tidak tampil'); return x.filter((y, i) => obj(y) || typeof y === 'string' || (ERROR(`${k} nomor ${i + 1}`, 'Isinya tidak lengkap, biasanya ada koma berlebih'), false)); };

function periksa() {
  const fv = path.join(folder, 'villa.js'), fh = path.join(folder, 'index.html');
  if (!fs.existsSync(folder) || !fs.statSync(folder).isDirectory()) return ERROR('folder', `Folder "${folder}" tidak ditemukan`);
  if (mode !== 'bahan' && !fs.existsSync(fh)) ERROR('index.html', 'Berkas tidak ada'); if (!fs.existsSync(fv)) return ERROR('villa.js', 'Berkas tidak ada');
  if (fs.realpathSync(fv) !== path.join(fs.realpathSync(folder), 'villa.js')) return ERROR('villa.js', 'Berkas ini pintasan ke tempat lain', 'Simpan berkas aslinya di folder ini');
  const mentah = fs.readFileSync(fv); if (['fffe', 'feff'].includes(mentah.subarray(0, 2).toString('hex')) || mentah.subarray(0, 200).includes(0)) return ERROR('villa.js', 'Disimpan dalam format UTF-16, jadi tidak bisa dibaca', 'Di Notepad pilih File, Save as, lalu pada Encoding pilih UTF-8');
  const kode = mentah.toString('utf8');
  for (const p of JSON.parse(fs.readFileSync(path.join(DIR, 'pola.json'), 'utf8'))) if (!p.kontak) kode.split('\n').forEach((b, i) => { if (new RegExp(p.pola, p.abaikanHurufBesar ? 'i' : '').test(b)) ERROR(`villa.js baris ${i + 1}`, `Kemungkinan ${p.jenis}. Isinya tidak ditampilkan di sini`, 'Hapus. Berkas ini bisa dibaca siapa saja'); });
  kode.split('\n').forEach((b, i) => { if (!/^\s*(\/\/|\*|\/\*)/.test(b) && /\b(password|sandi|kode pintu|door code|pin)\b\s*(wifi|wi-fi)?\s*[:=]\s*[^\s"'{]/i.test(b)) WARNING(`villa.js baris ${i + 1}`, 'Mungkin ada password atau kode pintu', 'Tulis hanya di kartu kamar'); });
  const ruang = vm.createContext(Object.create(null)); let V; try { const sk = new vm.Script(kode + '\n;typeof VILLA==="undefined"?undefined:VILLA', { filename: 'villa.js' }); V = sk.runInContext(ruang, { timeout: 2000 }); }
  catch (e) { const b = +(/villa\.js:(\d+)/.exec(e.stack || '')?.[1] || 0); return ERROR(b ? `villa.js baris ${b}` : 'villa.js', `Tidak bisa dibaca: ${e.message}`, b > 1 ? `Biasanya koma, tanda kutip, atau kurung hilang di baris ${b} atau ${b - 1}` : 'Periksa koma, tanda kutip, dan kurung'); }
  if (V === undefined) return ERROR('villa.js', 'Objek VILLA tidak ada', 'Berkas harus berisi const VILLA = { … };'); if (!obj(V)) return ERROR('villa.js', 'VILLA harus berupa objek { … }');
  if (mode) { try { V = JSON.parse(String(vm.runInContext('JSON.stringify(VILLA)', ruang, { timeout: 2000 }))); if (!obj(V)) throw 0; } catch { return ERROR('villa.js', 'Isinya tidak bisa disalin'); } }
  nama = ada(V.nama) ? String(V.nama) : '(kosong)'; if (!ada(V.nama) || typeof V.nama !== 'string') ERROR('nama', 'Nama penginapan kosong');
  const P = bagianPaket(V.paket); paket = String(V.paket ?? '(kosong)'); if (!P) ERROR('paket', `"${V.paket ?? ''}" tidak dikenal`, `Pilih: ${Object.keys(ATURAN.paket).join(', ')}`);
  const web = !P || P.includes('web'), tamu = !P || P.includes('tamu'), ASLI = V;
  if (mode && P) { const { data, lapor } = pisahkan(V); for (const x of lapor.asing) (mode === 'hasil' ? ERROR : WARNING)(x, 'Bagian ini tidak dikenal atau bentuknya salah, jadi tidak ikut ke klien', 'Periksa ejaannya'); if (mode === 'bahan') { if (lapor.luar.length) INFO('paket', `Tidak ikut karena di luar paket: ${lapor.luar.join(', ')}`); V = { ...data, metadata: V.metadata }; } }
  if (V.contoh === true) ERROR('contoh', 'Masih mode contoh', 'Ubah menjadi contoh: false setelah semua isinya asli'); else if (V.contoh !== false) WARNING('contoh', 'Tidak ditulis', 'Tulis contoh: false');
  const jalan = (x, di) => { if (typeof x === 'string') { if (PLACEHOLDER.includes(x.trim())) ERROR(di, `Masih berisi tulisan bawaan "${x.trim()}"`, 'Ganti dengan isi asli atau hapus barisnya'); } else if (x && typeof x === 'object') for (const [k, y] of Object.entries(x)) jalan(y, di ? `${di}.${/^\d+$/.test(k) ? +k + 1 : k}` : k); }; jalan(V, '');
  if (mode) for (const c of ATURAN.namaContoh) if (JSON.stringify(V).toLowerCase().includes(c.toLowerCase())) ERROR('isi', `Masih memuat nama contoh "${c}"`, 'Ganti dengan nama klien');
  /* Nomor */
  const wa = (k, perlu, untuk) => { const n = nomorWa(V[k]); if (n === '') { if (perlu) ERROR(k, `Nomor WhatsApp kosong. ${untuk} tidak bisa dipakai`, 'Isi nomor asli milik penginapan'); } else if (n === null) ERROR(k, `"${V[k]}" bukan nomor WhatsApp yang bisa dipakai`, 'Tulis seperti 08…, 628…, atau +628…. Nomor luar negeri diawali tanda +'); else { INFO(k, `Dibuka sebagai wa.me/${n}`, 'Kirim satu pesan percobaan ke nomor ini'); if (!n.startsWith('628')) WARNING(k, 'Bukan nomor HP Indonesia', 'Pastikan nomor ini benar-benar punya WhatsApp'); } return n; };
  const nP = wa('whatsapp', web, 'Pemesanan'); if (tamu) { if (ada(V.waResepsionis)) wa('waResepsionis', true, 'Pesan dari kamar'); else if (!nP) ERROR('waResepsionis', 'Nomor WhatsApp resepsionis kosong, dan nomor pemesanan tidak bisa menggantikannya. Pesan dari kamar tidak bisa dipakai', 'Isi waResepsionis atau whatsapp'); else INFO('waResepsionis', 'Kosong, jadi pesan dari kamar masuk ke nomor pemesanan'); }
  for (const k of ['whatsapp', 'waResepsionis', 'telResepsionis']) if (/(\d)\1{5}|1234567|2345678/.test(String(V[k] ?? '').replace(/\D/g, ''))) WARNING(k, `"${V[k]}" terlihat seperti nomor contoh`, 'Pastikan ini nomor asli milik penginapan');
  if (tamu) {
    const t = nomorTel(V.telResepsionis); if (t === '') ERROR('telResepsionis', 'Telepon resepsionis kosong. Tamu tidak punya tombol telepon saat darurat', 'Isi nomor yang diangkat 24 jam'); else if (t === null) ERROR('telResepsionis', `"${V.telResepsionis}" bukan nomor telepon yang bisa dipakai`);
    const d = daftar(V, 'darurat').filter(obj); let sah = 0, klinik = false;
    d.forEach((x, i) => { const di = `darurat nomor ${i + 1}`, j = `${x.j?.id || ''} ${x.j?.en || ''} ${typeof x.j === 'string' ? x.j : ''}`; dwi(di, x.j); const n = nomorTel(x.n), kl = /klinik|clinic|rumah sakit|hospital|puskesmas|dokter|doctor/i.test(j); if (n) { sah++; if (kl) klinik = true; } else if (n === '') { if (!kl) WARNING(di, `Nomor ${j.trim()} kosong, jadi tidak tampil`); } else WARNING(di, `"${x.n}" tidak bisa ditelepon langsung. Yang tampil hanya tulisannya`, 'Tulis angkanya saja'); });
    if (!sah) ERROR('darurat', 'Tidak ada satu pun nomor darurat yang bisa dihubungi'); if (!klinik) WARNING('darurat', 'Nomor klinik atau rumah sakit terdekat belum ada', 'Tanyakan ke pemilik. Jangan mengira-ngira nomornya'); if (sah) INFO('darurat', 'Nomor darurat harus dicoba dari lokasi penginapan, karena layanannya bisa berbeda di tiap daerah');
  }
  if (tamu && ada(V.ulasanGoogle) && !linkUlasan(V.ulasanGoogle)) ERROR('ulasanGoogle', 'Bukan link Google yang diawali https://', 'Di profil Google Maps, pilih Minta ulasan, lalu salin linknya');
  if (ada(V.telepon) && nomorTel(V.telepon) === null) WARNING('telepon', `"${V.telepon}" tidak terlihat seperti nomor telepon`);
  /* Web */
  if (web) {
    dwi('slogan', V.slogan); dwi('ringkas', V.ringkas); if (V.profil !== undefined) dwi('profil', V.profil, false);
    const km = daftar(V, 'kamar').filter(obj); if (!km.length) ERROR('kamar', 'Belum ada kamar');
    km.forEach((k, i) => { const di = `kamar nomor ${i + 1}`; dwi(`${di}, nama`, k.nama); dwi(`${di}, isi`, k.isi); hargaCek(`${di}, harga`, k.harga, 50000); if (!Number.isInteger(k.orang) || k.orang < 1) ERROR(`${di}, orang`, 'Jumlah tamu harus angka bulat, minimal 1'); else if (k.orang > 12) WARNING(`${di}, orang`, `${k.orang} tamu dalam satu kamar terlihat terlalu banyak`); if (ada(k.foto)) foto(`${di}, foto`, k.foto, k.contoh); else WARNING(`${di}, foto`, 'Belum ada foto. Tamu melihat "Foto menyusul"'); });
    const FU = typeof V.fotoUtama === 'string' ? { foto: V.fotoUtama } : V.fotoUtama; if (FU != null && !obj(FU)) ERROR('fotoUtama', 'Bentuknya tidak dikenal'); else if (!ada(FU?.foto)) WARNING('fotoUtama', 'Belum ada foto utama. Bagian atas hanya berwarna polos'); else foto('fotoUtama', FU.foto, FU.contoh, FU.ket ?? null);
    if (V.galeri != null) { const g = daftar(V, 'galeri').filter(obj); if (Array.isArray(V.galeri) && !g.length) WARNING('galeri', 'Kosong. Tamu melihat "Foto sedang disiapkan"', 'Isi, atau hapus bagian galeri bila tidak dipakai'); g.forEach((x, i) => { const di = `galeri nomor ${i + 1}`; if (!ada(x.foto)) return ERROR(di, 'Alamat foto kosong'); if (!['kamar', 'area', 'fasilitas', 'sekitar'].includes(x.jenis)) WARNING(di, `Jenis "${x.jenis ?? ''}" tidak dikenal`, 'Pilih: kamar, area, fasilitas, atau sekitar'); foto(di, x.foto, x.contoh, x.ket ?? null); }); }
    daftar(V, 'jarak', true).forEach((x, i) => { dwi(`jarak nomor ${i + 1}`, x.ke); if (!(typeof x.menit === 'number' && x.menit > 0)) ERROR(`jarak nomor ${i + 1}`, 'Menit harus angka lebih dari 0'); }); daftar(V, 'tanya', true).forEach((x, i) => { dwi(`tanya nomor ${i + 1}`, x.q); dwi(`tanya nomor ${i + 1}, jawaban`, x.a); });
    daftar(V, 'ota').forEach((x, i) => { if (!ada(x.link)) return; if (!/^https:\/\/[^\s]+$/.test(x.link)) ERROR(`ota nomor ${i + 1}`, `Link ${x.nama || ''} harus diawali https://`); else if (/^https:\/\/[^/]+\/?$/.test(x.link)) WARNING(`ota nomor ${i + 1}`, `Link ${x.nama || ''} menuju halaman depan, bukan halaman penginapan`); });
    if (!ada(V.maps)) WARNING('maps', 'Link Google Maps kosong. Tombolnya tidak tampil'); else if (!/^https:\/\/([a-z0-9-]+\.)*(google\.[a-z.]+|goo\.gl)\//.test(V.maps)) ERROR('maps', 'Bukan link Google Maps yang diawali https://');
  }
  daftar(V, 'fasilitas', true).forEach((x, i) => dwi(`fasilitas nomor ${i + 1}`, x));
  /* Panduan Tamu */
  if (tamu) {
    for (const [k, a, b] of [['penting', 'j', 'i'], ['caraPakai', 'q', 'a']]) daftar(V, k, true).forEach((x, i) => { dwi(`${k} nomor ${i + 1}`, x[a]); dwi(`${k} nomor ${i + 1}, isi`, x[b]); });
    for (const k of ['aturan', 'minta']) daftar(V, k, true).forEach((x, i) => dwi(`${k} nomor ${i + 1}`, x));
    const ft = (di, x) => { if (ada(x?.foto)) foto(di, x.foto, x.contoh); };
    if (V.sampul != null) ft('sampul', V.sampul); (Array.isArray(V.caraPakai) ? V.caraPakai : []).forEach((x, i) => ft(`caraPakai nomor ${i + 1}, foto`, x));
    const m = daftar(V, 'menu', true).filter(obj); m.forEach((g, i) => { dwi(`menu kelompok ${i + 1}`, g.kelompok); if (!Array.isArray(g.isi)) return ERROR(`menu kelompok ${i + 1}`, 'Bagian "isi" tidak ada'); g.isi.filter(obj).forEach((x, j) => { const di = `menu ${i + 1}.${j + 1}`; dwi(di, x.n); hargaCek(`${di}, harga`, x.harga, 1000); ft(`${di}, foto`, x); if (typeof x.harga === 'string' && x.harga) ERROR(`${di}, harga`, 'Harga menu harus angka supaya totalnya bisa dihitung'); }); }); if (m.length) INFO('menu', 'Bahan pemicu alergi harus diperiksa dapur. Skrip ini tidak bisa memeriksanya');
    daftar(V, 'wisata', true).filter(obj).forEach((x, i) => { if (!ada(x.n)) ERROR(`wisata nomor ${i + 1}`, 'Nama tempat kosong'); dwi(`wisata nomor ${i + 1}, isi`, x.i); ft(`wisata nomor ${i + 1}, foto`, x); if (!(typeof x.menit === 'number' && x.menit > 0)) WARNING(`wisata nomor ${i + 1}`, 'Waktu tempuh kosong'); }); daftar(V, 'transportasi', true).filter(obj).forEach((x, i) => { dwi(`transportasi nomor ${i + 1}`, x.n); });
  }
  /* Tema dan metadata */
  const T = V.tema || {}, M = V.metadata || {}; for (const [k, w] of Object.entries(T.warna || {})) if (ada(w) && !/^#[0-9a-f]{6}$/i.test(w)) ERROR(`tema.warna.${k}`, `"${w}" bukan kode warna`, 'Tulis seperti #0d4a55');
  if (T.huruf && !['klasik', 'modern', 'elegan', 'hangat'].includes(T.huruf)) ERROR('tema.huruf', `"${T.huruf}" tidak dikenal`); if (T.tombol && !['bulat', 'lembut', 'kotak'].includes(T.tombol)) ERROR('tema.tombol', `"${T.tombol}" tidak dikenal`);
  if (ada(T.logo)) berkasGambar('tema.logo', T.logo); else INFO('tema.logo', 'Kosong. Yang tampil tulisan nama'); if (ada(T.favicon)) berkasGambar('tema.favicon', T.favicon); else INFO('tema.favicon', 'Kosong');
  if (mode !== 'hasil') for (const [k, n] of [['judul', 'Judul halaman'], ['deskripsi', 'Keterangan halaman']]) if (!ada(M[k]?.en) && !ada(M[k]?.id) && !(typeof M[k] === 'string' && M[k])) WARNING(`metadata.${k}`, `${n} kosong. Dipakai ${k === 'judul' ? 'nama penginapan' : web ? 'isi ringkas' : 'kalimat umum Panduan Tamu'}`);
  if (mode === 'bahan') {
    const a = ada(M.alamat) ? alamatSah(M.alamat) : ''; if (a === null) ERROR('metadata.alamat', `"${M.alamat}" bukan alamat web yang bisa dipakai`, 'Tulis seperti https://nama-villa.com'); else if (!a) WARNING('metadata.alamat', 'Domain belum ada. Alamat kanonis dan gambar pratinjau link tidak dibuat', 'Isi setelah domain ditentukan, lalu buat ulang');
    const g = M.ogGambar; if (!kosong(g)) { if (typeof g === 'string' && /^https:\/\//.test(g)) WARNING('metadata.ogGambar', 'Gambar pratinjau diambil dari alamat lain dan tidak bisa diperiksa', 'Lebih aman memakai foto di assets/foto/'); else { const f = typeof g === 'string' ? { foto: g } : g; if (!ada(f.foto)) ERROR('metadata.ogGambar', 'Bentuknya tidak dikenal', 'Tulis { foto: "assets/foto/depan.jpg", contoh: false }'); else { foto('metadata.ogGambar', f.foto, f.contoh); if (/\.svg$/i.test(f.foto)) ERROR('metadata.ogGambar', 'Gambar SVG tidak tampil di pratinjau link', 'Pakai JPG atau PNG'); } } } else INFO('metadata.ogGambar', 'Kosong. Link yang dibagikan tidak punya gambar');
  } else if (mode !== 'hasil') { if (ada(M.ogGambar) && !/^https:\/\//.test(typeof M.ogGambar === 'string' ? M.ogGambar : '')) ERROR('metadata.ogGambar', 'Harus alamat lengkap yang diawali https://', 'Bentuk { foto, contoh } hanya untuk folder bahan generator'); else if (!ada(M.ogGambar)) INFO('metadata.ogGambar', 'Kosong. Link yang dibagikan tidak punya gambar'); }
  if (mode !== 'bahan' && fs.existsSync(fh) && ada(V.nama) && !hapusKode(/<title>([^<]*)/.exec(fs.readFileSync(fh, 'utf8'))?.[1] || '').includes(V.nama) && !(mode === 'hasil' && ada(M.judul?.en || M.judul?.id || M.judul))) (mode ? ERROR : WARNING)('index.html, title', 'Belum memakai nama penginapan. Pratinjau link di WhatsApp akan salah (T25)', 'Buat foldernya dengan generator, atau ganti isi <title>');
  /* Data yang tidak dibeli */
  const lebih = P && mode !== 'bahan' ? diLuarPaket(V) : []; if (lebih.length) (mode ? ERROR : WARNING)('paket', `Ada data di luar paket yang tetap bisa dibaca orang: ${lebih.join(', ')} (T23)`, 'Buat foldernya dengan generator, atau hapus dari villa.js');
  return ASLI;
}
/* mode "": folder klien yang disusun sendiri. "bahan": folder bahan, sebelum generator. "hasil": folder web buatan generator. */
export function periksaFolder(f, m = '') {
  folder = f; mode = m; hasil = []; nama = '(belum terbaca)'; paket = '(belum terbaca)'; let V;
  try { V = periksa(); } catch (e) { ERROR('pemeriksa', `Berhenti karena data tidak terduga: ${e.message}`, 'Laporkan ke pembuat. Jangan tayangkan dulu'); }
  return { hasil, nama, paket, V: obj(V) ? V : undefined };
}
export const jumlah = (h, t) => h.filter(x => x.t === t).length;
export const KET = { ERROR: 'tidak boleh dipakai untuk tamu', WARNING: 'perlu dilihat pemilik', INFO: 'keterangan tambahan' };
export const daftarHasil = h => { const out = []; for (const t of ['ERROR', 'WARNING', 'INFO']) if (jumlah(h, t)) { out.push(`## ${t}: ${KET[t]} (${jumlah(h, t)})`, ''); for (const x of h.filter(x => x.t === t)) out.push(`- **${x.di}**: ${x.isi}.${x.saran ? ` ${x.saran}.` : ''}`); out.push(''); } return out; };
if (process.argv[1] && fs.existsSync(process.argv[1]) && fs.realpathSync(process.argv[1]) === fs.realpathSync(fileURLToPath(import.meta.url))) {
  const arg = process.argv.slice(2), iL = arg.indexOf('--laporan'), berkasLap = iL >= 0 ? arg.splice(iL, 2)[1] : null, m = arg.includes('--bahan') ? 'bahan' : arg.includes('--hasil') ? 'hasil' : '', tuju = arg.find(x => !x.startsWith('--'));
  if (!tuju || (iL >= 0 && !berkasLap)) { console.error('Tulis folder yang mau diperiksa. Contoh: node skrip/cek-data/cek-klien.mjs ../klien-nama-villa/web'); process.exit(2); }
  const r = periksaFolder(tuju, m), e = jumlah(r.hasil, 'ERROR'), w = jumlah(r.hasil, 'WARNING');
  const putusan = e ? `BELUM BOLEH TAYANG. Ada ${e} hal yang harus diperbaiki.` : w ? `Tidak ada ERROR, tetapi ada ${w} hal yang perlu dilihat pemilik.` : 'Tidak ada ERROR dan WARNING.';
  const teks = [`# Hasil pemeriksaan ${r.nama}`, '', `Paket: ${r.paket}`, '', `**${putusan}**`, '', ...daftarHasil(r.hasil), 'Pemeriksa ini tidak tahu apakah nomor, harga, foto, dan info darurat benar. Semuanya tetap harus dicek pemilik.'].join('\n') + '\n';
  if (berkasLap) { fs.writeFileSync(berkasLap, teks); console.log(`${putusan}\nLaporan: ${berkasLap}`); } else console.log(teks);
  process.exitCode = e ? 1 : 0;
}
