/* Supaya bisa dipasang di HP, dan menu Audit tetap terbuka saat server mati.
   Yang disimpan hanya halaman pemberitahuan dan alat audit kosong. Data penginapan tidak disimpan di sini. */
const SIMPAN = 'aplikasi-2', AUDIT = ['/audit', '/qrcode.js'];
addEventListener('install', e => e.waitUntil(caches.open(SIMPAN).then(c => c.addAll(['/putus.html', ...AUDIT].map(x => new Request(x, { cache: 'reload' })))).then(() => skipWaiting())));
addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(n => n !== SIMPAN).map(n => caches.delete(n)))).then(() => clients.claim())));
addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  /* Dari HP dulu supaya langsung terbuka, lalu yang terbaru diambil untuk pembukaan berikutnya. */
  if (e.request.method === 'GET' && u.origin === location.origin && AUDIT.includes(u.pathname)) {
    const baru = fetch(u.pathname, { cache: 'no-store' }).then(async r => { if (r.ok) await (await caches.open(SIMPAN)).put(u.pathname, r.clone()); return r; });
    e.waitUntil(baru.catch(() => { })); return e.respondWith(caches.match(u.pathname).then(a => a || baru));
  }
  if (e.request.mode !== 'navigate') return;
  const putus = () => caches.match('/putus.html');
  /* 502 sampai 504: perantara (tailscale serve) masih menjawab, tetapi aplikasinya mati. */
  e.respondWith(fetch(e.request).then(r => r.status >= 502 && r.status <= 504 ? putus() : r, putus));
});
