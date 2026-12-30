/* Satu kata sandi untuk halaman isian. Sesi disimpan di memori, jadi mulai ulang server berarti masuk lagi. */
import crypto from 'node:crypto';
const UMUR = 12 * 3600, BATAS = 5, TUNGGU = 60_000;
const sidik = s => crypto.createHash('sha256').update(String(s)).digest();
export function buatMasuk(sandi) {
  const sesi = new Map(), salah = new Map();
  const kue = req => /(?:^|;\s*)sesi=([a-f0-9]{64})/.exec(req.headers.cookie || '')?.[1];
  return {
    sah(req) { const k = kue(req); return !!k && sesi.get(k) > Date.now(); },
    coba(req, isi) {
      const dari = req.socket.remoteAddress, c = salah.get(dari) || { n: 0, sampai: 0 };
      if (c.sampai > Date.now()) return { status: 429 };
      if (!crypto.timingSafeEqual(sidik(isi), sidik(sandi))) { c.n++; if (c.n >= BATAS) { c.n = 0; c.sampai = Date.now() + TUNGGU; } salah.set(dari, c); return { status: 401 }; }
      salah.delete(dari); const k = crypto.randomBytes(32).toString('hex'); sesi.set(k, Date.now() + UMUR * 1000);
      return { status: 204, kue: `sesi=${k}; HttpOnly; SameSite=Strict; Path=/; Max-Age=${UMUR}` };
    },
    keluar(req) { sesi.delete(kue(req)); return 'sesi=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0'; },
  };
}
/* Dipakai halaman sandi dan halaman isian, supaya bisa dipasang di HP. */
export const kepalaHP = `<meta name="theme-color" content="#0d4a55"><link rel="manifest" href="/manifest.webmanifest"><link rel="icon" href="/ikon.svg"><link rel="apple-touch-icon" href="/ikon-192.png">`;
export const halamanMasuk = `<!doctype html><html lang="id"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Masuk</title>${kepalaHP}
<style>body{font:17px/1.5 system-ui,sans-serif;margin:0;padding:48px 20px;max-width:360px;margin-inline:auto}input,button{font:inherit;width:100%;box-sizing:border-box;min-height:48px;border-radius:10px;padding:8px 12px;margin-top:8px}input{border:1px solid #777}button{border:0;background:#0d4a55;color:#fff;font-weight:700}p{color:#a92c1b}</style>
<h1>Panduan Tamu</h1><form><label for="s">Kata sandi</label><input id="s" type="password" autocomplete="current-password" required><button>Masuk</button></form><p role="alert"></p>
<script>document.querySelector('form').onsubmit=async e=>{e.preventDefault();const r=await fetch('/masuk',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({sandi:document.querySelector('#s').value})});if(r.ok)location.reload();else document.querySelector('p').textContent=r.status===429?'Terlalu banyak percobaan. Tunggu satu menit, lalu coba lagi.':'Kata sandi salah. Coba lagi.'};navigator.serviceWorker?.register('/sw.js')</script></html>`;
