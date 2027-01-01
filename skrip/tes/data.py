"""Tes validasi data (Tahap 4): template dan pemeriksa cek-klien.mjs.
Jalankan dari folder proyek:  python skrip/tes/data.py
Perlu: Python, playwright, Google Chrome, dan Node.js. Semua nomor di sini karangan untuk tes."""
import base64, functools, re, shutil, subprocess, sys, tempfile, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parents[2]; C = R / 'dokumen/contoh-konfigurasi'; S = (C / 'villa-kelapa-miring.js').read_text(encoding='utf-8'); CEK = R / 'skrip/cek-data/cek-klien.mjs'
tmp = Path(tempfile.mkdtemp()); hasil = []; no = 0
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==')
def cek(nama, fn):
    try: ok, ket = bool(fn()), ''
    except Exception as e: ok, ket = False, f'{type(e).__name__} {str(e).splitlines()[0][:110] if str(e) else ""}'
    hasil.append(ok); print(f"{'LULUS' if ok else 'GAGAL':9}{nama} {ket}")
def ganti(s, *ab):
    for a, b in zip(ab[::2], ab[1::2]): assert a in s, a; s = s.replace(a, b, 1)
    return s
def tanpa(s, k): n = re.sub(rf'^  {k}: (?:\[.*?^  \]|\{{.*?\}}|".*?"),?.*?\n', '', s, count=1, flags=re.S | re.M); assert n != s, k; return n
K = ganti(S, 'contoh: true,', 'contoh: false,', '  whatsapp: ""', '  whatsapp: "0811-1111-1111"', 'waResepsionis: ""', 'waResepsionis: "+62 822 2222 2222"', 'telResepsionis: ""', 'telResepsionis: "0370 000000"')
def pasang(data, foto=True):
    global no; no += 1; d = tmp / str(no); shutil.copytree(R / 'template', d)
    if foto: [shutil.copy(x, d / ('assets/icons' if x.stem in ('contoh-ikon', 'contoh-logo') else 'assets/foto')) for x in (C / 'foto-contoh').iterdir()]
    (d / 'assets/foto/asli.png').write_bytes(PNG); (d / 'assets/foto/rusak.jpg').write_bytes(b'bukan foto')
    if data is None: (d / 'villa.js').unlink()
    else: (d / 'villa.js').write_text(data, encoding='utf-8')
    return d
# Data yang seharusnya lolos: semua foto asli, semua kontak terisi. Isinya tetap karangan.
def siap():
    s = K.replace('contoh: true', 'contoh: false'); s = ganti(s, 'fotoUtama: ""', 'fotoUtama: { foto: "assets/foto/asli.png", contoh: false, ket: { en: "Front", id: "Depan" } }')
    s = re.sub(r'foto: "", gambar: "\w+"', 'foto: "assets/foto/asli.png", contoh: false', s); return s
def jalan(data, *a):
    d = data if isinstance(data, Path) else pasang(data); o = subprocess.run(['node', str(CEK), str(d), *a], capture_output=True, text=True, encoding='utf-8'); return o.returncode, o.stdout
def ada(data, tingkat, *kata):
    k, o = jalan(data); m = re.search(rf'## {tingkat}:.*?(?=\n## |\Z)', o, re.S); return bool(m) and any(all(x in l for x in kata) for l in m[0].splitlines()) and k == (1 if '## ERROR' in o else 0)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def buka(data, h=''):
        x = b.new_context(viewport={'width': 390, 'height': 844}, locale='id-ID'); g = x.new_page(); g.set_default_timeout(4000); g.er = []; g.wa = []; g.on('pageerror', lambda e: g.er.append(str(e)))
        x.route('https://**', lambda r: r.abort()); x.on('request', lambda q: g.wa.append(q.url) if 'wa.me' in q.url else None); g.goto((pasang(data) / 'index.html').as_uri() + h); g.wait_for_timeout(200); return g
    gagal = lambda d, *kata: (lambda g: 'belum siap' in g.inner_text('h1') and all(k in g.inner_text('#salahpaket') for k in kata) and 'Kelapa Miring' not in g.inner_text('body') and g.locator('form, a').count() == 0)(buka(d))
    print('--- T01 berkas rusak')
    cek('Kurung hilang: pesan jelas', lambda: gagal(S.rstrip().removesuffix('};'), 'tidak bisa dibaca'))
    cek('Tanda kutip hilang: pesan jelas', lambda: gagal(ganti(S, 'nama: "Villa Kelapa Miring"', 'nama: "Villa Kelapa Miring'), 'tidak bisa dibaca'))
    class H(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(tmp))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    RUSAK = ganti(S, 'nama: "Villa Kelapa Miring",', 'nama: "Villa Kelapa Miring"'); BRS = S[:S.index('nama: "Villa Kelapa Miring"')].count('\n') + 2
    def baris(): d = pasang(RUSAK); g = b.new_page(); g.route('https://**', lambda r: r.abort()); g.goto(f'http://127.0.0.1:{srv.server_port}/{d.name}/index.html'); g.wait_for_timeout(200); return f'(baris {BRS})' in g.inner_text('#salahpaket')
    cek('Koma hilang, dibuka lewat server: nomor barisnya benar', baris)
    cek('Koma hilang: pemeriksa menyebut nomor baris yang benar', lambda: ada(RUSAK, 'ERROR', f'villa.js baris {BRS}', 'koma'))
    cek('Objek VILLA tidak ada', lambda: gagal('const LAIN = {};', 'VILLA'))
    cek('Berkas villa.js tidak ada', lambda: gagal(None, 'tidak ditemukan'))
    for x in ('null', '[]', '"teks"', '5'): cek(f'VILLA berisi {x}', lambda x=x: gagal(f'const VILLA = {x};', 'objek'))
    cek('Nama kosong: tidak ada nama karangan', lambda: gagal(ganti(S, 'nama: "Villa Kelapa Miring"', 'nama: ""'), 'nama'))
    print('--- T02 dan T03 nomor WhatsApp')
    def pesan(g): g.fill('#masuk', '2027-02-01'); g.fill('#keluar', '2027-02-03'); g.click('#f .b'); g.wait_for_timeout(250); return g.wa[0]
    for n, u in (('081111111111', '6281111111111'), ('6281111111111', '6281111111111'), ('+6281111111111', '6281111111111'), ('+62 811-1111-1111', '6281111111111'), ('(0811) 1111.1111', '6281111111111'), ('+61 400 000 000', '61400000000')):
        cek(f'Pemesanan dengan {n}', lambda n=n, u=u: (lambda w: w.startswith(f'https://wa.me/{u}?text=') and 'Villa%20Kelapa%20Miring' in w and '2%20malam' in w)(pesan(buka(ganti(K, '0811-1111-1111', n)))))
    mati = lambda g: g.is_disabled('#f .b') and g.is_visible('#nwa1') and g.locator('a[href*="wa.me"]').count() == 0 and not g.wa
    for n in ('', '   ', '0812', '628', '0000000000', '081111111111111111', '62', 'hubungi kami', '0811x1111111', '81111111111', '+0811111111'):
        cek(f'Nomor "{n}": tombol mati, ada penjelasan, tidak ada link WA', lambda n=n: mati(buka(ganti(K, '0811-1111-1111', n))))
    def minta(d): g = buka(d, '#kamar-3'); g.click('#hub a[href="#help"]'); g.click('#mnt button >> nth=0'); g.wait_for_timeout(250); return g.wa[0]
    cek('Pesan kamar menuju resepsionis, berisi nomor kamar', lambda: (lambda w: w.startswith('https://wa.me/6282222222222?') and 'Kamar%3A%203' in w)(minta(K)))
    cek('Resepsionis kosong: pesan kamar menuju nomor pemesanan', lambda: minta(ganti(K, '+62 822 2222 2222', '')).startswith('https://wa.me/6281111111111?'))
    cek('Resepsionis salah tulis: tombol mati, tidak diam-diam pindah nomor', lambda: (lambda g: g.is_disabled('#mnt button >> nth=0') and g.is_visible('#nwa2') and not g.wa)(buka(ganti(K, '+62 822 2222 2222', '0812'), '#help')))
    cek('Hanya resepsionis terisi: web mati, pesan kamar jalan', lambda: (lambda d: mati(buka(d)) and '6282222222222' in minta(d))(ganti(K, '0811-1111-1111', '')))
    A = (R / 'alat-internal/index.html').read_text(encoding='utf-8'); T = (R / 'template/index.html').read_text(encoding='utf-8'); M = CEK.read_text(encoding='utf-8'); at = lambda s, k: re.search(rf'const {k}=.*', s)[0].split('//')[0].strip()
    cek('Aturan nomor sama di template, alat internal, dan pemeriksa', lambda: at(T, 'nomorWa') == at(M, 'nomorWa') == at(A, 'nomorWa') and at(T, 'nomorTel') == at(M, 'nomorTel'))
    BL = lambda f: re.search(r'const linkUlasan=(.+)', (R / f).read_text(encoding='utf-8'))[1]
    cek('Aturan link ulasan sama di template, kartu, dan pemeriksa', lambda: BL('template/index.html') == BL('aplikasi/publik/kartu.js') == BL('skrip/cek-data/cek-klien.mjs'))
    print('--- T06 bagian yang tidak ada')
    for k in ('ota', 'fasilitas', 'jarak', 'tanya', 'galeri', 'profil', 'menuInfo', 'menu', 'wisata', 'penting', 'minta', 'caraPakai', 'darurat', 'aturan', 'transportasi', 'tema', 'metadata', 'fotoUtama', 'telResepsionis'):
        def satu(k=k):
            d = re.sub(r'^  tema: \{.*?^  \},\n', '', K, count=1, flags=re.S | re.M) if k == 'tema' else re.sub(r'^  metadata: \{.*?^  \},\n', '', K, count=1, flags=re.S | re.M) if k == 'metadata' else tanpa(K, k); assert d != K
            return all((lambda g: not g.er and g.locator('#gagal').count() == 0 and not re.search(r'undefined|NaN|\[object', g.inner_text('body')))(buka(d, h)) for h in ('', '#info', '#menu', '#emergency'))
        cek(f'Tanpa {k}: halaman tetap jalan', satu)
    cek('Hanya nama dan paket: tetap jalan, tanpa isi karangan', lambda: (lambda g: not g.er and g.locator('#kmr article').count() == 0 and 'Vila Uji' in g.inner_text('body') and not re.search(r'Rp\d|undefined|NaN', g.inner_text('body')))(buka('const VILLA = { nama: "Vila Uji", paket: "complete", contoh: false };')))
    cek('Harga dan jumlah tamu kosong tidak menjadi angka karangan', lambda: (lambda t: 'Tanya harga' in t and 'undefined' not in t and 'NaN' not in t)(buka(re.sub(r'orang: \d+, harga: \d+,\s*', '', K, count=1)).inner_text('#kmr')))
    print('--- T07 dan T26 foto')
    F = lambda x: ganti(K, 'fotoUtama: ""', 'fotoUtama: ' + x)
    cek('Foto utama asli: tampil, tanpa tanda', lambda: (lambda g: g.eval_on_selector('.hero.foto img.pic', 'e=>e.naturalWidth') > 0 and not g.is_visible('#hcap'))(buka(F('{ foto: "assets/foto/asli.png", contoh: false }'))))
    cek('Foto utama contoh: ada tanda', lambda: buka(F('{ foto: "assets/foto/contoh-pantai.svg", contoh: true }')).inner_text('#hcap') == 'Gambar contoh')
    for x in ('"assets/foto/asli.png"', '{ foto: "assets/foto/asli.png" }'): cek(f'Foto utama tanpa status ({x[:7]}): diberi tanda', lambda x=x: 'Belum dipastikan' in buka(F(x)).inner_text('#hcap'))
    for x in ('{ foto: "assets/foto/hilang.jpg", contoh: false }', '{ foto: "assets/foto/rusak.jpg", contoh: false }', '{ foto: "", contoh: true }', '{}', '""'): cek(f'Foto utama {x}: latar polos, tanpa gambar rusak', lambda x=x: (lambda g: g.locator('.hero.foto').count() == 0 and not g.is_visible('#hcap') and g.locator('.hero svg').count() == 0 and not g.er)(buka(F(x))))
    cek('Galeri: tanda sesuai status', lambda: (lambda g: g.locator('#gal .cap').all_inner_texts() == ['Belum dipastikan foto asli'] + ['Gambar contoh'] * 2)(buka(K.replace('jenis: "kamar", contoh: true', 'jenis: "kamar"', 1).replace('jenis: "fasilitas", contoh: true', 'jenis: "fasilitas", contoh: false', 1))))
    print('--- T11 darurat')
    D = lambda n: buka(ganti(K, '0370 000000', n), '#emergency')
    cek('Telepon resepsionis terisi: tombolnya bisa ditekan', lambda: D('0370 000000').get_attribute('#tr', 'href') == 'tel:+62370000000')
    for n in ('', 'tanya resepsionis', '12'): cek(f'Telepon resepsionis "{n}": tidak ada tombol mati', lambda n=n: not D(n).is_visible('#tr'))
    cek('Semua link telepon berisi angka', lambda: all(re.fullmatch(r'tel:\+?\d{3,15}', x) for x in D('').eval_on_selector_all('a[href^="tel:"]', 'a=>a.map(x=>x.getAttribute("href"))')))
    b.close()
print('--- Pemeriksa cek-klien.mjs')
Y = siap()
def bersih(): k, o = jalan(Y); return k == 0 and '## ERROR' not in o
cek('Data lengkap tidak menghasilkan ERROR', bersih)
cek('Placeholder template ditolak', lambda: ada(R / 'template', 'ERROR', 'nama', 'bawaan'))
for f in sorted(C.glob('*.js')): cek(f'Data contoh {f.stem} ditolak untuk produksi', lambda f=f: ada(f.read_text(encoding='utf-8'), 'ERROR', 'contoh', 'mode contoh'))
for n, d, t, k in [
    ('salah tulis kode', ganti(Y, 'nama: "Villa Kelapa Miring",', 'nama: "Villa Kelapa Miring"'), 'ERROR', ['villa.js baris', 'koma']),
    ('VILLA tidak ada', 'const X = 1;', 'ERROR', ['VILLA tidak ada']), ('berkas tidak ada', None, 'ERROR', ['villa.js', 'tidak ada']),
    ('paket salah', ganti(Y, 'paket: "complete"', 'paket: "premium"'), 'ERROR', ['paket', 'premium']),
    ('nomor WA kosong', ganti(Y, '0811-1111-1111', ''), 'ERROR', ['**whatsapp**', 'kosong']), ('nomor WA salah', ganti(Y, '0811-1111-1111', '0812'), 'ERROR', ['**whatsapp**', '0812']),
    ('nomor resepsionis salah', ganti(Y, '+62 822 2222 2222', '123'), 'ERROR', ['waResepsionis']), ('telepon resepsionis kosong', ganti(Y, '0370 000000', ''), 'ERROR', ['telResepsionis']),
    ('nomor contoh', Y, 'WARNING', ['**whatsapp**', 'nomor contoh']), ('darurat dihapus', tanpa(Y, 'darurat'), 'ERROR', ['darurat', 'Tidak ada satu pun']), ('klinik belum ada', Y, 'WARNING', ['klinik']),
    ('kamar kosong', tanpa(Y, 'kamar'), 'ERROR', ['**kamar**']), ('harga bukan angka', re.sub(r'harga: 850000', 'harga: -5', Y, count=1), 'ERROR', ['harga']), ('harga terlalu kecil', re.sub(r'harga: 850000', 'harga: 850', Y, count=1), 'WARNING', ['terlalu kecil']),
    ('foto contoh', ganti(Y, 'jenis: "kamar", contoh: false', 'jenis: "kamar", contoh: true'), 'WARNING', ['galeri nomor 1', 'gambar contoh']), ('status foto tidak jelas', ganti(Y, 'jenis: "kamar", contoh: false', 'jenis: "kamar"'), 'WARNING', ['galeri nomor 1', 'belum jelas']),
    ('foto hilang', ganti(Y, 'contoh-kolam.svg', 'hilang.svg'), 'ERROR', ['galeri', 'tidak ditemukan']), ('huruf besar kecil nama foto', ganti(Y, 'contoh-kolam.svg', 'Contoh-kolam.svg'), 'ERROR', ['galeri']), ('foto rusak', ganti(Y, 'contoh-kolam.svg', 'rusak.jpg'), 'ERROR', ['bukan foto JPG']),
    ('foto utama kosong', ganti(Y, 'fotoUtama: { foto: "assets/foto/asli.png"', 'fotoUtama: { foto: ""'), 'WARNING', ['fotoUtama']), ('foto utama contoh', ganti(Y, 'asli.png", contoh: false, ket: { en: "Front"', 'asli.png", contoh: true, ket: { en: "Front"'), 'WARNING', ['fotoUtama', 'contoh']), ('foto utama rusak', ganti(Y, 'foto: "assets/foto/asli.png", contoh: false, ket: { en: "Front"', 'foto: "assets/foto/rusak.jpg", contoh: false, ket: { en: "Front"'), 'ERROR', ['fotoUtama']),
    ('judul pratinjau link (T25)', Y, 'WARNING', ['T25']), ('data di luar paket (T23)', ganti(Y, 'paket: "complete"', 'paket: "website_only"'), 'WARNING', ['T23', 'menu']),
    ('link Maps salah', ganti(Y, 'maps: ""', 'maps: "http://jahat.example"'), 'ERROR', ['maps']), ('bentuk daftar salah', re.sub(r'^  minta: \[.*?^  \]', '  minta: "handuk"', Y, count=1, flags=re.S | re.M), 'ERROR', ['minta', 'daftar']),
    ('password', Y + '\n// password = "' + 'rahasia' + '123"', 'ERROR', ['password']), ('token', Y + '\n// ghp_' + 'a1' * 18, 'ERROR', ['Kemungkinan'])]:
    cek(f'{t}: {n}', lambda d=d, t=t, k=k: ada(d, t, *k))
cek('Isi rahasia tidak ikut tercetak di laporan', lambda: 'rahasia123' not in jalan(Y + '\n// password = "' + 'rahasia' + '123"')[1])
def lap(): f = tmp / 'l.md'; k, o = jalan(Y, '--laporan', str(f)); return k == 0 and '# Hasil pemeriksaan Villa Kelapa Miring' in f.read_text(encoding='utf-8')
cek('Laporan bisa disimpan ke berkas', lap)
def utuh(): d = pasang(Y); a = {x: x.read_bytes() for x in d.rglob('*') if x.is_file()}; jalan(d); return a == {x: x.read_bytes() for x in d.rglob('*') if x.is_file()}
cek('Pemeriksa tidak mengubah folder klien', utuh)
cek('Kode di villa.js tidak mendapat process milik Node', lambda: ada('const VILLA = { nama: process.env.HOME };', 'ERROR', 'process'))
print('--- T40 nama gambar yang bermasalah di Windows')
NG = lambda n: ganti(Y, 'foto: "assets/foto/asli.png", contoh: false, ket: { en: "Front"', f'foto: "assets/foto/{n}", contoh: false, ket: {{ en: "Front"')
for n in ('con.png', 'CON.jpg', 'lpt1.png', 'nul.foto.png', 'depan .png', 'depan.png ', 'depan.', 'aux/depan.png'): cek(f'Nama "{n}" ditolak dengan alasan Windows', lambda n=n: ada(NG(n), 'ERROR', 'fotoUtama', 'Windows'))
for n in ('console.png', 'kamar (1).png', 'teras.depan.png'): cek(f'Nama "{n}" tetap diterima', lambda n=n: (lambda d: ((d / 'assets/foto' / n).write_bytes(PNG), jalan(d)[0] == 0)[1])(pasang(NG(n))))
def kembar():
    f = tmp / 'kembar.mjs'; f.write_text("import fs from 'node:fs';const a=fs.readdirSync;fs.readdirSync=(d,...x)=>{const r=a(d,...x);return Array.isArray(r)&&r.includes('asli.png')?[...r,'ASLI.png']:r};", encoding='utf-8')
    o = subprocess.run(['node', '--import', f.as_uri(), str(CEK), str(pasang(Y))], capture_output=True, text=True, encoding='utf-8'); return o.returncode == 1 and 'hanya beda huruf besar kecil' in o.stdout
cek('Dua berkas yang hanya beda huruf besar kecil ditolak', kembar)
print('--- T42 villa.js berformat UTF-16')
for enk, awal in (('utf-16-le', b'\xff\xfe'), ('utf-16-be', b'\xfe\xff')):
    def u16(enk=enk, awal=awal): d = pasang(Y); (d / 'villa.js').write_bytes(awal + Y.encode(enk)); return ada(d, 'ERROR', 'UTF-16', 'UTF-8') and 'koma' not in jalan(d)[1]
    cek(f'{enk}: disebut formatnya, bukan salah koma', u16)
cek('UTF-8 dengan tanda BOM tetap diterima', lambda: (lambda d: ((d / 'villa.js').write_bytes(b'\xef\xbb\xbf' + Y.encode('utf-8')), jalan(d)[0] == 0)[1])(pasang(Y)))
shutil.rmtree(tmp, ignore_errors=True); g = hasil.count(False); print(f'\nJumlah {len(hasil)} | LULUS {len(hasil) - g} | GAGAL {g} | DILEWATI 0'); sys.exit(1 if g else 0)
