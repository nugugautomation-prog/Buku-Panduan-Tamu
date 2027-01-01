/* Data tiap penginapan: DATA/<slug>/isian.json dan DATA/<slug>/assets/foto/ */
import fs from 'node:fs'; import path from 'node:path';
const SLUG = /^[a-z0-9][a-z0-9-]{0,45}$/;
const slugDari = s => String(s).normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40).replace(/-+$/, '') || 'penginapan';
/* otomatis: true = boleh diterjemahkan ulang bila teks Indonesianya (sumber) berubah */
const d = (id, en) => ({ id, en, otomatis: true, sumber: id });
const kosong = () => d('', '');
/* Hal yang hampir selalu sama sudah diisi dua bahasa. Semuanya boleh diubah atau dihapus. */
const awal = nama => ({
  nama, waResepsionis: '', telResepsionis: '', ulasanGoogle: '', bahasaUtama: 'en', warna: '', warnaManual: false, fotoAsli: false, sampul: '',
  kamar: [], wifi: { nama: '', sandi: '' },
  penting: [{ j: d('Check-out', 'Check-out'), i: kosong() }, { j: d('Sarapan', 'Breakfast'), i: kosong() }, { j: d('Jam tenang', 'Quiet hours'), i: kosong() }, { j: d('WiFi', 'WiFi'), i: d('Lihat kartu di kamar Anda', 'See the card in your room') }],
  caraPakai: [], aturan: [],
  minta: [d('Handuk bersih', 'Clean towels'), d('Bersihkan kamar', 'Room cleaning'), d('Air minum', 'Drinking water'), d('Ada yang rusak', 'Something is broken')],
  menuInfo: kosong(), menu: [], wisata: [], transportasi: [],
  darurat: [{ j: d('Ambulans', 'Ambulance'), n: '119' }, { j: d('Polisi', 'Police'), n: '110' }, { j: d('Pemadam kebakaran', 'Fire brigade'), n: '113' }, { j: d('Klinik terdekat', 'Nearest clinic'), n: '' }],
});
/* Berapa bagian di halaman isian yang sudah ada isinya, untuk kartu di daftar. */
const BAGIAN = [v => v.waResepsionis, v => v.penting.some(x => x.i?.id), v => v.caraPakai.length, v => v.aturan.length, v => v.minta.length, v => v.menu.length, v => v.wisata.length, v => v.transportasi.length, v => v.darurat.some(x => x.n), v => v.kamar.length || v.wifi?.nama];
export function bukaData(akar) {
  fs.mkdirSync(akar, { recursive: true });
  const folder = slug => { if (!SLUG.test(slug)) return null; const f = path.join(akar, slug); return fs.existsSync(path.join(f, 'isian.json')) ? f : null; };
  /* Ditulis ke berkas sementara lalu diganti nama, supaya data lama utuh bila server mati di tengah jalan. */
  const tulis = (f, isian) => { const t = path.join(f, 'isian.json.tmp'); fs.writeFileSync(t, JSON.stringify(isian, null, 2) + '\n'); fs.renameSync(t, path.join(f, 'isian.json')); };
  const baca = slug => { const f = folder(slug); return f && JSON.parse(fs.readFileSync(path.join(f, 'isian.json'), 'utf8')); };
  return {
    folder, baca,
    /* Satu isian rusak tidak boleh menjatuhkan daftar dan cadangan penginapan lain. */
    daftar: () => fs.readdirSync(akar).filter(folder).sort().map(slug => {
      try { const v = baca(slug); return { slug, nama: v.nama, sampul: v.sampul || '', warna: v.warna || '', terisi: BAGIAN.filter(f => f(v)).length, total: BAGIAN.length }; }
      catch { return { slug, nama: slug, sampul: '', warna: '', terisi: 0, total: BAGIAN.length, rusak: true }; }
    }),
    buat(nama) {
      const dasar = slugDari(nama); let slug = dasar;
      for (let i = 2; ; i++) try { fs.mkdirSync(path.join(akar, slug)); break; } catch (e) { if (e.code !== 'EEXIST') throw e; slug = `${dasar}-${i}`; }
      tulis(path.join(akar, slug), awal(nama.trim())); return slug;
    },
    /* Tidak dibuang: dipindah ke _terhapus, supaya salah hapus masih bisa diambil. Nama berawalan _ tidak pernah masuk daftar. */
    singkirkan(slug) { const f = folder(slug); if (!f) return; const t = path.join(akar, '_terhapus'); fs.mkdirSync(t, { recursive: true }); fs.renameSync(f, path.join(t, `${slug}-${Date.now()}`)); },
    simpan(slug, isian) { const f = folder(slug); if (!f) return false; tulis(f, isian); return true; },
  };
}
