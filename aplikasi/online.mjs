/* Alur tombol Online-kan: susun ulang panduan dari isian, baru unggah. Semua kegagalan jadi pesan untuk pemilik. */
import crypto from 'node:crypto';
import { buatContoh, susunVilla } from './contoh.mjs';
import { alamatUntuk, terbitkan, kembalikan, matikan, statusOnline, selaraskan, hapusOnline, jedakan } from './terbit.mjs';
const sidik = isian => crypto.createHash('sha256').update(JSON.stringify(susunVilla(isian))).digest('hex').slice(0, 16);
const sedang = new Map();
/* Satu penginapan satu pekerjaan. Ketukan kedua menunggu hasil yang sama, tidak mengunggah lagi. */
function sekali(folder, jenis, kerja) {
  const lama = sedang.get(folder); if (lama) return lama.jenis === jenis ? lama.janji : Promise.resolve({ berhasil: false, pesan: ['Masih ada pekerjaan online yang berjalan. Tunggu sebentar.'] });
  const janji = kerja().catch(e => ({ berhasil: false, pesan: [e.message] })).finally(() => sedang.delete(folder));
  sedang.set(folder, { jenis, janji }); return janji;
}
export async function lihatOnline(folder, slug, isian) {
  let status = null, alamatBaru = null, galat = '', takTahu = false;
  try { await selaraskan(folder, slug); } catch (e) { galat = e.message; }
  try { status = statusOnline(folder); takTahu = !!status?.takPasti; } catch (e) { galat = e.message; takTahu = true; }
  try { alamatBaru = await alamatUntuk(slug); } catch (e) { galat ||= e.message; }
  return { status, alamatBaru, galat, takTahu, berubah: !!status && status.sidik !== sidik(isian) };
}
export const onlinekan = (folder, slug, isian, setuju) => sekali(folder, 'terbit', async () => {
  const alamat = await alamatUntuk(slug);
  if (setuju !== alamat) return { berhasil: false, pesan: [`Alamatnya ${alamat}. Muat ulang halaman, lalu setujui alamat itu.`] };
  const c = await buatContoh(folder, isian); if (!c.berhasil) return c;
  await terbitkan(folder, slug, sidik(isian));
  return { berhasil: true, alamat, pesan: c.pesan };
});
export const balik = (folder, slug) => sekali(folder, 'kembali', async () => ({ berhasil: true, pesan: [], ...await kembalikan(folder, slug) }));
/* pindahkan() baru dijalankan setelah Cloudflare beres, supaya data tidak hilang sementara halamannya masih tayang. */
export const hapus = (folder, slug, pindahkan) => sekali(folder, 'hapus', async () => { await hapusOnline(folder, slug); pindahkan(); return { berhasil: true, pesan: [] }; });
const aman = s => String(s).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
const halamanJeda = nama => `<!doctype html>
<html lang="id"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${aman(nama)}</title>
<style>body{margin:0;font:18px/1.6 system-ui,sans-serif;color:#0b3038;background:#f4f7f7}main{max-width:480px;margin:0 auto;padding:48px 24px}h1{font-size:28px;line-height:1.25;margin:0 0 24px;overflow-wrap:anywhere}p{margin:0 0 20px}</style>
<main><h1>${aman(nama)}</h1><p>Panduan tamu sedang tidak tersedia. Silakan hubungi resepsionis.</p><p lang="en">The guest guide is not available right now. Please contact reception.</p></main></html>
`;
export const jeda = (folder, slug, isian) => sekali(folder, 'jeda', async () => { await jedakan(folder, slug, halamanJeda(isian.nama)); return { berhasil: true, pesan: [] }; });
export const mati = (folder, slug) => sekali(folder, 'mati', async () => { await matikan(folder, slug); return { berhasil: true, pesan: [] }; });
