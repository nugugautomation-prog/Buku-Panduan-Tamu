/* Kartu kamar, digambar di browser. Kata sandi WiFi tidak dikirim ke mana pun.
   Satu kartu A6 (1240 x 1748), empat kartu per lembar A4. */
const slugKamar = s => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 30);
/* Nomor di alamat harus sama dengan yang dibaca halaman tamu (#kamar-...). */
function daftarKamar(kamar) {
  const pakai = new Map(), lewat = [];
  for (const asli of kamar.map(x => String(x).trim()).filter(Boolean)) {
    const nama = asli.replace(/^kamar\s+/i, ''), slug = slugKamar(nama);
    if (!slug || pakai.has(slug)) lewat.push(asli); else pakai.set(slug, { nama, slug });
  }
  return { pakai: [...pakai.values()], lewat };
}
/* Tulisan di atas warna pilihan pemilik tetap terbaca: gelap di warna terang, putih di warna gelap. */
const terang = w => { const [r, g, b] = [1, 3, 5].map(i => { const c = parseInt(w.slice(i, i + 2), 16) / 255; return c <= .03928 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * g + .0722 * b > .18; };
/* Sama dengan template/index.html dan cek-klien.mjs. Dijaga oleh skrip/tes/data.py */
const linkUlasan=s=>/^https:\/\/(g\.page|maps\.app\.goo\.gl|goo\.gl|([a-z0-9-]+\.)*google\.(com|co\.id))\/[^\s"'<>]+$/i.test(String(s??'').trim())?String(s).trim():'';
const HURUF = 'system-ui, "Segoe UI", Roboto, sans-serif';
function muat(x, teks, ukuran, lebar, tebal = 400) { let u = ukuran; do x.font = `${tebal} ${u}px ${HURUF}`; while (x.measureText(teks).width > lebar && (u -= 2) > 18); }
function gambarQr(x, isi, X, Y, W) {
  const q = qrcode(0, 'M'); q.addData(unescape(encodeURIComponent(isi)), 'Byte'); q.make();
  const m = q.getModuleCount(), c = Math.floor(W / m), o = Math.floor((W - c * m) / 2); x.fillStyle = '#08343d';
  for (let r = 0; r < m; r++) for (let k = 0; k < m; k++) if (q.isDark(r, k)) x.fillRect(X + o + k * c, Y + o + r * c, c, c);
}
function lukisKartu(d, kamar) {
  const c = document.createElement('canvas'); c.width = 1240; c.height = 1748; const x = c.getContext('2d');
  const warna = /^#[0-9a-f]{6}$/i.test(d.warna) ? d.warna : '#0d4a55';
  const es = s => s.replace(/([\\;,":])/g, '\\$1'), { nama: ssid = '', sandi = '' } = d.wifi;
  const isiWifi = `WIFI:T:${sandi ? 'WPA' : 'nopass'};S:${es(ssid)};${sandi ? `P:${es(sandi)};` : ''};`, bawah = [`Web: ${d.alamat.replace(/^https?:\/\//, '')}`, ...(ssid ? [`WiFi: ${ssid}`, `Password: ${sandi || '-'}`] : [])];
  if (d.ulasan) return kartuUlasan(c, x, d, kamar, warna, ssid, isiWifi, bawah);
  x.fillStyle = '#fff'; x.fillRect(0, 0, 1240, 1748); x.fillStyle = warna; x.fillRect(0, 0, 1240, 430);
  x.fillStyle = terang(warna) ? '#08343d' : '#fff'; muat(x, d.nama, 100, 1080, 700); x.fillText(d.nama, 80, 180);
  x.font = `400 46px ${HURUF}`; x.fillText('Welcome · Selamat datang', 80, 260);
  muat(x, `Kamar ${kamar.nama}`, 72, 1080, 700); x.fillText(`Kamar ${kamar.nama}`, 80, 365);
  const sisi = (X, judul, baris, isi) => {
    x.textAlign = 'center'; x.fillStyle = '#08343d'; x.font = `700 54px ${HURUF}`; x.fillText(judul, X + 255, 560);
    x.font = `400 36px ${HURUF}`; x.fillText(baris[0], X + 255, 622); x.fillText(baris[1], X + 255, 670);
    gambarQr(x, isi, X, 720, 510); x.textAlign = 'left';
  };
  sisi(ssid ? 80 : 365, 'Guest Directory', ['Panduan Tamu', 'Food, trips, help'], `${d.alamat}/#kamar-${kamar.slug}`);
  if (ssid) sisi(650, 'WiFi', ['Scan to connect', 'Scan untuk tersambung'], isiWifi);
  x.fillStyle = '#eef4f5'; x.fillRect(0, 1330, 1240, 418); x.fillStyle = '#08343d'; x.font = `700 44px ${HURUF}`; x.fillText('No scanner? Tidak bisa scan?', 80, 1420);
  bawah.forEach((t, i) => { muat(x, t, 38, 1080); x.fillText(t, 80, 1496 + i * 64); });
  return c;
}
/* Susunan dengan QR ulasan. QR-nya menuju halaman ulasan di panduan, jadi link Google bisa diganti tanpa cetak ulang. */
function kartuUlasan(c, x, d, kamar, warna, ssid, isiWifi, bawah) {
  const gelap = '#08343d', tulis = (t, X, Y, u, l, tebal = 400) => { muat(x, t, u, l, tebal); x.fillText(t, X, Y); };
  x.fillStyle = '#fff'; x.fillRect(0, 0, 1240, 1748); x.fillStyle = warna; x.fillRect(0, 0, 1240, 330);
  x.fillStyle = terang(warna) ? gelap : '#fff'; tulis(d.nama, 80, 160, 92, 690, 700); tulis('Welcome · Selamat datang', 80, 240, 44, 1080);
  x.textAlign = 'right'; tulis(`Kamar ${kamar.nama}`, 1160, 160, 64, 360, 700);
  const sisi = (X, judul, baris, isi) => { x.textAlign = 'center'; x.fillStyle = gelap; tulis(judul, X + 235, 425, 50, 500, 700); tulis(baris, X + 235, 478, 35, 540); gambarQr(x, isi, X, 505, 470); };
  sisi(ssid ? 100 : 385, 'Guest Directory', 'Panduan Tamu', `${d.alamat}/#kamar-${kamar.slug}`);
  if (ssid) sisi(670, 'WiFi', 'Scan untuk tersambung', isiWifi);
  x.textAlign = 'left'; x.fillStyle = '#fff1dc'; x.fillRect(0, 1020, 1240, 400); x.fillStyle = gelap;
  tulis('How was your stay?', 80, 1116, 54, 680, 700); tulis('Bagaimana menginapnya?', 80, 1176, 42, 680, 700);
  ['Scan before you leave to share', 'an honest review on Google.', 'Scan sebelum pulang untuk memberi', 'ulasan jujur di Google.'].forEach((t, i) => tulis(t, 80, 1244 + i * 46, 36, 680));
  x.fillStyle = '#fff'; x.fillRect(800, 1040, 360, 360); gambarQr(x, `${d.alamat}/#ulasan`, 820, 1060, 320);
  x.fillStyle = '#eef4f5'; x.fillRect(0, 1420, 1240, 328); x.fillStyle = gelap; tulis('No scanner? Tidak bisa scan?', 80, 1496, 40, 1080, 700);
  bawah.forEach((t, i) => tulis(t, 80, 1560 + i * 58, 36, 1080));
  return c;
}
function lembarKartu(d, kamar) {
  return Array.from({ length: Math.ceil(kamar.length / 4) }, (_, i) => {
    const c = document.createElement('canvas'); c.width = 2480; c.height = 3508; const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, 2480, 3508);
    /* Kanvas dilepas sesudah dipakai, supaya HP tidak kehabisan memori. */
    kamar.slice(i * 4, i * 4 + 4).forEach((k, n) => { const kartu = lukisKartu(d, k); x.drawImage(kartu, n % 2 * 1240, (n >> 1) * 1754); kartu.width = 0; });
    x.strokeStyle = '#b9cdcf'; x.lineWidth = 2; x.setLineDash([18, 14]); x.beginPath(); x.moveTo(1240, 0); x.lineTo(1240, 3508); x.moveTo(0, 1754); x.lineTo(2480, 1754); x.stroke();
    const gambar = c.toDataURL('image/png'); c.width = 0; return gambar;
  });
}
