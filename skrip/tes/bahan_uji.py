"""Dua klien karangan untuk tes generator. Isinya berbeda total. BUKAN DATA PRODUKSI.
Nomornya sengaja berpola nol supaya jelas bukan nomor orang. Pemeriksa memberi WARNING "nomor contoh", dan itu benar.
Setiap tulisan memuat kata penanda, supaya kebocoran antar klien atau antar produk bisa dicari di isi berkas."""
import json, random
from PIL import Image, ImageDraw
def dwi(t): return {'en': f'{t} EN', 'id': f'{t} ID'}
def klien(k, paket='complete', **ubah):
    """k='A' atau 'B'. Kata 'Webk…' hanya milik web, 'Tamuk…' hanya milik Panduan Tamu, 'Umumk…' milik keduanya."""
    A = k == 'A'; W, T, U = f'Webk{k}', f'Tamuk{k}', f'Umumk{k}'; n = 'Vila Angsana Uji' if A else 'Losmen Beringin Uji'
    f = lambda x: {'foto': f'assets/foto/{k.lower()}-{x}.jpg', 'contoh': False, 'ket': dwi(f'{W} foto {x}')}
    d = {'paket': paket, 'contoh': False, 'nama': n, 'whatsapp': '0811 0000 0001' if A else '+62 857 0000 0003', 'telepon': '0370 000001' if A else '0376 000003', 'waResepsionis': '0811 0000 0002' if A else '6287800000004', 'telResepsionis': '0370 000002' if A else '0376 000004',
        'maps': f'https://maps.app.goo.gl/{W}', 'bahasaUtama': 'id' if A else 'en', 'fotoUtama': f('depan'),
        'tema': {'produk': 'Merek Sementara', 'namaPendek': f'{U} Pendek', 'logo': f'assets/icons/{k.lower()}-logo.svg', 'favicon': f'assets/icons/{k.lower()}-ikon.svg', 'warna': {'utama': '#2f4a2c' if A else '#5a2a4a'}, 'huruf': 'modern' if A else 'hangat', 'tombol': 'lembut', 'ilustrasi': 'polos'},
        'metadata': {'judul': dwi(f'{n} {U} "istimewa" & <tenang>'), 'deskripsi': dwi(f'{U} deskripsi, jalan ke pantai\'s'), 'ogJudul': '', 'ogDeskripsi': '', 'alamat': 'https://angsana-uji.example' if A else 'https://beringin-uji.example/', 'ogGambar': {'foto': f'assets/foto/{k.lower()}-bagikan.jpg', 'contoh': False}},
        'slogan': dwi(f'{W} slogan'), 'ringkas': dwi(f'{W} ringkas'), 'profil': dwi(f'{W} profil'), 'ota': [{'nama': f'{W} OTA', 'link': f'https://www.agoda.com/{W}'}],
        'kamar': [{'nama': dwi(f'{W} kamar {i}'), 'gambar': 'laut', 'foto': f'assets/foto/{k.lower()}-kamar{i}.jpg', 'contoh': False, 'orang': 2 + i, 'harga': 500000 + (111000 if A else 222000) * i, 'isi': dwi(f'{W} isi kamar {i}')} for i in (1, 2)],
        'fasilitas': [dwi(f'{U} fasilitas {i}') for i in (1, 2)], 'galeri': [{**f(x), 'jenis': 'area'} for x in ('taman', 'teras')], 'jarak': [{'ke': dwi(f'{W} jarak'), 'menit': 7, 'cara': dwi(f'{W} cara')}], 'tanya': [{'q': dwi(f'{W} tanya'), 'a': dwi(f'{W} jawab')}],
        'penting': [{'j': dwi(f'{T} penting'), 'i': dwi(f'{T} isi penting')}], 'caraPakai': [{'q': dwi(f'{T} alat'), 'a': dwi(f'{T} caranya')}], 'aturan': [dwi(f'{T} aturan')], 'menuInfo': dwi(f'{T} info menu'),
        'menu': [{'kelompok': dwi(f'{T} kelompok'), 'isi': [{'n': dwi(f'{T} hidangan'), 'i': dwi(f'{T} bahan'), 'harga': 37000 if A else 41000}]}], 'wisata': [{'n': f'{T} wisata', 'jenis': 'alam', 'menit': 25, 'cari': f'{T} cari', 'i': dwi(f'{T} ket wisata'), 'tip': dwi(f'{T} saran')}],
        'transportasi': [{'n': dwi(f'{T} angkutan'), 'i': dwi(f'{T} ket angkutan'), 'harga': 90000}], 'minta': [dwi(f'{T} minta {i}') for i in (1, 2)], 'darurat': [{'j': {'en': f'{T} clinic', 'id': f'{T} klinik'}, 'n': '0370 000005' if A else '0376 000006'}]}
    d.update(ubah); return d
def foto(f, warna, gps=True, **x):
    """JPG dengan pola acak, arah miring, titik GPS, dan nama kamera, seperti hasil HP."""
    im = Image.new('RGB', (240, 160), warna); g = ImageDraw.Draw(im); r = random.Random(str(f.name)); [g.ellipse([(a := r.randrange(200)), (b := r.randrange(130)), a + 40, b + 30], fill=tuple(r.randrange(256) for _ in 'rgb')) for _ in range(9)]
    if f.suffix == '.jpg' and gps:
        e = im.getexif(); e[0x0112] = 6; e[0x010f] = 'KameraRahasia'; q = e.get_ifd(0x8825); q[1], q[2], q[3], q[4] = 'S', (8.0, 21.0, 30.0), 'E', (116.0, 9.0, 1.0); x['exif'] = e
    im.save(f, **x)
def bahan(d, k, paket='complete', data=None, **ubah):
    """Membuat folder bahan lengkap, termasuk foto yang tidak dipakai."""
    data = data or klien(k, paket, **ubah); a = d / 'assets'; (a / 'foto').mkdir(parents=True); (a / 'icons').mkdir()
    for i, x in enumerate(('depan', 'kamar1', 'kamar2', 'taman', 'teras', 'bagikan', 'tidakdipakai')): foto(a / 'foto' / f'{k.lower()}-{x}.jpg', (40 + 20 * i, 90 if k == 'A' else 160, 120))
    for x in ('logo', 'ikon'): (a / 'icons' / f'{k.lower()}-{x}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 24"><title>Umumk{k}</title><rect width="80" height="24" fill="{"#2f4a2c" if k == "A" else "#5a2a4a"}"/></svg>')
    (d / 'villa.js').write_text(f'/* CatatanBahan{k} */\nconst VILLA = ' + json.dumps(data, ensure_ascii=False, indent=2) + ';\n', encoding='utf-8'); return d
