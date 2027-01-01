/* Halaman isian. Bentuk layar mengikuti daftar BAGIAN di bawah. */
const $ = s => document.querySelector(s), buat = (tag, atr = {}, ...anak) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(atr)) if (k in e && k !== 'list') e[k] = v; else e.setAttribute(k, v); e.append(...anak.filter(x => x != null)); return e; };
const d2 = () => ({ id: '', en: '', otomatis: false });
/* Teks siap pakai. Ditandai otomatis supaya diterjemahkan lagi bila Indonesianya diubah. */
const siap = (id, en) => ({ id, en, otomatis: true, sumber: id });
const CEPAT = {
  caraPakai: [['Air panas', 'Hot water'], ['AC', 'Air conditioner'], ['TV', 'TV']],
  aturan: [['Dilarang merokok di dalam kamar', 'No smoking in the room'], ['Matikan AC dan lampu saat keluar', 'Turn off the AC and lights when you leave'], ['Hewan peliharaan tidak diperbolehkan', 'Pets are not allowed'], ['Tamu dari luar lapor ke resepsionis', 'Visitors must report to reception']],
  minta: [['Selimut tambahan', 'Extra blanket'], ['Bantal tambahan', 'Extra pillow'], ['Sabun dan sampo', 'Soap and shampoo'], ['Setrika', 'Iron']],
  menu: [['Minuman', 'Drinks'], ['Makanan', 'Food']],
};
const CONTOH_INFO = { 'Check-out': 'Contoh: Paling lambat jam 12.00', Sarapan: 'Contoh: Sarapan jam 07.00 sampai 10.00 di teras', 'Jam tenang': 'Contoh: Mulai jam 22.00' };
/* Tulisan di daftar menu mengikuti nama kelompoknya. */
const jenisMenu = n => /\b(minum\w*|drinks?|kopi|coffee|teh|jus|juice)\b/i.test(n) ? 'minuman' : /\b(makan\w*|food|sarapan|breakfast|camilan|snacks?)\b/i.test(n) ? 'makanan' : 'menu';
function rapikan() {
  if (!isian) return;
  isian.menu.forEach((k, i) => {
    const kata = jenisMenu(k.kelompok.id);
    for (const e of document.querySelectorAll(`[data-k^="menu.${i}.isi."][data-k$=".n.id"]`)) e.closest('label').firstChild.textContent = `Nama ${kata}`;
    const t = document.querySelector(`[data-tambah="menu.${i}.isi"]`); if (t) t.textContent = `Tambah ${kata}`;
  });
  for (const e of document.querySelectorAll('[data-contoh]')) e.hidden = !masihContoh(ambil(e.dataset.contoh));
  const sisa = $('#sisa'); if (sisa) { const n = hitungContoh(isian); sisa.textContent = n ? `${n} contoh belum diperiksa.` : ''; }
  for (const d of document.querySelectorAll('details.lipat')) judulKartu(d);
  daftarContoh();
  isian.penting.forEach((x, i) => { const e = document.querySelector(`[data-k="penting.${i}.i.id"]`); if (e) e.placeholder = CONTOH_INFO[x.j.id] || 'Contoh: Jam 14.00'; });
  for (const b of document.querySelectorAll('details.bagian')) {
    const n = b.dataset.daftar && ambil(b.dataset.daftar).length, s = b.querySelector('summary small');
    const c = b.querySelectorAll('[data-contoh]:not([hidden])').length;
    const dasar = b.id === 'b-dasar', kurang = dasar ? KURANG() : [], ada = dasar ? !kurang.length : b.id === 'b-kamar' && (isian.kamar.length || isian.wifi.nama), bebas = BOLEH_KOSONG.includes(b.id.slice(2));
    b.dataset.keadaan = c ? 'cek' : n || ada ? 'siap' : bebas ? 'bebas' : 'kosong';
    if (s) s.textContent = n ? `${n} baris${c ? `, ${c} contoh` : ''}` : ada ? 'terisi' : kurang.length ? `kurang ${kurang.slice(0, 2).join(', ')}` : bebas ? 'boleh kosong' : 'belum diisi';
    const semua = b.querySelector('.semua-benar'); if (semua) { semua.hidden = c < 2; semua.textContent = `Semua ${c} contoh di sini sudah benar`; }
  }
  petunjuk();
}
/* Yang wajib di Data dasar, supaya panduan bisa ditayangkan. */
const KURANG = () => [[isian.sampul, 'foto'], [isian.waResepsionis, 'WhatsApp'], [isian.telResepsionis, 'telepon'], [!isian.sampul || isian.fotoAsli, 'centang foto asli']].filter(([x]) => !x).map(([, t]) => t);
const BOLEH_KOSONG = ['menu', 'wisata', 'transportasi'];
/* Bagian yang boleh kosong tidak dihitung selama memang kosong. */
function petunjuk() {
  const maju = $('#maju'); if (!maju) return;
  const hitung = [...document.querySelectorAll('details.bagian')].filter(b => b.dataset.keadaan !== 'bebas'), siap = hitung.filter(b => b.dataset.keadaan === 'siap').length, lanjut = hitung.find(b => b.dataset.keadaan !== 'siap');
  maju.querySelector('p').textContent = `${siap} dari ${hitung.length} bagian siap`; Object.assign(maju.querySelector('progress'), { max: hitung.length, value: siap });
  const t = $('#terus'); t.dataset.ke = lanjut ? lanjut.id.slice(2) : ''; t.textContent = lanjut ? `Lanjutkan: ${BAGIAN.find(b => b.id === t.dataset.ke).judul}` : 'Semua siap. Lihat contoh';
}
const kotakMaju = () => buat('section', { id: 'maju' }, buat('p', { id: 'maju-teks' }), buat('progress', { 'aria-labelledby': 'maju-teks' }),
  buat('button', { type: 'button', id: 'terus', className: 'utama', onclick: e => pindah(e.currentTarget.dataset.ke ? `#${slug}/isi/${e.currentTarget.dataset.ke}` : `#${slug}/lihat`) }));
/* Tiap contoh yang belum diperiksa jadi satu baris yang membawa ke tempatnya. */
function daftarContoh() {
  const kotak = $('#belum'); if (!kotak) return;
  const tanda = [...document.querySelectorAll('[data-contoh]:not([hidden])')];
  kotak.hidden = !tanda.length;
  $('#daftar-contoh').replaceChildren(...tanda.map(e => {
    const d = e.closest('details.bagian'), b = BAGIAN.find(x => `b-${x.id}` === d.id);
    return buat('li', {}, buat('button', { type: 'button', onclick: () => { pindah(`#${slug}/isi/${b.id}`); for (let k = e.closest('details.lipat'); k; k = k.parentElement.closest('details.lipat')) k.open = true; e.scrollIntoView({ block: 'center' }); } }, buat('strong', {}, b.judul), ambil(e.dataset.contoh).id));
  }));
}
addEventListener('input', rapikan);
const BAGIAN = [
  { id: 'dasar', judul: 'Data dasar', buka: true, isi: [
    ['sampul', 'Foto depan penginapan', 'foto'],
    ['nama', 'Nama penginapan', 'teks'],
    ['waResepsionis', 'Nomor WhatsApp resepsionis', 'telepon', 'Semua pesan tamu masuk ke nomor ini. Contoh: 0812 0000 0000'],
    ['telResepsionis', 'Telepon resepsionis untuk keadaan darurat', 'telepon', 'Pilih nomor yang diangkat 24 jam'],
    ['ulasanGoogle', 'Link ulasan Google (boleh kosong)', 'url', 'Dari pemilik: buka profilnya di Google Maps, pilih Minta ulasan, lalu salin linknya. Kalau diisi, tamu melihat tombol ulasan'],
    ['bahasaUtama', 'Bahasa awal untuk tamu asing', { en: 'Inggris', id: 'Indonesia' }, 'Tamu tetap bisa mengganti bahasa sendiri'],
    ['warna', 'Warna utama', 'warna'],
    ['fotoAsli', 'Semua foto yang saya pasang asli milik penginapan ini dan sudah diizinkan pemiliknya', 'centang'],
  ] },
  { id: 'info', judul: 'Info menginap', isi: [['penting', '', { butir: [['j', 'Judul', 'dwi', 'Contoh: Check-in'], ['i', 'Isi', 'dwi']], tambah: 'Tambah info' }]] },
  { id: 'cara', judul: 'Cara pakai', isi: [['caraPakai', '', { butir: [['q', 'Apa', 'dwi', 'Contoh: Air panas'], ['a', 'Caranya', 'panjang-dwi', 'Contoh: Putar keran ke kiri, lalu tunggu satu menit'], ['foto', 'Foto', 'foto']], tambah: 'Tambah cara pakai' }]] },
  { id: 'aturan', judul: 'Aturan', isi: [['aturan', '', { satu: ['Aturan', 'dwi', 'Contoh: Merokok hanya di luar ruangan'], tambah: 'Tambah aturan' }]] },
  { id: 'minta', judul: 'Yang bisa diminta tamu', isi: [['minta', '', { satu: ['Permintaan', 'dwi'], tambah: 'Tambah permintaan' }]] },
  { id: 'menu', judul: 'Makanan dan minuman', isi: [
    ['menuInfo', 'Keterangan menu', 'dwi', 'Contoh: Pesan sebelum jam 20.00'],
    ['menu', '', { butir: [['kelompok', 'Nama kelompok', 'dwi', 'Contoh: Minuman'], ['isi', '', { butir: [['n', 'Nama menu', 'dwi'], ['i', 'Isi dan bahan pemicu alergi', 'dwi', 'Contoh: Berisi telur dan kacang'], ['harga', 'Harga (Rp)', 'angka', 'Angka saja, tanpa titik'], ['foto', 'Foto', 'foto']], tambah: 'Tambah isi' }]], tambah: 'Tambah daftar lain' }],
  ] },
  { id: 'wisata', judul: 'Tempat wisata', isi: [['wisata', '', { butir: [['n', 'Nama tempat', 'teks'], ['jenis', 'Jenis', { pantai: 'Pantai', alam: 'Alam', budaya: 'Budaya' }], ['menit', 'Lama perjalanan naik mobil (menit)', 'angka'], ['cari', 'Kata pencarian di Google Maps', 'teks', 'Kosongkan bila sama dengan nama tempat'], ['i', 'Apa yang menarik', 'panjang-dwi'], ['tip', 'Saran untuk tamu', 'dwi', 'Contoh: Datang pagi agar tidak panas'], ['foto', 'Foto', 'foto']], tambah: 'Tambah tempat' }]] },
  { id: 'transportasi', judul: 'Transportasi', isi: [['transportasi', '', { butir: [['n', 'Jenis', 'dwi', 'Contoh: Sewa motor'], ['i', 'Cara memesan', 'dwi'], ['harga', 'Harga (Rp)', 'angka']], tambah: 'Tambah transportasi' }]] },
  { id: 'darurat', judul: 'Nomor darurat', isi: [['darurat', '', { butir: [['j', 'Layanan', 'dwi'], ['n', 'Nomor', 'telepon', 'Coba dulu dari lokasi penginapan. Jangan dikira-kira']], tambah: 'Tambah nomor' }]] },
  { id: 'kamar', judul: 'Kamar dan WiFi (untuk kartu kamar)', isi: [
    ['kamar', '', { satu: ['Nomor atau nama kamar', 'teks', 'Contoh: 3 atau Laut'], tambah: 'Tambah kamar', keterangan: 'Tamu hanya ditanya nomor kamar kalau ada 2 kamar atau lebih.' }],
    ['wifi.nama', 'Nama WiFi', 'teks'],
    ['wifi.sandi', 'Kata sandi WiFi', 'teks', 'Hanya untuk dicetak di kartu kamar. Tidak ikut online'],
  ] },
];
let slug = '', isian = null, berubah = false;
/* Foto yang masih diunggah. Simpan menunggunya, supaya alamatnya tidak hilang. */
const unggahan = new Set();
const status = t => { $('#status').textContent = t; };
/* Selagi menyimpan, menayangkan, atau menghapus, penginapan tidak boleh ditinggalkan: hasilnya milik penginapan itu. */
let sibuk = 0;
const kerja = fn => async (...a) => { sibuk++; try { return await fn(...a); } finally { sibuk--; } };
const tahan = () => status('Tunggu sampai pekerjaan ini selesai.');
const tandai = () => { berubah = true; status('Belum disimpan'); $('#hasil-lihat')?.replaceChildren(); if ($('#kartu img')) isiKartu(); isiPesan(); queueMicrotask(rapikan); };
/* Satu perubahan terakhir bisa dibatalkan. Tawarannya hilang saat pindah bagian atau saat ada hapusan berikutnya. */
function tawarkanBatal(teks, kembalikan) {
  $('#batal')?.remove(); if (!teks) return;
  const kotak = buat('div', { id: 'batal' }, buat('span', { role: 'status' }, teks), buat('button', { type: 'button', onclick: () => { kotak.remove(); kembalikan(); tandai(); rapikan(); } }, 'Batalkan'));
  $('#bar').prepend(kotak);
}
const ambil = j => j.split('.').reduce((o, k) => o[k], isian);
const taruh = (j, v) => { const p = j.split('.'), k = p.pop(), o = p.reduce((o, x) => o[x], isian); o[k] = v; tandai(); };
addEventListener('beforeunload', e => { if (berubah) e.preventDefault(); });

async function panggil(jalur, atur = {}) {
  let r; try { r = await fetch(jalur, atur); } catch { throw Error('Server tidak bisa dihubungi. Periksa WiFi atau Tailscale.'); }
  /* Jangan memuat ulang selagi ada isian yang belum disimpan. */
  if (r.status === 401) { if (berubah) { mintaSandi(); throw Error('Sesi habis. Masukkan kata sandi di bawah, lalu tekan Simpan.'); } location.reload(); }
  if (!r.ok) throw Error(await r.text() || 'Gagal');
  return r.status === 204 ? null : r.json();
}
/* Aplikasi di HP tidak punya tab lain, jadi masuk lagi dilakukan di sini supaya isian tidak hilang. */
function mintaSandi() {
  if ($('#sesi')) return;
  const sandi = buat('input', { type: 'password', autocomplete: 'current-password', required: true }), pesan = buat('p', { role: 'alert' });
  const form = buat('form', { id: 'sesi', onsubmit: async e => {
    e.preventDefault(); let r; try { r = await fetch('/masuk', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ sandi: sandi.value }) }); } catch { return pesan.textContent = 'Server tidak bisa dihubungi. Periksa WiFi atau Tailscale.'; }
    if (!r.ok) return pesan.textContent = r.status === 429 ? 'Terlalu banyak percobaan. Tunggu satu menit.' : 'Kata sandi salah. Coba lagi.';
    form.remove(); status('Sudah masuk lagi. Tekan Simpan.');
  } }, buat('label', {}, 'Kata sandi', sandi), buat('button', { className: 'utama' }, 'Masuk lagi'), pesan);
  $('#bar').prepend(form);
}
const kirim = (jalur, cara, isi) => panggil(jalur, { method: cara, headers: { 'content-type': 'application/json' }, body: JSON.stringify(isi) });

/* Foto diperkecil di browser. Menggambar ulang di canvas juga membuang data lokasi. */
async function kirimFoto(file) {
  let g; try { g = await createImageBitmap(file, { imageOrientation: 'from-image' }); } catch { throw Error('Berkas itu bukan foto yang bisa dibaca. Pilih foto JPG atau PNG.'); }
  const s = Math.min(1, 1600 / Math.max(g.width, g.height)), c = buat('canvas', { width: Math.round(g.width * s), height: Math.round(g.height * s) }), x = c.getContext('2d');
  x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(g, 0, 0, c.width, c.height);
  const b = await new Promise(r => c.toBlob(r, 'image/jpeg', .82));
  return (await panggil(`/api/${slug}/foto`, { method: 'POST', headers: { 'content-type': 'image/jpeg' }, body: b })).alamat;
}

/* Warna mengikuti foto depan, kecuali sudah dipilih tangan. Isian lama tanpa tanda: yang sudah berwarna dianggap pilihan tangan. */
const warnaTangan = () => isian.warnaManual ?? !!isian.warna;
async function warnaFoto(sumber) {
  const g = await createImageBitmap(sumber), c = buat('canvas', { width: 64, height: 64 }), x = c.getContext('2d');
  x.drawImage(g, 0, 0, 64, 64); return warnaDariFoto(x.getImageData(0, 0, 64, 64).data);
}
/* Garis di bawah judul ikut warna penginapan. Garis, bukan latar, supaya warna muda pilihan tangan tidak membuat judul sulit dibaca. */
const garisJudul = w => { $('header').style.borderBottomColor = w || ''; };
function pakaiWarna(w) {
  garisJudul(w);
  isian.warnaManual = false; isian.warna = w; tandai();
  const e = $('[data-k="warna"]'); if (e) e.value = w || '#0d4a55';
}

function kolom(jalur, label, jenis, bantuan) {
  const contoh = bantuan?.startsWith('Contoh:') ? bantuan : '';
  const kepala = () => [label, bantuan && !contoh ? buat('small', {}, bantuan) : null];
  /* Angka diketik sebagai teks: "30.000" berarti tiga puluh ribu, bukan 30. */
  const masukan = (j, tipe, panjang) => { const angka = tipe === 'angka', e = buat(panjang ? 'textarea' : 'input', panjang ? { rows: 3 } : { type: angka ? 'text' : tipe }); if (angka) e.inputMode = 'numeric'; e.dataset.k = j; e.value = ambil(j) ?? ''; if (contoh && !j.endsWith('.en')) e.placeholder = contoh; e.oninput = () => { const d = e.value.replace(/\D/g, ''); taruh(j, angka ? (d ? Number(d) : '') : e.value); }; return e; };
  if (jenis === 'dwi' || jenis === 'panjang-dwi') {
    const panjang = jenis === 'panjang-dwi', id = masukan(`${jalur}.id`, 'text', panjang), en = masukan(`${jalur}.en`, 'text', panjang);
    en.addEventListener('input', () => taruh(`${jalur}.otomatis`, false));
    const tanda = buat('p', { className: 'tanda-contoh', hidden: true }, 'Contoh, periksa dulu ', buat('button', { type: 'button', onclick: () => { delete ambil(jalur).contoh; tandai(); rapikan(); } }, 'Sudah benar')); tanda.dataset.contoh = jalur;
    return buat('div', {}, buat('label', {}, ...kepala(), id), tanda, buat('details', { className: 'en' }, buat('summary', {}, 'Versi Inggris'), en));
  }
  if (jenis === 'foto') {
    const kotak = buat('div', { className: 'foto' }), gambar = () => {
      const u = ambil(jalur), pilih = buat('input', { type: 'file', accept: 'image/*', className: 'sembunyi' }); pilih.dataset.foto = jalur;
      pilih.onchange = () => {
        if (!pilih.files[0]) return; const di = slug; status('Mengunggah foto…');
        const berkas = pilih.files[0], u = kirimFoto(berkas).then(async a => { if (slug !== di) return; taruh(jalur, a); if (jalur === 'sampul' && !warnaTangan()) { const w = await warnaFoto(berkas).catch(() => null); if (slug !== di) return; if (w !== null) pakaiWarna(w); } gambar(); status('Foto terpasang. Tekan Simpan.'); }, e => status(e.message)).finally(() => unggahan.delete(u));
        unggahan.add(u);
      };
      kotak.replaceChildren(buat('p', { className: 'judul' }, label), u ? buat('img', { loading: 'lazy', src: `/foto/${slug}/${u.split('/').pop()}`, alt: '' }) : '', buat('div', { className: 'aksi' }, buat('label', { className: 'tombol' }, u ? 'Ganti foto' : 'Pilih foto', pilih), u ? buat('button', { type: 'button', onclick: () => { taruh(jalur, ''); gambar(); } }, 'Hapus foto') : ''));
    }; gambar(); return kotak;
  }
  if (jenis === 'centang') { const e = buat('input', { type: 'checkbox', checked: !!ambil(jalur) }); e.dataset.k = jalur; e.onchange = () => taruh(jalur, e.checked); return buat('label', {}, e, ' ', label); }
  if (jenis === 'warna') { const e = buat('input', { type: 'color', value: ambil(jalur) || '#0d4a55' }); e.dataset.k = jalur; e.oninput = () => { isian.warnaManual = true; taruh(jalur, e.value); garisJudul(e.value); };
    const ikut = buat('button', { type: 'button', onclick: async () => {
      if (!isian.sampul) return status('Pasang foto depan dulu.');
      const di = slug;
      try { const w = await warnaFoto(await (await fetch(`/foto/${di}/${isian.sampul.split('/').pop()}`)).blob()); if (slug !== di) return; pakaiWarna(w); status(w ? 'Warna mengikuti foto. Tekan Simpan.' : 'Foto ini hampir tanpa warna, jadi dipakai warna bawaan.'); } catch { status('Foto depan tidak bisa dibaca. Coba lagi.'); }
    } }, 'Pakai warna dari foto');
    return buat('div', {}, buat('label', {}, label, ' ', e), buat('small', {}, 'Mengikuti foto depan, kecuali Anda memilih sendiri'), buat('div', { className: 'aksi' }, ikut)); }
  if (typeof jenis === 'object' && !jenis.tambah) {
    if (!ambil(jalur)) { const p = jalur.split('.'), k = p.pop(); p.reduce((o, x) => o[x], isian)[k] = Object.keys(jenis)[0]; }
    const e = buat('select', {}, ...Object.entries(jenis).map(([v, t]) => buat('option', { value: v }, t))); e.dataset.k = jalur; e.value = ambil(jalur); e.onchange = () => taruh(jalur, e.value); return buat('label', {}, ...kepala(), e);
  }
  if (typeof jenis === 'object') return daftar(jalur, jenis);
  return buat('label', {}, ...kepala(), masukan(jalur, jenis === 'angka' ? 'angka' : jenis === 'telepon' ? 'tel' : jenis === 'url' ? 'url' : 'text'));
}

/* Baris yang berisi beberapa kotak jadi kartu tertutup. Yang sedang dibuka diingat walau daftarnya digambar ulang. */
const terbuka = new WeakSet();
const teksNilai = x => String((typeof x === 'object' && x ? x.id : x) ?? '').trim();
function judulKartu(d) {
  const [utama, kedua] = d.dataset.kunci.split(','), baris = ambil(d.dataset.baris), lihat = teksNilai(baris[kedua]);
  d.firstChild.replaceChildren(buat('strong', {}, teksNilai(baris[utama]) || 'Belum diberi nama'), buat('small', {}, [d.querySelector('[data-contoh]:not([hidden])') ? 'periksa contoh' : '', lihat].filter(Boolean).join(' · ')));
}
const kosongKolom = jenis => jenis === 'dwi' || jenis === 'panjang-dwi' ? d2() : typeof jenis === 'object' && jenis.tambah ? [] : '';
function daftar(jalur, atur) {
  const kotak = buat('div'), gambar = () => {
    const isi = ambil(jalur).map((_, i) => {
      const j = `${jalur}.${i}`, anak = atur.satu ? [kolom(j, ...atur.satu)] : atur.butir.map(([k, l, t, b]) => kolom(`${j}.${k}`, l, t, b));
      const hapus = buat('div', { className: 'aksi' }, buat('button', { type: 'button', onclick: () => {
        const [lama] = ambil(jalur).splice(i, 1); tandai(); gambar();
        tawarkanBatal('Baris dihapus.', () => { ambil(jalur).splice(i, 0, lama); kotak.isConnected ? gambar() : tampilForm(); });
      } }, 'Hapus'));
      if (atur.satu) {
        const t = hapus.firstChild; t.className = 'buang'; t.setAttribute('aria-label', 'Hapus'); t.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 7h14M10 7V4h4v3M7 7l1 13h8l1-13"/></svg>';
        return buat('div', { className: 'butir satu' }, ...anak, t);
      }
      const baris = ambil(jalur)[i], d = buat('details', { className: 'butir lipat', open: terbuka.has(baris) }, buat('summary'), ...anak, hapus);
      d.dataset.baris = j; d.dataset.kunci = atur.butir.slice(0, 2).map(([k]) => k).join(',');
      d.ontoggle = () => d.open ? terbuka.add(baris) : terbuka.delete(baris);
      return d;
    });
    const tambah = buat('button', { type: 'button', onclick: () => { const baru = atur.satu ? kosongKolom(atur.satu[1]) : Object.fromEntries(atur.butir.map(([k, , t]) => [k, kosongKolom(t)])); ambil(jalur).push(baru); if (!atur.satu) terbuka.add(baru); tandai(); gambar(); } }, atur.tambah); tambah.dataset.tambah = jalur;
    const cepat = (CEPAT[jalur] || []).filter(([id]) => !ambil(jalur).some(x => (jalur === 'menu' ? x.kelompok : jalur === 'caraPakai' ? x.q : x).id === id));
    const tombol = cepat.map(([id, en]) => buat('button', { type: 'button', className: 'cepat', onclick: () => {
      const baru = jalur === 'menu' ? { kelompok: siap(id, en), isi: [] } : jalur === 'caraPakai' ? { q: siap(id, en), a: d2(), foto: '' } : siap(id, en); ambil(jalur).push(baru); if (typeof baru.id !== 'string') terbuka.add(baru); tandai(); gambar();
    } }, jalur === 'menu' ? `Tambah daftar ${id.toLowerCase()}` : `+ ${id}`));
    kotak.replaceChildren(...(atur.keterangan ? [buat('small', {}, atur.keterangan)] : []), ...isi,
      ...(tombol.length ? [jalur === 'menu' ? '' : buat('small', {}, 'Pilihan cepat. Tekan hanya yang berlaku di penginapan ini.'), buat('div', { className: 'aksi' }, ...tombol)] : []),
      buat('div', { className: 'aksi' }, tambah));
    queueMicrotask(rapikan);
  }; gambar(); return kotak;
}

/* Alamat: #slug, #slug/isi/bagian, #slug/lihat, #slug/tayang. Tombol kembali HP mengikuti alamat ini. */
const rute = () => { const [s = '', tab = 'isi', bagian = ''] = location.hash.slice(1).split('/'); return { s, tab: tab === 'lihat' || tab === 'tayang' ? tab : 'isi', bagian }; };
function terapkan() {
  const r = rute(), bagian = r.tab === 'isi' && BAGIAN.some(b => b.id === r.bagian) ? r.bagian : '';
  tawarkanBatal(); document.body.dataset.tab = r.tab; if (bagian) document.body.dataset.bagian = bagian; else delete document.body.dataset.bagian;
  for (const e of document.querySelectorAll('details.bagian')) e.open = e.id === `b-${bagian}`;
  for (const e of document.querySelectorAll('#tab button')) e.dataset.ke === r.tab ? e.setAttribute('aria-current', 'page') : e.removeAttribute('aria-current');
  $('#tab').hidden = !!bagian; $('#lanjut').hidden = !bagian; $('#simpan').hidden = r.tab !== 'isi'; $('#kembali').textContent = bagian ? 'Kembali' : 'Daftar';
  scrollTo(0, 0);
}
const pindah = h => { history.pushState({ dalam: true }, '', h); terapkan(); };
/* Keluar dari satu bagian memakai riwayat yang sudah ada, supaya tidak menumpuk. */
const keBagianDaftar = () => { if (history.state?.dalam) return history.back(); history.replaceState(null, '', `#${slug}`); terapkan(); };
addEventListener('popstate', () => {
  const { s } = rute();
  if (s && s === slug) return terapkan();
  if (slug && sibuk) { history.pushState(null, '', `#${slug}`); terapkan(); return tahan(); }
  if (slug && berubah && !confirm('Ada isian yang belum disimpan. Tinggalkan?')) { history.pushState(null, '', `#${slug}`); return terapkan(); }
  if (s) buka(s).catch(tampilDaftar); else tampilDaftar();
});

async function tampilDaftar(kabar) {
  let semua;
  try { semua = await panggil('/api/penginapan'); } catch (e) {
    /* Server tidak terjangkau: penginapan yang sedang dibuka tetap di layar. */
    if (slug) { if (rute().s !== slug) history.pushState(null, '', `#${slug}`); terapkan(); return status(e.message); }
    return $('#isi').replaceChildren(buat('p', { role: 'alert' }, e.message), buat('button', { type: 'button', onclick: () => tampilDaftar(kabar) }, 'Coba lagi'));
  }
  slug = ''; isian = null; berubah = false; garisJudul(''); if (location.hash) history.pushState(null, '', location.pathname); $('#bar').hidden = true; delete document.body.dataset.tab; delete document.body.dataset.bagian; $('#judul').textContent = 'Panduan Tamu';
  const nama = buat('input', { id: 'baru', maxLength: 80 }), pesan = buat('p', { id: 'pesan-daftar', role: 'alert' });
  const form = buat('form', { onsubmit: async e => { e.preventDefault(); try { await buka((await kirim('/api/penginapan', 'POST', { nama: nama.value })).slug); pindah(`#${slug}/isi/dasar`); } catch (x) { pesan.textContent = x.message; } } },
    buat('label', {}, 'Nama penginapan baru', nama), buat('div', { className: 'aksi' }, buat('button', { id: 'tambah', className: 'utama' }, 'Tambah penginapan')), pesan);
  $('#isi').replaceChildren(typeof kabar === 'string' ? buat('p', { role: 'status' }, kabar) : '', buat('h2', {}, semua.length ? 'Pilih penginapan' : 'Belum ada penginapan. Tambahkan yang pertama.'), buat('ul', { id: 'daftar' }, ...semua.map(x => buat('li', {}, kartuPenginapan(x)))), form, semua.length ? kotakCadangan() : '');
}

const KEADAAN = { online: 'Online', jeda: 'Dijeda', mati: 'Dimatikan', rusak: 'Data rusak' };
/* Server tidak bisa mengecilkan foto, jadi HP yang pertama melihatnya membuatkan versi kecil, sekali saja. */
function kecilkan(img, di, nama) {
  if (img.naturalWidth <= 640) return;
  const c = buat('canvas', { width: 640, height: Math.round(img.naturalHeight * 640 / img.naturalWidth) });
  c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
  c.toBlob(b => b && fetch(`/api/${di}/kecil/${nama}`, { method: 'POST', headers: { 'content-type': 'image/jpeg' }, body: b }).catch(() => { }), 'image/jpeg', .72);
}
function kartuPenginapan(x) {
  const foto = x.sampul?.split('/').pop(), gambar = x.sampul ? buat('img', { src: `/foto/${x.slug}/${foto}?kecil`, alt: '', loading: 'lazy', onload: () => kecilkan(gambar, x.slug, foto) }) : buat('span', { className: 'tanpa-foto' });
  if (x.warna) gambar.style.background = x.warna;
  return buat('button', { type: 'button', onclick: () => buka(x.slug).catch(e => { status(''); $('#pesan-daftar').textContent = e.message; }) }, gambar,
    buat('span', { className: 'nama' }, x.nama), buat('span', { className: `keadaan ${x.keadaan}` }, KEADAAN[x.keadaan] || `${x.terisi} dari ${x.total} terisi`));
}

const kotakCadangan = () => buat('section', { id: 'cadangan-kotak' }, buat('h2', {}, 'Cadangan'), buat('p', {}, 'Satu berkas ZIP berisi semua isian dan foto. Di dalamnya ada kata sandi WiFi dan nomor telepon, jadi simpan di tempat pribadi.'),
  buat('a', { id: 'cadangan', className: 'tombol', href: '/cadangan.zip', download: '' }, 'Unduh cadangan'));

async function buka(s) {
  const data = await panggil(`/api/${s}`); slug = s; isian = data; berubah = false; if (rute().s !== s) history.pushState(null, '', `#${s}`); $('#judul').textContent = isian.nama; $('#bar').hidden = false; status('');
  garisJudul(isian.warna); tampilForm();
}
function tampilForm() {
  const bagian = BAGIAN.map(b => {
    const d = buat('details', { className: 'bagian', id: `b-${b.id}` }, buat('summary', {}, b.judul, buat('small', {})), ...b.isi.map(([k, l, t, h]) => kolom(k, l, t, h)));
    d.dataset.tab = 'isi';
    if (d.querySelector('.en') || b.isi.some(([, , t]) => t?.tambah && JSON.stringify(t).includes('dwi'))) d.firstChild.after(buat('button', { type: 'button', className: 'tombol-en', onclick: () => { document.body.classList.toggle('inggris'); tulisEn(); } }, ''));
    d.firstChild.after(buat('button', { type: 'button', className: 'semua-benar', hidden: true, onclick: () => {
      const tanda = [...d.querySelectorAll('[data-contoh]:not([hidden])')].map(e => e.dataset.contoh), asal = tanda.map(j => ambil(j).contoh);
      for (const j of tanda) delete ambil(j).contoh; tandai(); rapikan();
      tawarkanBatal(`${tanda.length} contoh disetujui.`, () => tanda.forEach((j, i) => { ambil(j).contoh = asal[i]; }));
    } }));
    const daftarnya = b.isi.find(([, , t]) => t?.tambah); if (daftarnya) d.dataset.daftar = daftarnya[0];
    d.firstChild.onclick = e => { e.preventDefault(); if (!document.body.dataset.bagian) pindah(`#${slug}/isi/${b.id}`); };
    return d;
  });
  const milik = (tab, e) => { e.dataset.tab = tab; return e; };
  $('#isi').replaceChildren(milik('isi', kotakMaju()), milik('isi', kotakBantuan()), ...bagian, milik('lihat', kotakLihat()),
    milik('tayang', buat('section', { id: 'online', 'aria-live': 'polite' })), milik('tayang', buat('section', { id: 'kartu' })), milik('tayang', buat('section', { id: 'pesan-ulasan' })), milik('tayang', kotakHapus()));
  isiKartu(); isiPesan();
  tulisEn(); terapkan(); rapikan(); muatOnline();
}

const tulisEn = () => { for (const t of document.querySelectorAll('.tombol-en')) t.textContent = `${document.body.classList.contains('inggris') ? 'Sembunyikan' : 'Tampilkan'} versi Inggris`; };

const kotakLihat = () => buat('section', { id: 'lihat-kotak' }, buat('h2', {}, 'Lihat contoh'), buat('p', {}, 'Isian disimpan dulu, lalu dibuatkan contoh persis seperti yang akan dilihat tamu. Contoh tidak bisa dibuka tamu.'),
  buat('button', { type: 'button', id: 'lihat', className: 'utama', onclick: kerja(lihat) }, 'Buat contoh'), buat('div', { id: 'hasil-lihat', className: 'aksi' }));

const kotakBantuan = () => buat('section', { id: 'bantuan' }, buat('h2', {}, 'Bingung mau tulis apa?'),
  buat('p', {}, 'Yang sudah diisi tidak diubah.'),
  buat('button', { type: 'button', id: 'bantu', onclick: bantuIsi }, 'Bantu isi dengan contoh'), buat('p', { id: 'sisa', role: 'status' }),
  buat('details', { id: 'belum', hidden: true }, buat('summary', {}, 'Lihat mana saja'), buat('ul', { id: 'daftar-contoh' })));
function bantuIsi() {
  const n = isiContoh(isian); if (!n) return status('Tidak ada yang kosong. Tidak ada yang ditambahkan.');
  tandai(); tampilForm(); status(`${n} contoh ditambahkan. Periksa, lalu tekan Simpan.`);
}

/* Kotak Online: apa yang sedang dilihat tamu, dan tiga tombolnya. */
let online = null;
async function muatOnline() {
  const di = slug, kotak = $('#online'); if (!kotak) return;
  if (!kotak.childElementCount) kotak.replaceChildren(buat('h2', {}, 'Online'), buat('p', {}, 'Memeriksa…'));
  /* Server tidak terjangkau: tampilkan yang terakhir diketahui, jangan bilang "belum online". */
  let r; try { r = await panggil(`/api/${di}/online`); } catch (e) { r = { status: online?.slug === di ? online.status : null, galat: e.message, takTahu: true }; }
  if (slug !== di || !kotak.isConnected) return; online = { ...r, slug: di }; const s = r.status;
  const tombol = (id, teks, klik, kelas = '') => buat('button', { type: 'button', id, className: kelas, onclick: klik }, teks);
  kotak.replaceChildren(buat('h2', {}, 'Online'),
    buat('p', {}, r.takTahu ? 'Status belum diketahui. Muat ulang halaman sebentar lagi.' : !s ? 'Belum online. Tamu belum bisa membuka panduan ini.' : s.aktif && s.jeda ? 'Dijeda. Tamu yang scan QR melihat pemberitahuan. Tekan Online-kan untuk menayangkan lagi.' : s.aktif ? `Sudah online sejak ${new Date(s.waktu).toLocaleString('id-ID', { dateStyle: 'medium', timeStyle: 'short' })}.` : 'Dimatikan. Tamu tidak bisa membuka panduan ini.'),
    s ? buat('p', {}, buat('a', { href: s.alamat, target: '_blank', rel: 'noopener' }, s.alamat)) : '',
    s?.aktif && !s.jeda && r.berubah ? buat('p', {}, buat('strong', {}, 'Ada perubahan yang belum online.')) : '',
    r.galat ? buat('p', { role: 'alert' }, r.galat) : '',
    buat('div', { className: 'aksi' }, tombol('terbit', 'Online-kan', terbit, 'utama'),
      s?.bisaKembali && !s.jeda ? tombol('balik', 'Kembalikan versi sebelumnya', () => aksiOnline('kembali', 'Tamu akan melihat versi sebelumnya. Isian di layar ini tidak berubah. Lanjutkan?', 'Versi sebelumnya sudah tayang.')) : '',
      s?.aktif && !s.jeda ? tombol('jeda', 'Jeda', () => aksiOnline('jeda', 'Tamu yang scan QR akan melihat tulisan bahwa panduan sedang tidak tersedia. Kartu kamar bisa dipakai lagi setelah Anda menekan Online-kan. Jeda sekarang?', 'Panduan dijeda.')) : '',
      s?.aktif ? tombol('mati', 'Matikan', () => aksiOnline('matikan', 'Tamu tidak bisa membuka panduan sampai Anda menekan Online-kan lagi. Matikan?', 'Panduan dimatikan.')) : ''));
}
const kunci = ya => { for (const e of document.querySelectorAll('#online button, #simpan, #lanjut, #lihat, #kembali, #tab button')) e.disabled = ya; };
const kerjaOnline = kerja(async (jalur, isi, pesanSedang, pesanJadi, catatan = []) => {
  kunci(true); status(pesanSedang);
  try {
    const r = await kirim(jalur, 'POST', isi);
    status(r.berhasil ? pesanJadi : 'Belum berhasil. Lihat daftar di atas.'); kotakPesan(r.berhasil ? 'Masih perlu dilihat' : 'Belum bisa online', [...catatan, ...r.pesan]);
  } catch (e) { status(e.message); } finally { await muatOnline(); kunci(false); }
});
const ingatContoh = () => { const n = hitungContoh(isian); return n ? `Masih ada ${n} contoh yang belum diperiksa. Tamu akan membacanya apa adanya. Daftarnya ada di tab Isi, tekan "Lihat mana saja".` : ''; };
async function terbit() {
  kotakPesan('', []); kunci(true); const tersimpan = await simpan(); if (tersimpan) await muatOnline(); kunci(false); if (!tersimpan) return;
  const alamat = online?.alamatBaru; if (!alamat) return status(online?.galat || 'Belum bisa memeriksa alamat. Coba lagi.');
  const tanya = online.status?.alamat === alamat ? `Perbarui panduan di ${alamat}?` : `Alamat ini akan dicetak di kartu kamar dan tidak bisa diganti:\n${alamat}\n\nOnline-kan sekarang?`;
  const catatan = [tersimpan.peringatan, ingatContoh()].filter(Boolean);
  if (!confirm([...catatan, tanya].join('\n\n'))) return;
  await kerjaOnline(`/api/${slug}/online`, { setuju: alamat }, 'Mengunggah. Tunggu, jangan tutup halaman…', 'Sudah online.', catatan);
}
async function aksiOnline(aksi, tanya, jadi) { if (confirm(tanya)) { kotakPesan('', []); isiKartu(); await kerjaOnline(`/api/${slug}/online/${aksi}`, {}, 'Sedang diproses…', jadi); } }

/* Kartu kamar: hanya bila panduan sedang online, supaya QR yang dicetak pasti bisa dibuka. */
function isiKartu(...isi) {
  $('#kartu').replaceChildren(buat('h2', {}, 'Kartu kamar'), buat('p', {}, linkUlasan(isian.ulasanGoogle) ? 'Lembar A4 berisi 4 kartu, dengan QR Panduan Tamu, WiFi, dan ulasan Google.' : 'Lembar A4 berisi 4 kartu, dengan QR Panduan Tamu dan WiFi. Isi Link ulasan Google di Data dasar kalau ingin ada QR ulasan.'),
    buat('button', { type: 'button', id: 'cetak', onclick: cetakKartu }, 'Cetak kartu kamar'), ...isi);
}
const catatKartu = t => isiKartu(buat('p', { role: 'alert' }, t));
async function cetakKartu() {
  const di = slug; $('#cetak').disabled = true; status('Menyiapkan kartu…');
  try {
    if (!await simpan()) return; await muatOnline(); if (slug !== di) return;
    const s = online?.status; status('');
    if (!s?.aktif || s.jeda || online.takTahu) return catatKartu('Online-kan dulu. QR di kartu harus menuju panduan yang sudah bisa dibuka.');
    const ulasan = linkUlasan(isian.ulasanGoogle);
    if (ulasan && online.berubah) return catatKartu('Ada perubahan yang belum online. Tekan Online-kan dulu, supaya QR ulasan di kartu langsung bisa dipakai.');
    const { pakai, lewat } = daftarKamar(isian.kamar);
    if (!pakai.length) return catatKartu('Isi dulu nomor kamar di bagian "Kamar dan WiFi".');
    const lembar = lembarKartu({ nama: isian.nama, warna: isian.warna, wifi: isian.wifi, alamat: s.alamat, ulasan }, pakai);
    isiKartu(buat('p', {}, `${pakai.length} kartu, ${lembar.length} lembar A4. Cetak satu dulu, lalu coba scan dengan HP.`),
      lewat.length ? buat('p', { role: 'alert' }, `Tidak dibuatkan kartu karena kembar atau tidak terbaca: ${lewat.join(', ')}`) : '',
      buat('button', { type: 'button', className: 'utama', onclick: () => window.print() }, 'Cetak sekarang'),
      ...lembar.flatMap((src, i) => [buat('img', { src, alt: `Lembar kartu ${i + 1}` }), buat('a', { href: src, download: `kartu-${di}-${i + 1}.png` }, `Unduh lembar ${i + 1}`)]));
  } catch { status(''); catatKartu('Kartu gagal dibuat. Muat ulang halaman, lalu coba lagi.'); }
  finally { const t = $('#cetak'); if (t) t.disabled = false; }
}

/* Pesan check-out: memakai link Google langsung, dan tidak pernah dikirim sendiri. */
const PESAN = {
  id: (n, l) => `Halo, terima kasih sudah menginap di ${n}.\n\nKalau ada waktu sebentar, mohon ceritakan pengalaman menginapnya di Google, apa adanya. Ulasan Anda membantu tamu berikutnya dan membantu kami jadi lebih baik:\n${l}\n\nKalau ada barang yang tertinggal, balas saja pesan ini.`,
  en: (n, l) => `Hello, thank you for staying at ${n}.\n\nIf you have a moment, please share your honest experience on Google. Your review helps future guests and helps us improve:\n${l}\n\nIf you left anything behind, just reply to this message.`,
};
let bahasaPesan = 'id';
function isiPesan() {
  const kotak = $('#pesan-ulasan'); if (!kotak) return; const link = linkUlasan(isian.ulasanGoogle), judul = [buat('h2', {}, 'Pesan WA check-out')];
  if (!link) return kotak.replaceChildren(...judul, buat('p', {}, isian.ulasanGoogle?.trim() ? 'Link ulasan di Data dasar bukan link Google. Salin ulang dari profil Google Maps.' : 'Isi Link ulasan Google di Data dasar dulu. Setelah itu pesannya siap disalin.'));
  const teks = buat('textarea', { id: 'teks-pesan', rows: 14, value: PESAN[bahasaPesan](isian.nama.trim(), link) }), kabar = buat('p', { role: 'status' });
  teks.setAttribute('aria-label', 'Isi pesan');
  const pilih = (k, n) => { const e = buat('button', { type: 'button', onclick: () => { bahasaPesan = k; isiPesan(); } }, n); e.setAttribute('aria-pressed', k === bahasaPesan); return e; };
  kotak.replaceChildren(...judul, buat('p', {}, 'Kirim ke semua tamu di hari check-out, bukan hanya yang puas. Jangan menawarkan hadiah atau diskon.'),
    buat('div', { className: 'aksi' }, pilih('id', 'Indonesia'), pilih('en', 'Inggris')), teks,
    buat('div', { className: 'aksi' }, buat('button', { type: 'button', id: 'salin-pesan', className: 'utama', onclick: async () => {
      let ok = false; try { await navigator.clipboard.writeText(teks.value); ok = true; } catch { teks.select(); ok = document.execCommand('copy'); }
      kabar.textContent = ok ? 'Pesan disalin.' : 'Belum tersalin. Tekan lama tulisannya, lalu pilih Salin.';
    } }, 'Salin pesan'), buat('button', { type: 'button', id: 'buka-wa', onclick: () => window.open(`https://wa.me/?text=${encodeURIComponent(teks.value)}`, '_blank', 'noopener') }, 'Buka WhatsApp')), kabar);
}

/* Hapus penginapan: nama harus diketik ulang. Halaman di Cloudflare ikut dihapus. */
function kotakHapus() {
  const pesan = buat('p', { role: 'alert' });
  const hapus = kerja(async () => {
    const di = slug; pesan.textContent = '';
    try {
      const { nama } = await panggil(`/api/${di}`);
      const ketik = prompt(`Hapus ${nama}?\nHalaman tamu di internet ikut dihapus, dan QR di kartu kamar yang sudah dicetak tidak bisa dibuka lagi.\n\nKetik nama penginapan untuk melanjutkan:`);
      if (ketik === null || slug !== di) return;
      kunci(true); status('Menghapus…');
      const r = await kirim(`/api/${di}/hapus`, 'POST', { setuju: ketik });
      status('');
      if (!r.berhasil) { pesan.textContent = r.pesan.join(' '); return; }
      /* Sudah terhapus: tidak ada lagi isian yang bisa dipertahankan. */
      slug = ''; berubah = false; await tampilDaftar(`${nama} sudah dihapus.`); scrollTo(0, 0);
    } catch (e) { status(''); pesan.textContent = e.message; } finally { kunci(false); }
  });
  return buat('section', { id: 'hapus-kotak' }, buat('h2', {}, 'Hapus penginapan'), buat('p', {}, 'Menghapus penginapan ini beserta halaman tamunya di internet.'), buat('button', { type: 'button', id: 'hapus', onclick: hapus }, 'Hapus penginapan'), pesan);
}

const simpan = kerja(async () => {
  const di = slug; $('#isi').inert = true;
  try {
    if (unggahan.size) { status('Menunggu foto selesai diunggah…'); await Promise.allSettled(unggahan); }
    status('Menyimpan dan menerjemahkan…');
    const r = await kirim(`/api/${di}`, 'PUT', isian); if (slug !== di) return null; isian = r.isian; berubah = false; $('#judul').textContent = isian.nama;
    for (const e of document.querySelectorAll('[data-k$=".en"]')) e.value = ambil(e.dataset.k) ?? '';
    status(r.peringatan ? `Tersimpan. ${r.peringatan}` : 'Tersimpan'); muatOnline(); return { peringatan: r.peringatan };
  } catch (e) { status(e.message); return null; } finally { $('#isi').inert = false; }
});
function kotakPesan(judul, pesan) {
  $('#galat')?.remove(); if (!pesan.length) return;
  const k = buat('div', { id: 'galat', role: 'alert' }, buat('h2', {}, judul), buat('ul', {}, ...pesan.map(p => buat('li', {}, p))));
  $('#isi').prepend(k); k.scrollIntoView({ block: 'start' });
}
$('#simpan').onclick = simpan;
async function lihat() {
  kotakPesan('', []); const tersimpan = await simpan(); if (!tersimpan) return;
  const catatan = [tersimpan.peringatan, ingatContoh()].filter(Boolean);
  $('#lihat').disabled = true; status('Menyiapkan contoh…');
  try {
    const r = await kirim(`/api/${slug}/contoh`, 'POST', {});
    if (!r.berhasil) { status('Contoh belum bisa dibuat. Lihat daftar di atas.'); return kotakPesan('Lengkapi dulu', [...r.pesan, ...catatan]); }
    status('Contoh sudah siap.'); $('#hasil-lihat').replaceChildren(buat('a', { href: `/contoh/${slug}/`, target: '_blank', id: 'buka', className: 'tombol' }, 'Buka contoh')); kotakPesan('Masih perlu dilihat', [...catatan, ...r.pesan]);
  } catch (e) { status(e.message); } finally { $('#lihat').disabled = false; }
}
$('#lanjut').onclick = async () => {
  const di = document.body.dataset.bagian; $('#lanjut').disabled = true; const tersimpan = await simpan(); $('#lanjut').disabled = false;
  if (!tersimpan || document.body.dataset.bagian !== di) return;
  const berikut = BAGIAN[BAGIAN.findIndex(b => b.id === di) + 1];
  if (!berikut) return keBagianDaftar();
  history.replaceState(history.state, '', `#${slug}/isi/${berikut.id}`); terapkan();
};
for (const b of document.querySelectorAll('#tab button')) b.onclick = () => { history.replaceState(history.state, '', b.dataset.ke === 'isi' ? `#${slug}` : `#${slug}/${b.dataset.ke}`); terapkan(); };
$('#kembali').onclick = () => { if (document.body.dataset.bagian) return keBagianDaftar(); if (sibuk) return tahan(); if (!berubah || confirm('Ada isian yang belum disimpan. Tinggalkan?')) tampilDaftar(); };
navigator.serviceWorker?.register('/sw.js');
(rute().s ? buka(rute().s).catch(tampilDaftar) : tampilDaftar());
