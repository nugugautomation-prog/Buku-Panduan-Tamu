/* Warna utama dari foto depan: rona yang paling banyak, digelapkan sampai tulisan putih terbaca. '' = foto tidak punya warna, pakai bawaan. */
globalThis.warnaDariFoto = rgba => {
  const kelompok = Array.from({ length: 12 }, () => [0, 0, 0, 0]);
  for (let i = 0; i < rgba.length; i += 4) {
    const r = rgba[i] / 255, g = rgba[i + 1] / 255, b = rgba[i + 2] / 255, a = Math.max(r, g, b), s = a - Math.min(r, g, b);
    /* Abu-abu, silau, dan gelap pekat tidak punya rona yang bisa dipakai. */
    if (a < .08 || a > .92 && s / a < .4 || s / a < .25) continue;
    const h = a === r ? (g - b) / s : a === g ? 2 + (b - r) / s : 4 + (r - g) / s, k = kelompok[Math.floor((h + 6) % 6 * 2)];
    k[0] += r; k[1] += g; k[2] += b; k[3]++;
  }
  const k = kelompok.reduce((a, x) => x[3] > a[3] ? x : a);
  if (k[3] < rgba.length / 4 * .05) return '';
  let c = k.slice(0, 3).map(x => x / k[3]);
  const terang = () => c.map(x => x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4).reduce((a, x, i) => a + x * [.2126, .7152, .0722][i], 0);
  /* Sasaran 4,6 supaya pembulatan ke #rrggbb tidak turun di bawah 4,5. */
  while (1.05 / (terang() + .05) < 4.6) c = c.map(x => x * .92);
  return '#' + c.map(x => Math.round(x * 255).toString(16).padStart(2, '0')).join('');
};
