/* Membuat versi Inggris lewat Workers AI. Yang dikirim hanya teks dua bahasa; nama, nomor, dan harga tidak.
   Lingkungan: CF_AKUN, CF_TOKEN (boleh kosong, lalu tidak diterjemahkan), CF_URL (untuk tes). */
const MODEL = '@cf/meta/m2m100-1.2b';
const { CF_AKUN = '', CF_TOKEN = '', CF_URL = 'https://api.cloudflare.com/client/v4' } = process.env;
async function satu(teks) {
  const r = await fetch(`${CF_URL}/accounts/${CF_AKUN}/ai/run/${MODEL}`, { method: 'POST', headers: { authorization: `Bearer ${CF_TOKEN}`, 'content-type': 'application/json' }, body: JSON.stringify({ text: teks, source_lang: 'id', target_lang: 'en' }), signal: AbortSignal.timeout(20_000) });
  const h = r.ok && (await r.json()).result?.translated_text; if (typeof h !== 'string' || !h.trim()) throw Object.assign(Error(`terjemahan gagal (${r.status})`), { status: r.status }); return h.trim();
}
/* Semua teks dua bahasa di dalam isian: objek yang punya "id" dan "en". */
const teksDua = (x, a = []) => { if (x && typeof x === 'object') { if (typeof x.id === 'string' && typeof x.en === 'string') a.push(x); else Object.values(x).forEach(y => teksDua(y, a)); } return a; };
/* Mengubah isian di tempat. Mengembalikan peringatan, atau '' bila semua beres.
   Bahasa Inggris yang diketik sendiri (otomatis: false) tidak pernah ditimpa. */
export async function lengkapiInggris(isian) {
  const perlu = [];
  for (const d of teksDua(isian)) {
    if (!d.id.trim()) { if (d.otomatis) d.en = ''; continue; }
    if (!d.en.trim() || (d.otomatis && d.sumber !== d.id)) { d.en = ''; perlu.push(d); }
  }
  if (!perlu.length) return '';
  if (!CF_AKUN || !CF_TOKEN) return 'Kunci Cloudflare belum diisi, jadi versi Inggris belum dibuat.';
  let salah = null;
  /* Lima sekaligus. Begitu satu gagal, sisanya tidak dicoba. */
  const antre = [...perlu];
  await Promise.all(Array.from({ length: 5 }, async () => { for (let d; !salah && (d = antre.shift());) try { const sumber = d.id; d.en = await satu(sumber); d.otomatis = true; d.sumber = sumber; } catch (e) { salah = e; } }));
  if (!salah) return '';
  console.error(salah.message);
  return [401, 403].includes(salah.status) ? 'Kunci Cloudflare ditolak, jadi sebagian versi Inggris belum dibuat.' : 'Terjemahan belum berhasil, jadi sebagian versi Inggris kosong. Coba tekan Simpan lagi nanti.';
}
