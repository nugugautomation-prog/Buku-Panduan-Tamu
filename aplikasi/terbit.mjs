/* Menayangkan folder contoh/web sebagai Worker berisi berkas statis (Direct Upload API Cloudflare).
   Catatan: DATA/<slug>/online.json { nama, alamat, aktif, tayang, versi: [{ id, waktu, sidik }], tertunda? }
   "jeda" berisi id halaman pemberitahuan selagi dijeda. Halaman itu tidak dihitung sebagai versi panduan.
   "tertunda" ditulis sebelum unggah. Bila tertinggal, hasilnya belum pasti dan dicocokkan lagi dengan Cloudflare.
   Lingkungan: CF_AKUN, CF_TOKEN, CF_URL (untuk tes). Token tidak pernah dicatat atau dikirim ke browser. */
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto';
const { CF_AKUN = '', CF_TOKEN = '', CF_URL = 'https://api.cloudflare.com/client/v4' } = process.env;
const HEADERS = `/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: DENY
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data:; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'
  X-Robots-Tag: noindex
`;
const JENIS = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.ico': 'image/x-icon', '.txt': 'text/plain' };
const ditolak = (pesan, status) => Object.assign(Error(pesan), { status });

async function panggil(cara, jalur, { isi, form, tiket } = {}) {
  if (!CF_AKUN || !CF_TOKEN) throw Error('Kunci Cloudflare belum diisi. Isi CF_AKUN dan CF_TOKEN di server.');
  let r; try {
    r = await fetch(`${CF_URL}/accounts/${CF_AKUN}/workers/${jalur}`, { method: cara, headers: { authorization: `Bearer ${tiket || CF_TOKEN}`, ...(isi ? { 'content-type': 'application/json' } : {}) }, body: form || (isi && JSON.stringify(isi)), signal: AbortSignal.timeout(120_000) });
  } catch { throw Error('Cloudflare tidak bisa dihubungi. Periksa internet server, lalu coba lagi.'); }
  const h = await r.json().catch(() => null);
  if (r.ok && h?.success !== false) return { status: r.status, hasil: h?.result };
  console.error(`Cloudflare ${cara} ${jalur}: ${r.status} ${(h?.errors || []).map(e => e.message).join('; ')}`);
  if (r.status === 401) throw ditolak('Kunci Cloudflare ditolak. Periksa CF_TOKEN di server, dan pastikan token punya izin "Workers Scripts: Edit".', 401);
  if (r.status === 404 && jalur === 'subdomain') throw ditolak('Nama akun workers.dev belum ada, atau CF_AKUN salah. Buka Workers & Pages di dashboard Cloudflare, lalu periksa keduanya.', 404);
  if (r.status === 403) throw ditolak('Kunci Cloudflare kurang izin. Tambahkan izin "Workers Scripts: Edit" pada token.', 403);
  throw ditolak(`Cloudflare menolak (${r.status}). Coba lagi nanti.`, r.status);
}

const berkas = (akar, di = '') => fs.readdirSync(path.join(akar, di), { withFileTypes: true }).flatMap(x => x.isDirectory() ? berkas(akar, `${di}${x.name}/`) : [di + x.name]);
const catatan = f => { try { return JSON.parse(fs.readFileSync(path.join(f, 'online.json'), 'utf8')); } catch (e) { if (e.code === 'ENOENT') return null; throw Error('Catatan online rusak. Jangan diunggah dulu; periksa berkas online.json.'); } };
const tulis = (f, c) => { const t = path.join(f, 'online.json.tmp'); fs.writeFileSync(t, JSON.stringify(c, null, 2) + '\n'); fs.renameSync(t, path.join(f, 'online.json')); };

export const alamatUntuk = async slug => `https://${slug}.${(await panggil('GET', 'subdomain')).hasil.subdomain}.workers.dev`;

async function unggahBerkas(slug, web) {
  const manifest = {}, isi = {};
  for (const n of berkas(web)) {
    const b = fs.readFileSync(path.join(web, n)), dasar = b.toString('base64'), akhir = path.extname(n).toLowerCase();
    const hash = crypto.createHash('sha256').update(dasar + akhir.slice(1)).digest('hex').slice(0, 32);
    manifest['/' + n] = { hash, size: b.length }; isi[hash] = { dasar, jenis: JENIS[akhir] || 'application/octet-stream' };
  }
  const sesi = (await panggil('POST', `scripts/${slug}/assets-upload-session`, { isi: { manifest } })).hasil;
  let selesai = sesi.buckets?.length ? null : sesi.jwt;
  for (const kelompok of sesi.buckets || []) {
    const form = new FormData(); for (const h of kelompok) form.append(h, new File([isi[h].dasar], h, { type: isi[h].jenis }), h);
    selesai = (await panggil('POST', 'assets/upload?base64=true', { form, tiket: sesi.jwt })).hasil?.jwt || selesai;
  }
  if (!selesai) throw Error('Unggahan berkas tidak selesai. Coba lagi.');
  return selesai;
}

/* Satu penginapan bergiliran, supaya pencocokan tidak menimpa unggahan yang sedang berjalan. */
const antre = new Map();
const giliran = (folder, kerja) => { const j = (antre.get(folder) || Promise.resolve()).catch(() => { }).then(kerja); antre.set(folder, j); return j; };

/* Versi sesudah yang sedang tayang sudah ditinggalkan. Isi yang sama persis tidak dihitung versi baru. */
function catatVersi(c, v) {
  const i = c.versi.findIndex(x => x.id === c.tayang), dasar = i < 0 ? [...c.versi] : c.versi.slice(0, i + 1);
  if (dasar.at(-1)?.sidik === v.sidik) dasar.pop();
  Object.assign(c, { tayang: v.id, versi: [...dasar, v].slice(-10) });
}
const idTayang = async slug => (await panggil('GET', `scripts/${slug}/deployments`)).hasil.deployments[0]?.versions[0].version_id;

/* Unggahan sebelumnya tidak selesai dengan jelas: tanyakan ke Cloudflare apa yang sebenarnya tayang. */
async function cocokkan(folder, slug) {
  const c = catatan(folder); if (!c?.tertunda) return;
  let id, aktif = false;
  try { id = await idTayang(slug); if (id) aktif = !!(await panggil('GET', `scripts/${slug}/subdomain`)).hasil.enabled; }
  catch (e) { if (e.status !== 404) throw e; }
  if (id) {
    if (c.tertunda.jeda) { if (id !== c.tayang) c.jeda = id; }
    else if (id !== c.tayang && id !== c.jeda) { catatVersi(c, { id, ...c.tertunda }); delete c.jeda; }
    c.aktif = aktif;
  }
  delete c.tertunda; tulis(folder, c);
}
export const selaraskan = (folder, slug) => giliran(folder, () => cocokkan(folder, slug));

export const terbitkan = (folder, slug, sidik = '') => giliran(folder, async () => {
  const web = path.join(folder, 'contoh', 'web'); if (!fs.existsSync(path.join(web, 'index.html'))) throw Error('Contoh belum dibuat.');
  const alamat = await alamatUntuk(slug); await cocokkan(folder, slug); let c = catatan(folder); const baru = !c;
  /* Nama yang sudah ada di akun dan bukan buatan aplikasi ini tidak boleh ditimpa. */
  if (baru && (await panggil('GET', 'scripts')).hasil.some(x => x.id === slug)) throw Error(`Nama "${slug}" sudah dipakai Worker lain di akun Cloudflare Anda, jadi tidak diunggah. Buat penginapan baru dengan nama yang sedikit berbeda.`);
  /* Ditandai milik aplikasi sebelum PUT, supaya kegagalan sesudahnya bisa dicoba lagi. */
  c ||= { nama: slug, alamat, aktif: false, tayang: null, versi: [] };
  const waktu = new Date().toISOString(), id = await pasang(folder, slug, web, c, { waktu, sidik }, baru);
  delete c.tertunda; delete c.jeda; Object.assign(c, { alamat, aktif: true }); catatVersi(c, { id, waktu, sidik }); tulis(folder, c);
  return { alamat, waktu };
});

/* Unggah satu folder ke Worker dan nyalakan alamatnya. "tertunda" dicatat lebih dulu; pemanggil yang menghapusnya bila berhasil. */
async function pasang(folder, slug, web, c, tertunda, baru = false) {
  const jwt = await unggahBerkas(slug, web);
  const form = new FormData(); form.append('metadata', new Blob([JSON.stringify({ compatibility_date: '2026-12-01', assets: { jwt, config: { _headers: HEADERS, html_handling: 'auto-trailing-slash' } } })], { type: 'application/json' }));
  c.tertunda = tertunda; tulis(folder, c);
  try { await panggil('PUT', `scripts/${slug}`, { form }); }
  catch (e) {
    /* 4xx: pasti ditolak. Selain itu (5xx, putus) bisa saja sudah tayang, jadi dicocokkan nanti. */
    if (e.status >= 400 && e.status < 500) { if (baru) fs.rmSync(path.join(folder, 'online.json')); else { delete c.tertunda; tulis(folder, c); } }
    throw e;
  }
  await panggil('POST', `scripts/${slug}/subdomain`, { isi: { enabled: true, previews_enabled: false } });
  return idTayang(slug);
}

/* Jeda: alamat tetap hidup, isinya diganti pemberitahuan. Online-kan menayangkan panduan lagi, jadi QR di kartu tidak berubah. */
export const jedakan = (folder, slug, halaman) => giliran(folder, async () => {
  await cocokkan(folder, slug); const c = catatan(folder); if (!c?.tayang) throw Error('Penginapan ini belum pernah online.');
  if (c.jeda && c.aktif) return;
  const web = path.join(folder, 'jeda', 'web'); fs.mkdirSync(web, { recursive: true }); fs.writeFileSync(path.join(web, 'index.html'), halaman);
  const id = await pasang(folder, slug, web, c, { jeda: true });
  delete c.tertunda; Object.assign(c, { aktif: true, jeda: id }); tulis(folder, c);
});

const sebelumnya = c => c.versi[c.versi.findIndex(v => v.id === c.tayang) - 1];

export const kembalikan = (folder, slug) => giliran(folder, async () => {
  await cocokkan(folder, slug); const c = catatan(folder), v = c && sebelumnya(c); if (!v) throw Error('Tidak ada versi sebelumnya.');
  if (c.jeda) throw Error('Panduan sedang dijeda. Tekan Online-kan dulu.');
  await panggil('POST', `scripts/${slug}/deployments`, { isi: { strategy: 'percentage', versions: [{ version_id: v.id, percentage: 100 }] } });
  c.tayang = v.id; tulis(folder, c); return { alamat: c.alamat, waktu: v.waktu };
});

export const matikan = (folder, slug) => giliran(folder, async () => {
  await cocokkan(folder, slug); const c = catatan(folder); if (!c?.versi.length) throw Error('Penginapan ini belum pernah online.');
  await panggil('POST', `scripts/${slug}/subdomain`, { isi: { enabled: false } }); c.aktif = false; tulis(folder, c);
});

/* Hanya Worker yang dicatat aplikasi ini yang dihapus. 404 belum tentu "sudah hilang" (akun bisa salah), jadi dicek di daftar. */
export const hapusOnline = (folder, slug) => giliran(folder, async () => {
  if (!catatan(folder)) return;
  try { await panggil('DELETE', `scripts/${slug}`); }
  catch (e) { if (e.status !== 404 || (await panggil('GET', 'scripts')).hasil.some(x => x.id === slug)) throw e; }
});

export function statusOnline(folder) {
  const c = catatan(folder), v = c?.versi.find(x => x.id === c.tayang);
  if (!v) return c?.tertunda ? { alamat: c.alamat, aktif: false, waktu: c.tertunda.waktu, sidik: c.tertunda.sidik, bisaKembali: false, takPasti: true } : null;
  return { alamat: c.alamat, aktif: c.aktif, jeda: !!c.jeda, waktu: v.waktu, sidik: v.sidik, bisaKembali: !!sebelumnya(c), takPasti: !!c.tertunda };
}
