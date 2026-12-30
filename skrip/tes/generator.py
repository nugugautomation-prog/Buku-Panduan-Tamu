"""Tes Client Generator dan QC mandiri (Tahap 5B dan 5D).
Jalankan dari folder proyek:  python skrip/tes/generator.py
Perlu: Python, playwright, Pillow, Google Chrome, dan Node.js.
Proyek disalin dulu ke folder sementara, jadi folder template asli tidak pernah dipindah atau diubah.
Kegagalan sistem (tempat simpan menolak, proses mati) ditiru dari luar lewat "node --import". Generator tidak punya tombol khusus tes.
Di Windows, tes pintasan (symlink) dan sinyal penghenti dilewati, karena caranya berbeda."""
import functools, hashlib, json, os, re, shutil, signal, subprocess, sys, tempfile, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from bahan_uji import bahan, klien, dwi, foto
from PIL import Image, ImageChops, PngImagePlugin
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parents[2]; tmp = Path(tempfile.mkdtemp()).resolve(); P = tmp / 'proyek'; shutil.copytree(R, P, ignore=shutil.ignore_patterns('.git', '__pycache__'))
hasil = []; PAKET = ('website_only', 'guest_directory_only', 'complete'); no = 0
def cek(nama, fn):
    if os.name == 'nt' and re.search(r'intasan|Dihentikan|Dimatikan|Mati saat', nama): hasil.append('DILEWATI'); return print(f'DILEWATI {nama} (butuh Linux atau macOS)', flush=True)
    try: ok, ket = fn(), ''
    except Exception as e: ok, ket = False, f'{type(e).__name__} {str(e).splitlines()[0][:150] if str(e) else ""}'
    st = 'DILEWATI' if ok == 'lewati' else 'LULUS' if ok else 'GAGAL'; hasil.append(st); print(f'{st:9}{nama} {ket}', flush=True)
def baru(n='t'):
    global no; no += 1; d = tmp / f'{n}{no}'; d.mkdir(); return d
def gen(*a, proyek=P, masuk=None, pra=None, cwd=None):
    o = subprocess.run(['node', *(['--import', pra.as_uri()] if pra else []), str(proyek / 'skrip/buat-klien/buat-klien.mjs'), *map(str, a)], capture_output=True, text=True, encoding='utf-8', input=masuk, cwd=cwd or tmp, timeout=60); o.semua = o.stdout + o.stderr; return o
def qc(f, *a): o = subprocess.run(['node', str(P / 'skrip/buat-klien/qc-hasil.mjs'), str(f), *map(str, a)], capture_output=True, text=True, encoding='utf-8', cwd=tmp); o.semua = o.stdout + o.stderr; return o
sidik = lambda d: {str(x.relative_to(d)): hashlib.sha256(x.read_bytes()).hexdigest() for x in sorted(d.rglob('*')) if x.is_file()}
def isi(d): return {x.relative_to(d).as_posix(): x.read_bytes() for x in d.rglob('*') if x.is_file()}
kosong = lambda t: not list(t.iterdir())
villa = lambda f: json.loads(re.search(r'const VILLA = (\{.*\});', (f / 'web/villa.js').read_text(encoding='utf-8'), re.S)[1])

print('--- Enam instalasi: dua klien, tiga paket')
H = {}; BH = {}; OUT = baru('hasil')
for k in 'AB':
    for p in PAKET:
        BH[k, p] = bahan(baru('bahan'), k, p); awal = sidik(BH[k, p]); f = f'klien-{k.lower()}-{p.replace("_", "-")}'
        o = gen(BH[k, p], '--paket', p, '--tujuan', OUT, '--folder', f); H[k, p] = OUT / f
        cek(f'{k} {p}: dibuat', lambda: o.returncode == 0 and 'BERHASIL' in o.stdout and sorted(x.name for x in H[k, p].iterdir()) == ['catatan-alat.json', 'laporan-qc.md', 'manifest.json', 'web'])
        cek(f'{k} {p}: QC mandiri lolos, tanpa ERROR', lambda: (lambda q: q.returncode == 0 and '**ERROR**' not in q.stdout and q.stdout.count('| Lolos |') == 16)(qc(H[k, p], '--bahan', BH[k, p])))
        cek(f'{k} {p}: folder bahan tidak berubah', lambda: sidik(BH[k, p]) == awal)
cek('Tidak ada folder sementara tertinggal', lambda: len(list(OUT.iterdir())) == 6)
print('--- T23: isi berkas, bukan tampilan')
HANYA = {'web': 'Webk', 'tamu': 'Tamuk'}
for (k, p), f in H.items():
    lain = 'B' if k == 'A' else 'A'; semua = b'\n'.join(isi(f).values()); d = klien(k, p); web, tamu = p != 'guest_directory_only', p != 'website_only'
    cek(f'{k} {p}: tidak ada data klien {lain}', lambda: not re.search(rb'(Webk|Tamuk|Umumk|CatatanBahan)' + lain.encode(), semua) and klien(lain)['nama'].encode() not in semua and not any(x.name.startswith(lain.lower() + '-') for x in f.rglob('*')))
    cek(f'{k} {p}: data yang dibeli ada, yang tidak dibeli tidak ada', lambda: ((b'Webk' in semua) == web) and ((b'Tamuk' in semua) == tamu) and b'Umumk' in semua)
    nomor = {'web': ('6281100000001', '0370 000001') if k == 'A' else ('6285700000003', '0376 000003'), 'tamu': ('081100000002', '0370 000002', '0370 000005') if k == 'A' else ('6287800000004', '0376 000004', '0376 000006')}
    rap = lambda b: re.sub(rb'[ +-]', b'', b)
    cek(f'{k} {p}: nomor produk lain tidak ada', lambda: all(rap(n.encode()).lstrip(b'0') not in rap(isi(f)['web/villa.js']) for b, ada in (('web', web), ('tamu', tamu)) if not ada for n in nomor[b]))
    cek(f'{k} {p}: hanya foto paket ini', lambda: {x.name[2:-4] for x in (f / 'web/assets/foto').iterdir()} == ({'depan', 'kamar1', 'kamar2', 'taman', 'teras', 'bagikan'} if web else {'bagikan'}))
    cek(f'{k} {p}: catatan bahan, merek sementara, dan ilustrasi tidak ikut', lambda: b'CatatanBahan' not in semua and b'Merek Sementara' not in semua and b'<!--contoh' not in semua and b'coconut' not in semua and '"gambar"' not in json.dumps(villa(f)))
cek('Complete memuat semua bagian kedua produk', lambda: all(x in villa(H['A', 'complete']) for x in ('kamar', 'galeri', 'ota', 'menu', 'menuInfo', 'wisata', 'darurat', 'whatsapp', 'waResepsionis')))
def cadanganWa(): b = bahan(baru('b'), 'A', 'guest_directory_only', waResepsionis=''); t = baru(); o = gen(b, '--paket', 'guest_directory_only', '--tujuan', t); v = villa(next(t.iterdir())); return o.returncode == 0 and v['waResepsionis'] == '0811 0000 0001' and 'whatsapp' not in v
cek('Panduan Tamu tanpa WA resepsionis: nomor pemesanan dipindah, bukan hilang', cadanganWa)
def samaHtml(): h = {k: re.search(r'<script src="villa.js"></script>.*', (f / 'web/index.html').read_text(encoding='utf-8'), re.S)[0] for k, f in H.items()}; return len(set(h.values())) == 1
cek('Kode JavaScript sama persis di keenam instalasi (keputusan A1)', samaHtml)
def daftarLengkap():
    A = json.loads((P / 'skrip/buat-klien/paket.json').read_text(encoding='utf-8')); pakai = set(re.findall(r'\bV\.([a-zA-Z]+)', (P / 'template/index.html').read_text(encoding='utf-8'))) | set(re.findall(r'data-v="(\w+)"', (P / 'template/index.html').read_text(encoding='utf-8')))
    tpl = set(re.findall(r'^  (\w+):', (P / 'template/villa.js').read_text(encoding='utf-8'), re.M)) | set(re.findall(r', *(\w+): \{ en', '')); tidak = {x for x in pakai | tpl if x not in A['data']}; return not tidak or print(tidak)
cek('Setiap data yang dipakai template ada di paket.json', daftarLengkap)
def asing(): b = bahan(baru('b'), 'A', galery=['salah ketik'], tanggalLahir='rahasia pribadi'); t = baru(); o = gen(b, '--paket', 'complete', '--tujuan', t); f = next(t.iterdir()); return o.returncode == 0 and all(x in (f / 'laporan-qc.md').read_text(encoding='utf-8') for x in ('galery', 'tanggalLahir')) and b'rahasia pribadi' not in b''.join(isi(f).values())
cek('Bagian tidak dikenal dilaporkan dan tidak ikut', asing)
print('--- T25: metadata di HTML mentah')
import html as _h
def kepala(f): s = (f / 'web/index.html').read_text(encoding='utf-8').split('<style>')[0]; m = lambda r: (lambda x: _h.unescape(x[1]) if x else None)(re.search(r, s)); return {'lang': m(r'<html lang="(\w+)"'), 'title': m(r'<title>(.*?)</title>'), 'desc': m(r'name="description" content="(.*?)"'), **{x: m(rf'property="og:{x}" content="(.*?)"') for x in ('title', 'description', 'image', 'site_name', 'url') for x in [x]} , 'ogt': m(r'og:title" content="(.*?)"'), 'judul': m(r'<title>(.*?)</title>'), 'kanon': m(r'canonical" href="(.*?)"'), 'ikon': m(r'rel="icon" href="(.*?)"')}
for (k, p), f in H.items():
    d = klien(k, p); L = d['bahasaUtama']; a = d['metadata']['alamat'].rstrip('/')
    cek(f'{k} {p}: judul, deskripsi, Open Graph, kanonis, favicon, bahasa', lambda: (lambda h: h['lang'] == L and h['judul'] == h['ogt'] == d['metadata']['judul'][L] and h['desc'] == h['description'] == d['metadata']['deskripsi'][L] and h['site_name'] == d['nama'] and h['kanon'] == h['url'] == a + '/' and h['image'] == f'{a}/assets/foto/{k.lower()}-bagikan.jpg' and h['ikon'] == d['tema']['favicon'])(kepala(f)))
cek('Tidak ada tulisan "Nama Penginapan" atau nama contoh', lambda: not any(re.search(rb'Nama Penginapan|Kelapa Miring|Bukit Hijau|Hospitality Digital', b) for f in H.values() for b in isi(f).values()))
def tanpaDomain(): d = klien('A'); d['metadata'].update(alamat='', judul='', deskripsi=''); b = bahan(baru('b'), 'A', data=d); t = baru(); o = gen(b, '--paket', 'complete', '--tujuan', t); f = next(t.iterdir()); h = kepala(f); return o.returncode == 0 and h['kanon'] is None and h['image'] is None and h['judul'] == d['nama'] and h['desc'] == 'WebkA ringkas ID' and 'Domain belum ada' in (f / 'laporan-qc.md').read_text(encoding='utf-8') and not (f / 'web/assets/foto/a-bagikan.jpg').exists()
cek('Domain kosong: tidak dikarang, ada WARNING', tanpaDomain)
def tamuTanpaDesk(): d = klien('A', 'guest_directory_only'); d['metadata'].update(judul='', deskripsi=''); b = bahan(baru('b'), 'A', data=d); t = baru(); gen(b, '--paket', 'guest_directory_only', '--tujuan', t); h = kepala(next(t.iterdir())); return h['judul'] == 'Panduan Tamu Vila Angsana Uji' and 'Webk' not in h['desc']
cek('Paket Panduan Tamu tanpa deskripsi: tidak meminjam tulisan web', tamuTanpaDesk)
def aneh():
    n = 'Vila "Dé\'Laut" & <b>Co</b> $& $1 \\ </title><script>window.X=1</script>'; d = klien('A', nama=n); d['metadata']['judul'] = ''; b = bahan(baru('b'), 'A', data=d); t = baru(); o = gen(b, '--paket', 'complete', '--tujuan', t, '--folder', 'klien-aneh'); f = t / 'klien-aneh'; s = (f / 'web/index.html').read_text(encoding='utf-8')
    return o.returncode == 0 and kepala(f)['judul'] == n and '<script>window.X' not in s and json.loads((f / 'manifest.json').read_text(encoding='utf-8'))['nama'] == n and qc(f).returncode == 0
cek('Nama berisi tanda kutip, kode HTML, dan $&: aman dan utuh', aneh)
def namaFolder(): b = bahan(baru('b'), 'A', nama='Vila Élan & "Rasa"/../..'); t = baru(); o = gen(b, '--paket', 'complete', '--tujuan', t); return o.returncode == 0 and [x.name for x in t.iterdir()] == ['klien-vila-elan-rasa']
cek('Nama folder dirapikan dari nama aneh', namaFolder)
def wajar(): d = klien('A'); d['ringkas'] = dwi('Bawa dokumen/paspor, scan QRcode (di meja), kamar 1/2, hasil cek suhu/udara'); b = bahan(baru('b'), 'A', data=d); t = baru(); o = gen(b, '--paket', 'complete', '--tujuan', t); return o.returncode == 0 or print(o.semua[:400])
cek('Tulisan wajar dengan garis miring tidak dianggap salah', wajar)
def bukanLatin(): b = bahan(baru('b'), 'A', nama='别墅'); t = baru(); o = gen(b, '--paket', 'complete', '--tujuan', t); return o.returncode == 2 and '--folder' in o.stderr and kosong(t)
cek('Nama tanpa huruf Latin: minta nama folder', bukanLatin)
print('--- Manifest')
M = {k: json.loads((f / 'manifest.json').read_text(encoding='utf-8')) for k, f in H.items()}; VERSI = json.loads((R / 'versi.json').read_text())
cek('ID unik dan tidak memuat nama', lambda: len({m['idInstalasi'] for m in M.values()}) == 6 and all(re.fullmatch(r'hd-[0-9a-hjkmnp-tv-z]{16}', m['idInstalasi']) for m in M.values()))
cek('Paket, fitur, dan versi benar', lambda: all(m['paket'] == p and m['fitur'] == {'website_only': ['web-penginapan'], 'guest_directory_only': ['panduan-tamu'], 'complete': ['web-penginapan', 'panduan-tamu']}[p] and m['versiTemplate'] == VERSI['template'] and m['versiGenerator'] == VERSI['generator'] for (k, p), m in M.items()))
cek('Ukuran dan sidik jari sama dengan berkas sebenarnya', lambda: all({x['nama']: (x['ukuran'], x['sidik']) for x in m['berkas']} == {n[4:].replace('\\', '/'): (len(b), 'sha256:' + hashlib.sha256(b).hexdigest()) for n, b in isi(H[k]).items() if n.startswith('web')} for k, m in M.items()))
cek('Sidik template sama dengan template', lambda: M['A', 'complete']['sidikTemplate'] == 'sha256:' + hashlib.sha256((P / 'template/index.html').read_bytes()).hexdigest())
cek('Tidak memuat nomor telepon, alamat folder, atau foto GPS', lambda: not any(re.search(r'0370|0376|0811|0857|628|' + re.escape(str(tmp)), re.sub(r'"(sidik|idInst|dibuat)\w*": "[^"]*"', '', (f / 'manifest.json').read_text())) for f in H.values()))
cek('Manifest dan catatan tidak berada di folder web', lambda: not any('manifest' in x.name or 'catatan' in x.name for f in H.values() for x in (f / 'web').rglob('*')))
print('--- Foto')
def gps():
    for (k, p), f in H.items():
        for x in (f / 'web/assets/foto').iterdir():
            a, c = Image.open(BH[k, p] / 'assets/foto' / x.name), Image.open(x); assert a.getexif().get_ifd(0x8825) and a.getexif()[0x010f] == 'KameraRahasia'
            if dict(c.getexif()) != {0x0112: 6} or c.getexif().get_ifd(0x8825) or b'KameraRahasia' in x.read_bytes() or ImageChops.difference(a.convert('RGB'), c.convert('RGB')).getbbox(): return False
    return True
cek('GPS dan nama kamera hilang, arah foto tetap, gambarnya sama persis', gps)
def fotoLain(ubah, data=None, paket='complete'):
    b = bahan(baru('b'), 'A', paket, data=data); ubah(b); t = baru(); o = gen(b, '--paket', paket, '--tujuan', t); return o, t, b
def tersembunyi():
    def u(b): f = b / 'assets/foto/a-depan.jpg'; im = Image.open(f); im.save(f, progressive=True, exif=im.getexif(), xmp=b'<x:xmpmeta exif:GPSLatitude="8,21S"/>', comment=b'GPSLatitude 8.35', icc_profile=b'warna' * 40); f.write_bytes(f.read_bytes() + (b / 'assets/foto/a-teras.jpg').read_bytes())
    o, t, b = fotoLain(u); c = (next(t.iterdir()) / 'web/assets/foto/a-depan.jpg').read_bytes(); return o.returncode == 0 and b'GPS' not in c and b'Exif' in c and b'ICC_PROFILE' in c and c.count(b'\xff\xd8\xff') == 1
cek('GPS di XMP, komentar, dan foto kedua di belakang ikut hilang', tersembunyi)
def png():
    def u(b): im = Image.open(b / 'assets/foto/a-depan.jpg'); e = im.getexif(); im.save(b / 'assets/foto/a-depan.png', exif=e)
    d = klien('A'); d['fotoUtama']['foto'] = 'assets/foto/a-depan.png'; o, t, b = fotoLain(u, d); l = (next(t.iterdir()) / 'laporan-qc.md').read_text(encoding='utf-8'); return o.returncode == 0 and 'GPS. Format PNG tidak dibersihkan otomatis' in l and '## WARNING' in l
cek('PNG dengan GPS: WARNING, tidak diklaim bersih', png)
def webp():
    def u(b): im = Image.open(b / 'assets/foto/a-depan.jpg'); im.save(b / 'assets/foto/a-depan.webp', exif=im.getexif())
    d = klien('A'); d['fotoUtama']['foto'] = 'assets/foto/a-depan.webp'; o, t, b = fotoLain(u, d); return o.returncode == 0 and 'Format WEBP tidak dibersihkan' in (next(t.iterdir()) / 'laporan-qc.md').read_text(encoding='utf-8')
cek('WEBP dengan GPS: WARNING', webp)
def tolak(nama, data=None, ubah=lambda b: None, kata=(), paket='complete', kode=1):
    def f():
        o, t, b = fotoLain(ubah, data, paket); return (o.returncode == kode and kosong(t) and 'TIDAK JADI' in o.stderr and 'BERHASIL' not in o.stdout and all(x in o.semua for x in kata)) or print(o.returncode, list(t.iterdir()), o.semua[-500:])
    cek(nama, f)
def dg(f, **k): d = klien('A', **k); f(d); return d
tolak('Foto contoh ditolak', dg(lambda d: d['galeri'][0].update(contoh=True)), kata=['galeri nomor 1', 'gambar contoh'])
tolak('Foto tanpa status ditolak', dg(lambda d: d['kamar'][0].pop('contoh')), kata=['kamar nomor 1', 'belum dipastikan asli'])
tolak('Foto utama bentuk lama tanpa status ditolak', dg(lambda d: d.update(fotoUtama='assets/foto/a-depan.jpg')), kata=['fotoUtama', 'belum dipastikan'])
tolak('Foto pratinjau tanpa status ditolak', dg(lambda d: d['metadata'].update(ogGambar='assets/foto/a-bagikan.jpg')), kata=['ogGambar', 'belum dipastikan'])
tolak('Gambar contoh proyek yang mengaku asli ditolak', dg(lambda d: d['galeri'][0].update(foto='assets/foto/x.svg')), lambda b: shutil.copy(R / 'dokumen/contoh-konfigurasi/foto-contoh/contoh-kolam.svg', b / 'assets/foto/x.svg'), ['bawaan proyek'])
tolak('Foto hilang ditolak', ubah=lambda b: (b / 'assets/foto/a-taman.jpg').unlink(), kata=['tidak ditemukan'])
tolak('Foto terpotong ditolak', ubah=lambda b: (b / 'assets/foto/a-taman.jpg').write_bytes((b / 'assets/foto/a-taman.jpg').read_bytes()[:900]), kata=['terpotong'])
tolak('SVG berisi program ditolak', ubah=lambda b: (b / 'assets/icons/a-logo.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg"><script>1</script></svg>'), kata=['program'])
def tanpaFoto(): d = klien('A'); d['kamar'][0].update(foto='', contoh=False); d['fotoUtama'] = {'foto': ''}; o, t, b = fotoLain(lambda b: None, d); l = (next(t.iterdir()) / 'laporan-qc.md').read_text(encoding='utf-8'); return o.returncode == 0 and 'Foto menyusul' in l and 'Belum ada foto utama' in l
cek('Foto kosong boleh, dengan WARNING "Foto menyusul"', tanpaFoto)
def tidakUbahStatus(): o, t, b = fotoLain(lambda b: None, dg(lambda d: d['galeri'][0].update(contoh=True))); return '"contoh": true' in (b / 'villa.js').read_text(encoding='utf-8')
cek('Generator tidak mengubah status foto di bahan', tidakUbahStatus)
print('--- Bahan yang tidak benar')
tolak('villa.js tidak ada', ubah=lambda b: (b / 'villa.js').unlink(), kata=['villa.js', 'tidak ada'])
tolak('villa.js salah tulis, nomor baris disebut', ubah=lambda b: (b / 'villa.js').write_text('const VILLA = {\n  nama: "A"\n  paket: "complete"\n};'), kata=['baris 3'])
tolak('Nomor WA kosong', dg(lambda d: d.update(whatsapp='')), kata=['whatsapp'])
tolak('Paket di bahan berbeda dengan pilihan', dg(lambda d: d.update(paket='website_only')), kata=['Paket tidak sama'])
tolak('Nama contoh', dg(lambda d: d.update(nama='Villa Kelapa Miring')), kata=['nama contoh'])
tolak('Mode contoh', dg(lambda d: d.update(contoh=True)), kata=['mode contoh'])
tolak('Alamat web salah', dg(lambda d: d['metadata'].update(alamat='http://angsana.example')), kata=['metadata.alamat'])
tolak('Rahasia di villa.js, isinya tidak dicetak', ubah=lambda b: (b / 'villa.js').write_text((b / 'villa.js').read_text() + '// ghp_' + 'a1' * 18), kata=['Kemungkinan'])
for n, c in (('mencoba membaca komputer', 'const VILLA = { nama: process.env.HOME };'), ('mencoba memuat modul', 'const VILLA = { nama: require("fs").readFileSync("/etc/hostname", "utf8") };'), ('berputar tanpa henti', 'while (1);'), ('berputar saat dibaca', 'const VILLA = { get nama() { while (1); } };'), ('melempar objek aneh', 'throw new Proxy({}, {});')):
    tolak(f'villa.js {n}', ubah=lambda b, c=c: (b / 'villa.js').write_text(c), kata=['villa.js'])
def lain(nama, *a, kode, kata, siap=None): cek(nama, lambda: (lambda o: (o.returncode == kode and all(x in o.semua for x in kata) and 'BERHASIL' not in o.stdout) or print(o.returncode, o.semua[-300:]))(gen(*a)))
b0 = BH['A', 'complete']
lain('Folder bahan tidak ada', tmp / 'tidak-ada', '--paket', 'complete', '--tujuan', OUT, kode=1, kata=['tidak ditemukan'])
lain('Tempat hasil tidak ada', b0, '--paket', 'complete', '--tujuan', tmp / 'tidak-ada', kode=1, kata=['tidak ditemukan'])
lain('Paket tidak dikenal', b0, '--paket', 'premium', '--tujuan', OUT, kode=2, kata=['premium'])
lain('Pilihan --timpa tidak ada', b0, '--paket', 'complete', '--tujuan', OUT, '--timpa', kode=2, kata=['tidak dikenal'])
print('--- Tidak menimpa')
def ada(nama, siap, folder='klien-uji', sama=None):
    def f():
        t = baru(); siap(t); s = sidik(t); n = sorted(x.name for x in t.iterdir()); o = gen(b0, '--paket', 'complete', '--tujuan', t, '--folder', folder); return o.returncode == 1 and 'sudah ada' in o.semua and '--folder klien-uji-2' in o.semua and sidik(t) == s and sorted(x.name for x in t.iterdir()) == n
    cek(nama, f)
ada('Folder tujuan berisi: berhenti, isinya tetap', lambda t: ((t / 'klien-uji').mkdir(), (t / 'klien-uji/penting.txt').write_text('jangan hilang')))
ada('Folder tujuan kosong: tetap dianggap ada', lambda t: (t / 'klien-uji').mkdir())
ada('Beda huruf besar kecil: dianggap ada', lambda t: (t / 'Klien-UJI').mkdir())
ada('Ada berkas bernama sama: berhenti', lambda t: (t / 'klien-uji').write_text('berkas'))
def duplikat():
    t = baru(); a = gen(b0, '--paket', 'complete', '--tujuan', t); s = sidik(t); c = gen(b0, '--paket', 'complete', '--tujuan', t); d = gen(b0, '--paket', 'complete', '--tujuan', t, '--folder', 'klien-vila-angsana-uji-2'); return (a.returncode, c.returncode, d.returncode) == (0, 1, 0) and {k: v for k, v in sidik(t).items() if '-uji-2' not in k} == s
cek('Nama sama dua kali: yang kedua berhenti, lalu bisa dengan nama saran', duplikat)
def serentak():
    t = baru(); q = [subprocess.Popen(['node', str(P / 'skrip/buat-klien/buat-klien.mjs'), str(b0), '--paket', 'complete', '--tujuan', str(t)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for _ in range(6)]; k = [x.wait() for x in q]; return k.count(0) == 1 and len(list(t.iterdir())) == 1 and qc(next(t.iterdir())).returncode == 0
cek('Enam proses berebut nama yang sama: hanya satu berhasil dan utuh', serentak)
print('--- Pertanyaan satu per satu')
def tanya(j, siap=lambda t: None): t = baru(); siap(t); return gen(masuk='\n'.join(x.replace('@', str(t)) for x in j) + '\n'), t
cek('Bahan, paket 1 sampai 3, lalu tempat', lambda: (lambda o: o[0].returncode == 0 and M and json.loads((o[1] / 'klien-losmen-beringin-uji/manifest.json').read_text())['paket'] == 'website_only')(tanya([f'"{BH["B", "website_only"]}"', '1', '@'])))
cek('Folder sudah ada: menawarkan nama lain', lambda: (lambda o: o[0].returncode == 0 and (o[1] / 'klien-vila-angsana-uji-2/manifest.json').exists() and kosong(o[1] / 'klien-vila-angsana-uji'))(tanya([str(b0), '3', '@', ''], lambda t: (t / 'klien-vila-angsana-uji').mkdir())))
cek('Dibatalkan di tengah pertanyaan: tidak ada yang dibuat', lambda: (lambda o: o[0].returncode == 2 and kosong(o[1]))(tanya([str(b0)])))
print('--- Kegagalan saat proses')
def pra(isi): f = baru('pra') / 'p.mjs'; f.write_text("import fs from 'node:fs';import path from 'node:path';\n" + isi); return f
def rusak(nama, kode_js, kode, boleh_sisa=False, kata=()):
    def f():
        b = bahan(baru('b'), 'A'); s = sidik(b); t = baru(); (t / 'milik-orang').mkdir(); (t / 'milik-orang/a.txt').write_text('x'); o = gen(b, '--paket', 'complete', '--tujuan', t, '--folder', 'klien-uji', pra=pra(kode_js)); n = [x.name for x in t.iterdir() if x.name != 'milik-orang']
        jadi = (t / 'klien-uji/manifest.json').exists(); aman = not jadi and sidik(b) == s and (t / 'milik-orang/a.txt').read_text() == 'x' and 'BERHASIL' not in o.stdout and all(x in o.semua for x in kata)
        return (o.returncode == kode and aman and (all(x.startswith('.sementara-') or x == 'klien-uji' for x in n) if boleh_sisa else not n)) or print(o.returncode, n, o.semua[-300:])
    cek(nama, f)
for w in ('index.html', 'villa.js', 'a-kamar1.jpg', 'manifest.json', 'laporan-qc.md', 'catatan-alat.json', 'BELUM-JADI.txt'):
    rusak(f'Tempat simpan penuh saat menulis {w}', f"const a=fs.writeFileSync;fs.writeFileSync=(f,...x)=>{{if(String(f).endsWith('{w}')){{const e=Error('ENOSPC: no space left');e.code='ENOSPC';throw e}}return a(f,...x)}};", 1, kata=['ENOSPC'])
def tolakPindah(syarat, kode='EPERM'): return f"let n=0;const a=fs.renameSync;fs.renameSync=(...x)=>{{n++;if({syarat}){{const e=Error('{kode}: ditolak (tiruan)');e.code='{kode}';throw e}}return a(...x)}};"
for i in range(1, 5): rusak(f'Pemindahan ditolak terus sejak langkah {i}: gagal dengan saran', tolakPindah(f'n>={i}'), 1, kata=['EPERM', 'Protection history', 'Jangan mematikan antivirus'])
def sesaat(i, kode):
    t = baru(); o = gen(b0, '--paket', 'complete', '--tujuan', t, '--folder', 'klien-uji', pra=pra(tolakPindah(f'n>={i}&&n<{i + 3}', kode)))
    return (o.returncode == 0 and 'BERHASIL' in o.stdout and [x.name for x in t.iterdir()] == ['klien-uji'] and qc(t / 'klien-uji').returncode == 0) or print(o.returncode, o.semua[-300:])
for i, kode in ((1, 'EPERM'), (2, 'EACCES'), (3, 'EBUSY'), (4, 'EPERM')): cek(f'T34 {kode} sesaat di langkah {i}: dicoba ulang sampai berhasil', lambda: sesaat(i, kode))
def asingMasuk():
    t = baru(); o = gen(b0, '--paket', 'complete', '--tujuan', t, '--folder', 'klien-uji', pra=pra("let n=0;const a=fs.renameSync;fs.renameSync=(s,d)=>{if(++n>=2){const e=Error('EPERM');e.code='EPERM';throw e}a(s,d);fs.writeFileSync(path.join(path.dirname(d),'penting.txt'),'punya saya');fs.writeFileSync(path.join(d,'catatan.txt'),'juga punya saya')};"))
    ada = sorted(x.relative_to(t).as_posix() for x in t.rglob('*'))
    return (o.returncode == 1 and ada == ['klien-uji', 'klien-uji/penting.txt', 'klien-uji/web', 'klien-uji/web/catatan.txt'] and 'tidak dihapus' in o.stderr) or print(o.returncode, ada, o.stderr[-300:])
cek('T35 berkas orang lain di folder tujuan tidak ikut terhapus', asingMasuk)
rusak('T41 Windows menolak membuat folder sementara: ada saran', "const a=fs.mkdirSync;fs.mkdirSync=(f,...x)=>{if(String(f).includes('.sementara')){const e=Error('EACCES: ditolak');e.code='EACCES';throw e}return a(f,...x)};", 1, kata=['EACCES', 'Protection history'])
rusak('Folder tujuan muncul tepat sebelum dipindah', "const a=fs.mkdirSync;fs.mkdirSync=(f,...x)=>{if(String(f).endsWith('klien-uji')){const e=Error('EEXIST');e.code='EEXIST';throw e}return a(f,...x)};", 1, kata=['tidak disentuh'])
rusak('Salinan foto rusak saat ditulis', "const a=fs.writeFileSync;fs.writeFileSync=(f,b,...x)=>a(f,String(f).endsWith('a-kamar1.jpg')?b.subarray(0,500):b,...x);", 1)
for s, k in (('SIGINT', 130), ('SIGTERM', 130)): rusak(f'Dihentikan dengan {s}: dibersihkan', f"const a=fs.writeFileSync;let n=0;fs.writeFileSync=(...x)=>{{if(++n===4)process.kill(process.pid,'{s}');return a(...x)}};", k, kata=['Dihentikan'])
rusak('Dimatikan paksa: sisa dikenali dan bukan folder jadi', "const a=fs.writeFileSync;let n=0;fs.writeFileSync=(...x)=>{if(++n===5)process.kill(process.pid,'SIGKILL');return a(...x)};", -9, True)
def matiPindah():
    t = baru(); gen(b0, '--paket', 'complete', '--tujuan', t, '--folder', 'klien-uji', pra=pra("let n=0;const a=fs.renameSync;fs.renameSync=(...x)=>{if(++n===3)process.kill(process.pid,'SIGKILL');return a(...x)};")); q = qc(t / 'klien-uji'); o = gen(b0, '--paket', 'complete', '--tujuan', t, '--folder', 'klien-lain')
    return q.returncode == 1 and 'belum selesai dibuat' in q.stdout and 'sisa proses lama' in o.stdout and o.returncode == 0 and (t / 'klien-uji').exists()
cek('Mati saat pemindahan: QC menolak, proses berikutnya memberi tahu', matiPindah)
print('--- QC mandiri menemukan perubahan')
def ubah(nama, f, no_cek, k=('A', 'website_only'), pakai_bahan=True, manifest=False):
    def g():
        d = baru('qc') / 'klien'; shutil.copytree(H[k], d); s = f(d)
        if manifest: m = json.loads((d / 'manifest.json').read_text(encoding='utf-8')); m['berkas'] = [{'nama': str(x.relative_to(d / 'web')).replace('\\', '/'), 'ukuran': x.stat().st_size, 'sidik': 'sha256:' + hashlib.sha256(x.read_bytes()).hexdigest()} for x in sorted((d / 'web').rglob('*')) if x.is_file()]; (d / 'manifest.json').write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding='utf-8')
        q = qc(d, *(['--bahan', BH[k]] if pakai_bahan else [])); return (q.returncode == 1 and re.search(rf'^\| {no_cek} \| .* \| \*\*ERROR\*\* \|$', q.stdout, re.M)) or print(q.stdout[:1800])
    cek(f'{no_cek}. {nama}', g)
def sunting(n, a, c): return lambda d: (lambda f: (lambda s: (f.write_text(s.replace(a, c, 1), encoding='utf-8')) if a in s else 1 / 0)(f.read_text(encoding='utf-8')))(d / n)
H_, V_ = 'web/index.html', 'web/villa.js'
ubah('Berkas asing di folder klien', lambda d: (d / 'catatan.txt').write_text('x'), 1); ubah('Berkas tidak dikenal di folder web', lambda d: (d / 'web/data.csv').write_text('x'), 1)
ubah('Laporan QC hilang', lambda d: (d / 'laporan-qc.md').unlink(), 1); ubah('Paket di manifest diganti', sunting('manifest.json', '"paket": "website_only"', '"paket": "complete"'), 2)
ubah('Data menu disisipkan', sunting(V_, '"nama":', '"menuInfo": {"en": "x", "id": "x"},\n  "nama":'), 3, manifest=True); ubah('Tulisan produk lain di HTML', sunting(H_, '</body>', '<!-- TamukA hidangan ID --></body>'), 3, manifest=True)
ubah('Komentar di villa.js', sunting(V_, 'const VILLA', '/* catatan */ const VILLA'), 3, manifest=True, pakai_bahan=False)
ubah('Foto yang tidak dipakai', lambda d: shutil.copy(BH['A', 'website_only'] / 'assets/foto/a-tidakdipakai.jpg', d / 'web/assets/foto/'), 4, manifest=True)
ubah('Judul dihapus', lambda d: (lambda f: f.write_text(re.sub(r'<title>.*?</title>', '<title></title>', f.read_text(encoding='utf-8')), encoding='utf-8'))(d / H_), 5, manifest=True); ubah('Deskripsi ganda', sunting(H_, '<meta name="description"', '<meta name="description" content="x"><meta name="description"'), 5, manifest=True)
ubah('Nama contoh di HTML', sunting(H_, '</body>', '<p>Villa Kelapa Miring</p></body>'), 6, manifest=True); ubah('Password di HTML', sunting(H_, '</body>', '<!-- password = "' + 'rahasia' + '123" --></body>'), 7, manifest=True)
ubah('Nomor telepon di manifest', sunting('manifest.json', '"skema": 1', '"kontak": "0811' + '00000001", "skema": 1'), 7); ubah('Alamat folder Linux', sunting(H_, '</body>', '<!-- /home/budi/klien --></body>'), 8, manifest=True)
ubah('Alamat folder Windows', sunting(H_, '</body>', '<!-- C:\\Users\\Budi\\klien --></body>'), 8, manifest=True); ubah('Kode alat internal', sunting(H_, '</body>', '<!-- audit-villa --></body>'), 9, manifest=True)
ubah('Nama di manifest diganti', sunting('manifest.json', '"nama": "Vila Angsana Uji"', '"nama": "Lain"'), 10); ubah('ID catatan berbeda', sunting('catatan-alat.json', '"idInstalasi": "hd-', '"idInstalasi": "hd-0'), 10)
ubah('Harga diubah setelah dibuat', sunting(V_, '611000', '1'), 11); ubah('Berkas dihapus setelah dibuat', lambda d: (d / 'web/assets/foto/a-taman.jpg').unlink(), 12)
ubah('Foto diganti dengan yang ber-GPS', lambda d: shutil.copy(BH['A', 'website_only'] / 'assets/foto/a-taman.jpg', d / 'web/assets/foto/a-taman.jpg'), 13, manifest=True); ubah('Status foto diubah menjadi contoh', lambda d: (lambda f, v: f.write_text(f.read_text(encoding='utf-8').split('const VILLA')[0] + 'const VILLA = ' + json.dumps(v, ensure_ascii=False, indent=2) + ';\n', encoding='utf-8'))(d / V_, (lambda v: (v['galeri'][0].update(contoh=True), v)[1])(villa(d))), 13, manifest=True)
ubah('Menu ke Panduan Tamu dihidupkan', sunting(H_, '<a class="l" hidden', '<a class="l" href="#guest"'), 14, manifest=True); ubah('HTML mengambil dari folder induk', sunting(H_, 'src="villa.js"', 'src="../../template/villa.js"'), 15, manifest=True)
ubah('Tautan ke web di paket Panduan Tamu', sunting(H_, '<a class="l o" hidden', '<a class="l o" href="#rooms"'), 14, ('A', 'guest_directory_only'), manifest=True)
print('--- Keamanan alamat')
tolak('Foto dengan ../', dg(lambda d: d['galeri'][0].update(foto='assets/../../rahasia.jpg')), kata=['tidak bisa dipakai'])
tolak('Foto dengan alamat penuh', dg(lambda d: d['galeri'][0].update(foto=str(tmp / 'x.jpg'))), kata=['tidak bisa dipakai'])
tolak('Foto di luar assets', dg(lambda d: d['galeri'][0].update(foto='villa.js')), kata=['assets'])
def pintas(b): x = baru('luar') / 'rahasia.jpg'; foto(x, (1, 2, 3)); f = b / 'assets/foto/a-taman.jpg'; f.unlink(); f.symlink_to(x)
tolak('Pintasan foto ke luar folder bahan', ubah=pintas, kata=['ke luar folder'])
def pintasF(b): x = baru('luar'); [shutil.move(str(f), x) for f in list((b / 'assets/foto').iterdir())]; (b / 'assets/foto').rmdir(); (b / 'assets/foto').symlink_to(x, target_is_directory=True)
tolak('Pintasan folder foto ke luar', ubah=pintasF, kata=['ke luar folder'])
def pintasV(b): x = baru('luar') / 'v.js'; shutil.move(str(b / 'villa.js'), x); (b / 'villa.js').symlink_to(x)
tolak('Pintasan villa.js', ubah=pintasV, kata=['pintasan'])
def tukar():
    b = bahan(baru('b'), 'A'); x = baru('luar') / 'r.jpg'; foto(x, (9, 9, 9)); t = baru(); o = gen(b, '--paket', 'complete', '--tujuan', t, pra=pra(f"const a=fs.mkdirSync;let s=0;fs.mkdirSync=(f,...y)=>{{if(!s&&String(f).includes('.sementara')){{s=1;const p={json.dumps(str(b / 'assets/foto/a-taman.jpg'))};fs.unlinkSync(p);fs.symlinkSync({json.dumps(str(x))},p)}}return a(f,...y)}};")); return o.returncode == 1 and 'ke luar folder' in o.stderr and kosong(t)
cek('Foto ditukar pintasan setelah diperiksa: tetap ditolak', tukar)
lain('Tempat hasil di dalam proyek', b0, '--paket', 'complete', '--tujuan', P / 'dokumen', kode=1, kata=['di dalam proyek'])
def pintasT(): t = baru() / 'j'; t.symlink_to(P / 'dokumen', target_is_directory=True); o = gen(b0, '--paket', 'complete', '--tujuan', t); return o.returncode == 1 and 'di dalam proyek' in o.stderr
cek('Pintasan tempat hasil ke dalam proyek', pintasT)
lain('Tempat hasil di dalam bahan', b0, '--paket', 'complete', '--tujuan', b0 / 'assets', kode=1, kata=['folder bahan']); lain('Tempat hasil di dalam folder klien lain', b0, '--paket', 'complete', '--tujuan', H['B', 'complete'] / 'web', kode=1, kata=['klien lain'])
for n in ('../keluar', 'a/b', 'a\\b', 'CON', 'con', 'klien uji', 'klien.', '-x', 'klien-'): lain(f'Nama folder "{n}" ditolak', b0, '--paket', 'complete', '--tujuan', OUT, '--folder', n, kode=2, kata=['tidak bisa dipakai'])
cek('Semua percobaan di atas tidak mengubah enam instalasi', lambda: len(list(OUT.iterdir())) == 6 and all(qc(f).returncode == 0 for f in H.values()))

print('--- Mandiri dari proyek induk')
S = {k: sidik(f) for k, f in H.items()}; ST = sidik(P / 'template')
(H['A', 'complete'] / 'web/villa.js').write_text('diubah'); cek('Mengubah hasil klien A tidak mengubah template atau klien B', lambda: sidik(P / 'template') == ST and all(sidik(H['B', p]) == S['B', p] for p in PAKET)); shutil.rmtree(H['A', 'complete']); gen(BH['A', 'complete'], '--paket', 'complete', '--tujuan', OUT, '--folder', 'klien-a-complete'); S = {k: sidik(f) for k, f in H.items()}
f = P / 'template/index.html'; lama = f.read_text(encoding='utf-8'); f.write_text(lama.replace('Rooms', 'RuangUbahan'), encoding='utf-8'); cek('Mengubah template tidak mengubah instalasi yang sudah dibuat', lambda: all(sidik(f) == S[k] for k, f in H.items())); f.write_text(lama, encoding='utf-8')
P.rename(tmp / 'proyek-dipindah')
cek('Seluruh folder proyek dipindah', lambda: not P.exists())
class Srv(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def buka(k, h='', js=True, lewat='http', bahasa='id-ID'):
        if lewat == 'http': s = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Srv, directory=str(H[k] / 'web'))); threading.Thread(target=s.serve_forever, daemon=True).start(); u = f'http://127.0.0.1:{s.server_port}/'
        else: u = (H[k] / 'web/index.html').as_uri()
        c = b.new_context(viewport={'width': 390, 'height': 844}, locale=bahasa, java_script_enabled=js); g = c.new_page(); g.set_default_timeout(4000); g.er = []; g.buruk = []; g.wa = []; g.on('pageerror', lambda e: g.er.append(str(e))); g.on('response', lambda r: g.buruk.append(r.url) if r.status >= 400 and 'favicon.ico' not in r.url else None); c.route('https://**', lambda r: r.abort()); c.on('request', lambda q: g.wa.append(q.url) if 'wa.me' in q.url else None); g.goto(u + h); g.wait_for_timeout(200); return g
    for (k, pk), fo in H.items():
        web, tamu = pk != 'guest_directory_only', pk != 'website_only'; W, T = f'Webk{k}', f'Tamuk{k}'
        for lewat in ('http', 'file'):
            cek(f'{k} {pk}: tetap jalan tanpa folder proyek, lewat {lewat}', lambda: (lambda g: not g.er and not g.buruk and g.is_visible('#web') == web and g.is_visible('#hub') == (not web) and g.locator('#gagal').count() == 0 and g.evaluate("[...document.images].filter(x=>x.loading!=='lazy'&&!x.naturalWidth).length") == 0)(buka((k, pk), lewat=lewat)))
        cek(f'{k} {pk}: menu dan alamat produk lain tidak bisa dibuka', lambda: (lambda g: (tamu or (g.locator('a:visible[href="#guest"]').count() == 0 and all(not buka((k, pk), h).is_visible('#tamu') for h in ('#guest', '#menu', '#kamar-2')))) and (web or (g.locator('nav a:visible').count() == 1 and all(not buka((k, pk), h).is_visible('#web') for h in ('#rooms', '#book', '#home')))))(buka((k, pk))))
        cek(f'{k} {pk}: tanpa JavaScript, produk lain tetap tertutup', lambda: (lambda g: g.is_visible('#web') == web and g.is_visible('#tamu') == (not web))(buka((k, pk), js=False)))
        def tetap():
            g = buka((k, pk), bahasa='en-US' if k == 'A' else 'id-ID'); q = "[...document.head.querySelectorAll('meta,link[rel=icon],link[rel=canonical]')].map(x=>x.outerHTML).join()"; a = g.evaluate(q); g.click('#bhs'); g.wait_for_timeout(80); mentah = buka((k, pk), js=False).content(); m = re.findall(r'<meta (?:name="description"|property)[^>]*>', mentah); return g.evaluate(q) == a and all(x in a for x in m) and len(m) >= 8
        cek(f'{k} {pk}: JavaScript tidak mengubah metadata saat dibuka dan ganti bahasa', tetap)
    def pesanWeb(): g = buka(('B', 'website_only')); g.fill('#masuk', '2027-02-01'); g.fill('#keluar', '2027-02-03'); g.click('#f .b'); g.wait_for_timeout(250); return g.wa[0].startswith('https://wa.me/6285700000003?')
    def pesanTamu(): g = buka(('B', 'guest_directory_only'), '#kamar-3'); g.click('#hub a[href="#help"]'); g.click('#mnt button >> nth=0'); g.wait_for_timeout(250); return g.wa[0].startswith('https://wa.me/6287800000004?')
    cek('Pesan web klien B menuju nomor klien B', pesanWeb); cek('Pesan kamar klien B menuju resepsionis klien B', pesanTamu)
    cek('Foto miring tampil tegak di browser', lambda: (lambda g: g.evaluate("(async()=>{const i=new Image;i.src='assets/foto/a-depan.jpg';await i.decode();return i.naturalHeight>i.naturalWidth})()"))(buka(('A', 'website_only')))); b.close()
cek('Dibuka dan dipakai tidak mengubah berkas instalasi', lambda: all(sidik(f) == S[k] for k, f in H.items()))
shutil.rmtree(tmp, ignore_errors=True); g = hasil.count('GAGAL'); print(f"\nJumlah {len(hasil)} | LULUS {hasil.count('LULUS')} | GAGAL {g} | DILEWATI {hasil.count('DILEWATI')}"); sys.exit(1 if g else 0)
