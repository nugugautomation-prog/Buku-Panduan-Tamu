/* Hanya supaya bisa dipasang di HP. Data penginapan tidak disimpan: satu-satunya yang disimpan halaman pemberitahuan. */
const SIMPAN = 'putus-1';
addEventListener('install', e => e.waitUntil(caches.open(SIMPAN).then(c => c.add('/putus.html')).then(() => skipWaiting())));
addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(n => n !== SIMPAN).map(n => caches.delete(n)))).then(() => clients.claim())));
addEventListener('fetch', e => {
  if (e.request.mode !== 'navigate') return;
  const putus = () => caches.match('/putus.html');
  /* 502 sampai 504: perantara (tailscale serve) masih menjawab, tetapi aplikasinya mati. */
  e.respondWith(fetch(e.request).then(r => r.status >= 502 && r.status <= 504 ? putus() : r, putus));
});
