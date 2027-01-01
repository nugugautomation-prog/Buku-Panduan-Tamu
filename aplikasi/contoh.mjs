/* Menyusun folder bahan dari isian, lalu menjalankan Client Generator yang sudah ada. Aplikasi tidak membuat HTML sendiri.
   Hasil: DATA/<slug>/contoh/web. Contoh lama baru diganti setelah yang baru berhasil. */
import fs from 'node:fs'; import path from 'node:path'; import { execFile } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const GENERATOR = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'skrip', 'buat-klien', 'buat-klien.mjs');
const isi = x => String(x ?? '').trim() !== '';
const dua = x => Object.fromEntries(['id', 'en'].filter(k => isi(x?.[k])).map(k => [k, x[k].trim()]));
const ada = x => Object.keys(dua(x)).length > 0;
const foto = x => isi(x) ? { foto: x, contoh: false } : {};
const angka = x => typeof x === 'number' ? x : undefined;
const nomorKosong = d => !isi(d.n);
export function susunVilla(v) {
  return {
    paket: 'guest_directory_only', contoh: false,
    /* Satu kamar (atau belum didaftar): tamu tidak perlu ditanya nomornya. */
    ...(v.kamar.filter(isi).length < 2 ? { satuKamar: true } : {}), nama: v.nama.trim(), bahasaUtama: v.bahasaUtama,
    waResepsionis: v.waResepsionis, telResepsionis: v.telResepsionis,
    ...(isi(v.ulasanGoogle) ? { ulasanGoogle: v.ulasanGoogle.trim() } : {}),
    tema: { warna: { utama: v.warna || '' } },
    sampul: isi(v.sampul) ? foto(v.sampul) : undefined,
    penting: v.penting.filter(x => ada(x.j) && ada(x.i)).map(x => ({ j: dua(x.j), i: dua(x.i) })),
    caraPakai: v.caraPakai.filter(x => ada(x.q) || ada(x.a) || isi(x.foto)).map(x => ({ q: dua(x.q), a: dua(x.a), ...foto(x.foto) })),
    aturan: v.aturan.filter(ada).map(dua), minta: v.minta.filter(ada).map(dua), menuInfo: dua(v.menuInfo),
    menu: v.menu.map(k => ({ kelompok: dua(k.kelompok), isi: k.isi.filter(x => ada(x.n)).map(x => ({ n: dua(x.n), i: dua(x.i), harga: angka(x.harga), ...foto(x.foto) })) })).filter(k => k.isi.length),
    wisata: v.wisata.filter(x => isi(x.n)).map(x => ({ n: x.n.trim(), jenis: x.jenis || 'alam', menit: angka(x.menit), cari: x.cari || '', i: dua(x.i), tip: ada(x.tip) ? dua(x.tip) : undefined, ...foto(x.foto) })),
    transportasi: v.transportasi.filter(x => ada(x.n)).map(x => ({ n: dua(x.n), i: dua(x.i), harga: angka(x.harga) })),
    darurat: v.darurat.filter(x => ada(x.j)).map(x => ({ j: dua(x.j), n: String(x.n ?? '') })),
  };
}
/* Nama bagian di pesan pemeriksa diganti dengan nama yang dilihat di halaman isian. */
const SEBUT = [[/^ulasanGoogle/, 'Link ulasan Google'], [/^waResepsionis/, 'Nomor WhatsApp resepsionis'], [/^telResepsionis/, 'Telepon resepsionis'], [/^darurat/, 'Nomor darurat'], [/^caraPakai/, 'Cara pakai'], [/^wisata/, 'Tempat wisata'], [/^transportasi/, 'Transportasi'], [/^penting/, 'Info menginap'], [/^aturan/, 'Aturan'], [/^minta/, 'Permintaan tamu'], [/^menu/, 'Menu'], [/^sampul/, 'Foto depan'], [/^nama/, 'Nama penginapan']];
const sebut = k => { for (const [p, n] of SEBUT) if (p.test(k)) return k.replace(p, n); return k; };
function pesanDari(keluaran) {
  /* Hanya bagian ERROR. WARNING dan INFO bukan penghalang, dan isinya istilah teknis. */
  const galat = [...keluaran.split(/^## (?:WARNING|INFO)/m)[0].matchAll(/^- \*\*(.+?)\*\*: (.+)$/gm)].map(m => `${sebut(m[1])}: ${m[2].replace(/ Isi waResepsionis atau whatsapp\./, '').replace(/, dan nomor pemesanan tidak bisa menggantikannya/, '')}`);
  if (galat.length) return galat;
  const t = /TIDAK JADI\. (.+)/.exec(keluaran); return [t ? t[1] : 'Contoh tidak bisa dibuat. Lihat catatan server.'];
}
const jalankan = arg => new Promise(ya => execFile(process.execPath, [GENERATOR, ...arg], { timeout: 120_000, encoding: 'utf8' }, (e, out, err) => ya({ ok: !e, keluaran: `${out}\n${err}` })));
/* Baris yang terisi setengah tidak boleh hilang diam-diam. Nomornya sama dengan urutan di layar. */
function belumLengkap(v) {
  const h = [], BAWAAN = ['Check-out', 'Sarapan', 'Jam tenang'];
  v.penting.forEach((x, i) => { if (ada(x.j) && !ada(x.i) && !BAWAAN.includes(x.j.id)) h.push(`Info menginap baris ${i + 1}: isinya masih kosong.`); if (!ada(x.j) && ada(x.i)) h.push(`Info menginap baris ${i + 1}: judulnya masih kosong.`); });
  v.caraPakai.forEach((x, i) => { if ((ada(x.q) || ada(x.a) || isi(x.foto)) && !(ada(x.q) && ada(x.a))) h.push(`Cara pakai baris ${i + 1}: isi "Apa" dan "Caranya".`); });
  v.menu.forEach((k, i) => {
    k.isi.forEach((x, j) => { if (!ada(x.n) && (ada(x.i) || isi(x.harga) || isi(x.foto))) h.push(`Menu kelompok ${i + 1}, baris ${j + 1}: namanya masih kosong.`); });
    const terisi = k.isi.some(x => ada(x.n));
    if (terisi && !ada(k.kelompok)) h.push(`Menu kelompok ${i + 1}: nama kelompoknya masih kosong.`);
    if (!terisi && ada(k.kelompok) && !k.isi.some(x => ada(x.i) || isi(x.harga) || isi(x.foto))) h.push(`Menu kelompok ${i + 1}: daftarnya masih kosong.`);
  });
  v.wisata.forEach((x, i) => { const lain = ada(x.i) || ada(x.tip) || isi(x.menit) || isi(x.cari) || isi(x.foto); if (!isi(x.n) && lain) h.push(`Tempat wisata baris ${i + 1}: nama tempatnya masih kosong.`); if (isi(x.n) && !ada(x.i)) h.push(`Tempat wisata baris ${i + 1}: isi "Apa yang menarik".`); });
  v.transportasi.forEach((x, i) => { if (!ada(x.n) && (ada(x.i) || isi(x.harga))) h.push(`Transportasi baris ${i + 1}: jenisnya masih kosong.`); });
  v.darurat.forEach((x, i) => { if (!ada(x.j) && isi(x.n)) h.push(`Nomor darurat baris ${i + 1}: nama layanannya masih kosong.`); });
  return h;
}
/* Harga yang hampir pasti salah ketik. Pemeriksa memberi WARNING, tetapi pemilik alat harus melihatnya. */
const rp = n => 'Rp' + n.toLocaleString('id-ID');
const hargaAneh = v => [...v.menu.flatMap(k => k.isi), ...v.transportasi].filter(x => ada(x.n) && typeof x.harga === 'number' && x.harga > 0 && x.harga < 1000).map(x => `Harga ${x.n.id || x.n.en} hanya ${rp(x.harga)}. Periksa lagi angkanya.`);
const sedang = new Map();
async function susun(folder, v) {
  const punyaFoto = [v.sampul, ...v.caraPakai.map(x => x.foto), ...v.menu.flatMap(k => k.isi.map(x => x.foto)), ...v.wisata.map(x => x.foto)].some(isi);
  if (punyaFoto && !v.fotoAsli) return { berhasil: false, pesan: ['Centang dulu pernyataan foto asli di bagian Data dasar.'] };
  const kurang = belumLengkap(v); if (kurang.length) return { berhasil: false, pesan: kurang };
  for (const x of fs.readdirSync(folder)) if (x.startsWith('kerja-')) fs.rmSync(path.join(folder, x), { recursive: true, force: true });
  const kerja = fs.mkdtempSync(path.join(folder, 'kerja-')), bahan = path.join(kerja, 'bahan'), hasil = path.join(kerja, 'hasil');
  try {
    fs.mkdirSync(path.join(bahan, 'assets'), { recursive: true }); fs.mkdirSync(hasil);
    if (fs.existsSync(path.join(folder, 'assets'))) fs.cpSync(path.join(folder, 'assets'), path.join(bahan, 'assets'), { recursive: true });
    fs.writeFileSync(path.join(bahan, 'villa.js'), `const VILLA = ${JSON.stringify(susunVilla(v), null, 2)};\n`);
    const r = await jalankan([bahan, '--paket', 'guest_directory_only', '--tujuan', hasil, '--folder', 'contoh']);
    if (!r.ok) { console.log(r.keluaran); return { berhasil: false, pesan: pesanDari(r.keluaran) }; }
    const tujuan = path.join(folder, 'contoh'); fs.rmSync(tujuan, { recursive: true, force: true }); fs.renameSync(path.join(hasil, 'contoh'), tujuan);
    const klinik = v.darurat.some(d => /klinik|rumah sakit|puskesmas|dokter/i.test(d.j?.id || '') && !nomorKosong(d));
    return { berhasil: true, pesan: [...hargaAneh(v), ...(klinik ? [] : ['Nomor klinik atau rumah sakit terdekat belum diisi. Tanyakan ke pemilik penginapan.'])] };
  } finally { fs.rmSync(kerja, { recursive: true, force: true }); }
}
/* Satu penginapan disusun bergiliran, supaya dua ketukan tidak saling menimpa. */
export function buatContoh(folder, isian) {
  const antre = (sedang.get(folder) || Promise.resolve()).catch(() => { }).then(() => susun(folder, isian));
  sedang.set(folder, antre); return antre;
}
