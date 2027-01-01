"""Tes aplikasi halaman isian. Jalankan dari folder proyek:  py -3 skrip/tes/aplikasi.py
Perlu: Node.js, Python, playwright, Google Chrome."""
import atexit, http.cookiejar, json, os, shutil, subprocess, sys, tempfile, threading, urllib.error, urllib.request
from pathlib import Path
R = Path(__file__).resolve().parents[2]
hasil = []
def cek(nama, fn):
    try: ok, ket = fn(), ''
    except Exception as e: ok, ket = False, (str(e).splitlines() or [type(e).__name__])[0][:110]
    st = 'LULUS' if ok else 'GAGAL'; hasil.append(st); print(f'{st:9}{nama} {ket}')
SANDI = 'sandi-uji-panjang'
jalan = []
def server(data, akar=R, **lebih):
    env = {**os.environ, 'SANDI': SANDI, 'DATA': str(data), 'PORT': '0', 'CF_AKUN': '', 'CF_TOKEN': '', **lebih}
    p = subprocess.Popen(['node', str(akar / 'aplikasi/server.mjs')], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8')
    p.args_env = str(data); jalan.append(p); baris = p.stdout.readline()
    if 'http://' not in baris: raise RuntimeError(baris.strip() or 'server tidak jalan')
    threading.Thread(target=lambda: [None for _ in p.stdout], daemon=True).start()   # catatan server harus dibaca, kalau tidak servernya tertahan
    return 'http://127.0.0.1:' + baris.strip().rsplit(':', 1)[1]
atexit.register(lambda: [p.kill() for p in jalan])
# Di HP: tiga tab, dan satu bagian isian memenuhi layar. Tab tersembunyi selagi satu bagian terbuka.
def tab(g, nama):
    if g.locator('body[data-bagian]').count(): g.click('#kembali')
    g.click(f'#tab-{nama}')
def bagian(g, i):
    if g.locator(f'body[data-bagian="{i}"]').count(): return
    tab(g, 'isi'); g.click(f'#b-{i} > summary')
class Tanpa(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None
class Klien:
    def __init__(self, alamat):
        self.a = alamat; self.kue = http.cookiejar.CookieJar()
        self.o = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.kue), Tanpa)
    def __call__(self, cara, jalur, isi=None, kepala=None):
        h = dict(kepala or {})
        if isi is not None and not isinstance(isi, bytes): isi = json.dumps(isi).encode(); h.setdefault('content-type', 'application/json')
        try:
            with self.o.open(urllib.request.Request(self.a + jalur, data=isi, method=cara, headers=h), timeout=30) as r: return r.status, r.read(), r.headers
        except urllib.error.HTTPError as e: return e.code, e.read(), e.headers
    def json(self, *a, **k):
        s, b, _ = self(*a, **k); return s, json.loads(b or b'null')
    def masuk(self, sandi=SANDI): return self('POST', '/masuk', {'sandi': sandi})[0]

tmp = Path(tempfile.mkdtemp()); data = tmp / 'data'; data.mkdir()
# ---------- kata sandi ----------
def tanpa_sandi(s):
    try: server(data, SANDI=s); return False
    except RuntimeError as e: return 'SANDI' in str(e)
cek('server tidak mau jalan tanpa kata sandi', lambda: tanpa_sandi(''))
cek('server tidak mau jalan bila kata sandi terlalu pendek', lambda: tanpa_sandi('pendek'))
alamat = server(data); luar = Klien(alamat); k = Klien(alamat)
cek('tanpa masuk, data ditolak', lambda: all(luar(c, j)[0] == 401 for c, j in (('GET', '/api/penginapan'), ('POST', '/api/penginapan'), ('GET', '/api/villa-mawar'), ('PUT', '/api/villa-mawar'), ('GET', '/foto/villa-mawar/a.jpg'), ('GET', '/contoh/villa-mawar/'))))
cek('tanpa masuk, halaman utama menampilkan formulir sandi', lambda: (lambda s, b, h: s == 200 and b'type="password"' in b)(*luar('GET', '/')))
cek('sandi benar diterima, kue aman', lambda: (lambda s, b, h: s == 204 and 'HttpOnly' in h['set-cookie'] and 'SameSite=Strict' in h['set-cookie'])(*k('POST', '/masuk', {'sandi': SANDI})))
# ---------- penyimpanan ----------
cek('penginapan baru dibuat', lambda: k.json('POST', '/api/penginapan', {'nama': 'Villa Mawar'}) == (201, {'slug': 'villa-mawar'}))
cek('nama sama mendapat folder berbeda', lambda: k.json('POST', '/api/penginapan', {'nama': 'Villa MAWAR'}) == (201, {'slug': 'villa-mawar-2'}))
cek('nama kosong ditolak', lambda: k('POST', '/api/penginapan', {'nama': '  '})[0] == 400)
cek('nama tanpa huruf latin tetap dapat folder', lambda: k.json('POST', '/api/penginapan', {'nama': '***'}) == (201, {'slug': 'penginapan'}))
cek('penginapan baru sudah berisi permintaan umum dua bahasa', lambda: (lambda v: [x['id'] for x in v['minta']][:3] == ['Handuk bersih', 'Bersihkan kamar', 'Air minum'] and all(x['en'] for x in v['minta']))(k.json('GET', '/api/villa-mawar')[1]))
def simpan():
    v = k.json('GET', '/api/villa-mawar')[1]; v['waResepsionis'] = '081200000000'
    return k('PUT', '/api/villa-mawar', v)[0] == 200 and k.json('GET', '/api/villa-mawar')[1]['waResepsionis'] == '081200000000'
cek('isian tersimpan', simpan)
cek('isian yang bukan objek ditolak, data lama utuh', lambda: k('PUT', '/api/villa-mawar', [1])[0] == 400 and k.json('GET', '/api/villa-mawar')[1]['nama'] == 'Villa Mawar')
cek('isian bukan JSON ditolak', lambda: k('PUT', '/api/villa-mawar', b'{rusak', {'content-type': 'application/json'})[0] == 400)
def sisa():
    (data / 'villa-mawar' / 'isian.json.tmp').write_text('{rusak', encoding='utf-8')
    return k.json('GET', '/api/villa-mawar')[1]['nama'] == 'Villa Mawar' and simpan()
cek('sisa berkas sementara tidak merusak data', sisa)
cek('alamat yang keluar folder ditolak', lambda: all(k('GET', j)[0] in (400, 404) for j in ('/api/..', '/api/%2e%2e', '/api/..%2f..', '/foto/villa-mawar/..%2fisian.json', '/foto/villa-mawar/%2e%2e')))
cek('penginapan yang tidak ada: 404', lambda: k('GET', '/api/tidak-ada')[0] == 404 and k('PUT', '/api/tidak-ada', {'nama': 'x'})[0] == 404)
cek('kiriman dari situs lain ditolak', lambda: k('POST', '/api/penginapan', {'nama': 'Jahat'}, {'origin': 'http://situs-lain.example'})[0] == 403 and k('POST', '/api/penginapan', b'nama=x', {'content-type': 'application/x-www-form-urlencoded'})[0] in (400, 415))
cek('penolakan kiriman besar tetap sampai sebagai pesan', lambda: all(k('POST', '/api/penginapan', b'x' * 900_000, {'content-type': 'text/plain'})[0] == 415 for _ in range(5)))
cek('kiriman terlalu besar ditolak', lambda: k('PUT', '/api/villa-mawar', b'x' * 2_000_000, {'content-type': 'application/json'})[0] == 413)
cek('daftar memuat nama', lambda: ('villa-mawar', 'Villa Mawar') in [(x['slug'], x['nama']) for x in k.json('GET', '/api/penginapan')[1]])
cek('keluar menutup sesi', lambda: k('POST', '/keluar')[0] == 204 and k('GET', '/api/penginapan')[0] == 401)
def tahan():
    x = Klien(server(tmp / 'data2'))
    return [x.masuk('salah-sekali') for _ in range(5)] == [401] * 5 and x.masuk() == 429
cek('lima kali salah sandi: ditahan dulu', tahan)

# ---------- halaman isian dan foto ----------
import cv2, numpy
from playwright.sync_api import sync_playwright
def jpg(w, h, gps=False):
    b = cv2.imencode('.jpg', numpy.full((h, w, 3), 120, numpy.uint8))[1].tobytes()
    if not gps: return b
    t = b'Exif\0\0' + bytes.fromhex('4d4d002a00000008' '0001' '8825' '0004' '00000001' '0000001a' '00000000' '0000' '00000000')
    return b[:2] + b'\xff\xe1' + (len(t) + 2).to_bytes(2, 'big') + t + b[2:]
k = Klien(alamat); k.masuk()
def unggah(isi, jenis='image/jpeg', slug='villa-mawar'): return k('POST', f'/api/{slug}/foto', isi, {'content-type': jenis})
def bersih():
    s, b, _ = unggah(jpg(40, 30, True)); u = json.loads(b)['alamat']; f = (data / 'villa-mawar' / u).read_bytes()
    return s == 201 and u.startswith('assets/foto/') and b'Exif' not in f and k('GET', '/foto/villa-mawar/' + u.split('/')[-1])[1] == f
cek('foto disimpan tanpa data lokasi dan bisa dilihat', bersih)
cek('berkas bukan foto ditolak', lambda: unggah(b'bukan foto')[0] == 400 and unggah(jpg(4, 4), 'image/png')[0] == 415)
cek('foto terlalu besar ditolak', lambda: unggah(b'\xff\xd8' + b'0' * 3_200_000)[0] == 413)
foto = tmp / 'besar.jpg'; foto.write_bytes(jpg(4000, 3000, True)); palsu = tmp / 'catatan.jpg'; palsu.write_text('ini bukan foto', encoding='utf-8')
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); g = b.new_context(viewport={'width': 375, 'height': 800}).new_page(); g.set_default_timeout(5000); er = []; g.on('pageerror', lambda e: er.append(str(e)))
    g.goto(alamat); g.fill('#s', SANDI); g.click('form button'); g.wait_for_selector('#baru')
    def buat():
        g.fill('#baru', 'Losmen Uji'); g.click('#tambah'); g.wait_for_selector('[data-k="nama"]')
        return g.input_value('[data-k="nama"]') == 'Losmen Uji'
    cek('tambah penginapan lewat halaman', buat)
    def isi():
        g.fill('[data-k="waResepsionis"]', '081200000000')
        bagian(g, 'menu'); g.click('[data-tambah="menu"]'); g.fill('[data-k="menu.0.kelompok.id"]', 'Makanan'); g.click('[data-tambah="menu.0.isi"]'); g.fill('[data-k="menu.0.isi.0.n.id"]', 'Nasi goreng'); g.fill('[data-k="menu.0.isi.0.harga"]', '30000')
        bagian(g, 'kamar'); g.click('[data-tambah="kamar"]'); g.fill('[data-k="kamar.0"]', '3')
        g.click('#simpan'); g.wait_for_selector('#status:has-text("Tersimpan")'); g.reload(); g.wait_for_selector('[data-k="nama"]', state='attached')
        return (g.input_value('[data-k="waResepsionis"]'), g.input_value('[data-k="menu.0.isi.0.n.id"]'), g.input_value('[data-k="menu.0.isi.0.harga"]'), g.input_value('[data-k="kamar.0"]')) == ('081200000000', 'Nasi goreng', '30000', '3') and k.json('GET', '/api/losmen-uji')[1]['menu'][0]['isi'][0]['harga'] == 30000
    cek('isian bertahan setelah halaman dimuat ulang', isi)
    def kecil():
        bagian(g, 'menu'); g.evaluate('document.querySelectorAll("#b-menu details").forEach(d=>d.open=true)'); g.set_input_files('[data-foto="menu.0.isi.0.foto"]', str(foto)); g.wait_for_selector('#b-menu img')
        g.click('#simpan'); g.wait_for_selector('#status:has-text("Tersimpan")')
        f = (data / 'losmen-uji' / k.json('GET', '/api/losmen-uji')[1]['menu'][0]['isi'][0]['foto']).read_bytes()
        return max(cv2.imdecode(numpy.frombuffer(f, numpy.uint8), 1).shape[:2]) == 1600 and b'Exif' not in f
    cek('foto besar dari HP diperkecil ke 1600 dan bersih', kecil)
    cek('berkas rusak diberi pesan yang jelas', lambda: (bagian(g, 'dasar'), g.set_input_files('[data-foto="sampul"]', str(palsu)), g.wait_for_selector('#status:has-text("bukan foto")'), True)[2])
    cek('tidak bergeser ke samping di HP', lambda: (tab(g, 'isi'), g.evaluate('document.querySelectorAll("details").forEach(d=>d.open=true)'), g.evaluate('document.documentElement.scrollWidth') <= 375)[2])
    cek('tombol Lihat contoh menunjukkan yang kurang', lambda: (tab(g, 'lihat'), g.click('#lihat'), g.wait_for_selector('#galat', timeout=60000), 'Centang' in g.inner_text('#galat'), bagian(g, 'dasar'), g.check('[data-k="fotoAsli"]'), tab(g, 'lihat'), g.click('#lihat'), g.wait_for_selector('#galat li:has-text("Telepon resepsionis")', timeout=60000), True)[-1])
    cek('tombol Lihat contoh memberi link bila lengkap', lambda: (bagian(g, 'dasar'), g.fill('[data-k="telResepsionis"]', '081298760002'), g.fill('[data-k="waResepsionis"]', '081298760001'), tab(g, 'lihat'), g.click('#lihat'), g.wait_for_selector('#buka', timeout=60000), g.get_attribute('#buka', 'href') == '/contoh/losmen-uji/')[-1])
    cek('tidak ada kesalahan JavaScript', lambda: not er)
    g.screenshot(path=os.environ.get('FOTO_LAYAR') or str(tmp / 'isian.png'), full_page=False)
    b.close()

# ---------- terjemahan ----------
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
kiriman = []; keadaan = {'status': 200}
class Tiruan(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        isi = json.loads(self.rfile.read(int(self.headers['content-length']))); kiriman.append((self.path, self.headers['authorization'], isi))
        jawab = json.dumps({'success': True, 'result': {'translated_text': 'EN ' + isi['text']}}).encode()
        self.send_response(keadaan['status']); self.send_header('content-type', 'application/json'); self.send_header('content-length', str(len(jawab))); self.end_headers(); self.wfile.write(jawab)
srv = ThreadingHTTPServer(('127.0.0.1', 0), Tiruan); threading.Thread(target=srv.serve_forever, daemon=True).start(); CF = f'http://127.0.0.1:{srv.server_port}'
def mulai(nama, **env):
    x = Klien(server(tmp / nama, **env)); x.masuk(); x('POST', '/api/penginapan', {'nama': 'Villa Terjemah'}); return x
def put(x, ubah):
    v = x.json('GET', '/api/villa-terjemah')[1]; ubah(v); return x.json('PUT', '/api/villa-terjemah', v)
def aturan(teks): return lambda v: v.update(aturan=[{'id': teks, 'en': '', 'otomatis': False}])
t = mulai('t1', CF_URL=CF, CF_AKUN='akun-uji', CF_TOKEN='kunci-uji')
def pertama():
    def u(v): aturan('Dilarang merokok')(v); v['waResepsionis'] = '081200000000'; v['wisata'] = [{'n': 'Pantai Uji', 'harga': 5, 'i': {'id': '', 'en': '', 'otomatis': False}}]
    kiriman.clear(); s, r = put(t, u)
    teks = [x[2]['text'] for x in kiriman]
    return (s == 200 and r['isian']['aturan'][0]['en'] == 'EN Dilarang merokok' and r['peringatan'] == '' and teks == ['Dilarang merokok']
            and kiriman[0][0] == '/accounts/akun-uji/ai/run/@cf/meta/m2m100-1.2b' and kiriman[0][1] == 'Bearer kunci-uji' and kiriman[0][2]['source_lang'] == 'id' and kiriman[0][2]['target_lang'] == 'en'
            and t.json('GET', '/api/villa-terjemah')[1]['aturan'][0]['en'] == 'EN Dilarang merokok')
cek('teks Indonesia diterjemahkan dan disimpan, nomor dan nama tidak dikirim', pertama)
cek('yang tidak berubah tidak dikirim lagi', lambda: (kiriman.clear(), put(t, lambda v: None), kiriman == [])[2])
cek('teks Indonesia berubah diterjemahkan ulang', lambda: put(t, lambda v: v['aturan'][0].update(id='Jam tenang'))[1]['isian']['aturan'][0]['en'] == 'EN Jam tenang')
cek('permintaan bawaan yang diganti ikut diterjemahkan', lambda: put(t, lambda v: v['minta'][0].update(id='Selimut'))[1]['isian']['minta'][0]['en'] == 'EN Selimut')
def tangan():
    put(t, lambda v: v['aturan'][0].update(en='Quiet, please', otomatis=False)); kiriman.clear()
    r = put(t, lambda v: v['aturan'][0].update(id='Jam tenang malam'))[1]
    return r['isian']['aturan'][0]['en'] == 'Quiet, please' and kiriman == []
cek('bahasa Inggris yang diperbaiki tangan tidak ditimpa', tangan)
def gagal_jalan(x, ubah=aturan('Matikan AC')):
    s, r = put(x, ubah); a = r['isian']['aturan'][0]
    return s == 200 and a['en'] == '' and 'Inggris' in r['peringatan'] and x.json('GET', '/api/villa-terjemah')[1]['aturan'][0]['id'] == 'Matikan AC'
cek('tanpa kunci: tersimpan dan diberi tahu', lambda: gagal_jalan(mulai('t2', CF_URL=CF)))
cek('kunci ditolak: tersimpan dan diberi tahu', lambda: (keadaan.update(status=401), gagal_jalan(mulai('t3', CF_URL=CF, CF_AKUN='a', CF_TOKEN='salah')), keadaan.update(status=200))[1])
cek('internet mati: tersimpan dan diberi tahu', lambda: gagal_jalan(mulai('t4', CF_URL='http://127.0.0.1:1', CF_AKUN='a', CF_TOKEN='k')))
def basi():
    keadaan['status'] = 500; r = put(t, lambda v: v['minta'][0].update(id='Bantal'))[1]; keadaan['status'] = 200
    return r['isian']['minta'][0]['en'] == ''
cek('gagal setelah teks berubah: terjemahan lama tidak dipakai', basi)
srv.shutdown()

# ---------- lihat contoh ----------
c = mulai('t5')
def lengkap(v):
    v.update(waResepsionis='081298760001', telResepsionis='081298760002', fotoAsli=True, kamar=['3', 'KAMARRAHASIA'], wifi={'nama': 'WIFIRAHASIA', 'sandi': 'SANDIRAHASIA'},
             menu=[{'kelompok': {'id': 'Makanan', 'en': 'Food'}, 'isi': [{'n': {'id': 'Nasi goreng', 'en': 'Fried rice'}, 'i': {'id': 'Berisi telur', 'en': 'Contains egg'}, 'harga': 30000, 'foto': foto_c}, {'n': {'id': '', 'en': ''}, 'i': {'id': '', 'en': ''}, 'harga': '', 'foto': ''}]}],
             wisata=[], transportasi=[], caraPakai=[{'q': {'id': '', 'en': ''}, 'a': {'id': '', 'en': ''}, 'foto': ''}])
c_foto = c.json('POST', '/api/villa-terjemah/foto', jpg(800, 600), {'content-type': 'image/jpeg'}); foto_c = c_foto[1]['alamat']
def bikin(ubah=lambda v: None):
    v = c.json('GET', '/api/villa-terjemah')[1]; lengkap(v); ubah(v); c('PUT', '/api/villa-terjemah', v); return c.json('POST', '/api/villa-terjemah/contoh', {})[1]
def jadi():
    r = bikin(); web = tmp / 't5' / 'villa-terjemah' / 'contoh' / 'web'; isi = (web / 'villa.js').read_text(encoding='utf-8') + (web / 'index.html').read_text(encoding='utf-8')
    return r['berhasil'] and 'Nasi goreng' in isi and 'Fried rice' in isi and foto_c in isi and not any(x in isi for x in ('RAHASIA',)) and c('GET', '/contoh/villa-terjemah/')[0] == 200 and c('GET', '/contoh/villa-terjemah/' + foto_c)[0] == 200
cek('contoh dibuat: menu dua bahasa dan foto, tanpa kamar dan WiFi', jadi)
def dibuka():
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome'); x = b.new_context(viewport={'width': 375, 'height': 800}, locale='id-ID'); x.add_cookies([{'name': k_.name, 'value': k_.value, 'url': c.a} for k_ in c.kue]); g = x.new_page(); g.set_default_timeout(5000); er = []; g.on('pageerror', lambda e: er.append(str(e))); g.route('https://**', lambda r: r.abort())
        wa = []; g.on('request', lambda q: wa.append(q.url) if q.url.startswith('https://wa.me/') else None)
        g.goto(c.a + '/contoh/villa-terjemah/#kamar-3'); ok = g.input_value('#nokamar') == '3'; g.click('#hub a[href="#help"]'); g.click('#mnt button >> nth=0')
        g.wait_for_timeout(500); ok = ok and not er and len(wa) == 1 and wa[0].startswith('https://wa.me/6281298760001?') and 'Kamar%3A%203' in wa[0]
        g.goto(c.a + '/contoh/villa-terjemah/#menu'); ok = ok and g.locator('#mn li').count() == 1 and g.locator('#mn li img').evaluate('i => i.complete && i.naturalWidth > 0'); b.close(); return ok
cek('contoh terbuka di HP dengan nomor kamar dari alamat', dibuka)
def gagal_tetap():
    lama = c('GET', '/contoh/villa-terjemah/villa.js')[1]; r = bikin(lambda v: v.update(telResepsionis=''))
    return not r['berhasil'] and any('Telepon resepsionis' in x for x in r['pesan']) and c('GET', '/contoh/villa-terjemah/villa.js')[1] == lama
cek('isian kurang: pesan jelas, contoh lama tetap ada', gagal_tetap)
cek('foto tanpa pernyataan asli ditahan dengan pesan biasa', lambda: (lambda r: not r['berhasil'] and 'Centang' in r['pesan'][0])(bikin(lambda v: v.update(fotoAsli=False))))
cek('tidak ada folder kerja yang tertinggal', lambda: sorted(x.name for x in (tmp / 't5' / 'villa-terjemah').iterdir()) == ['assets', 'contoh', 'isian.json'])
cek('berkas di luar contoh tidak bisa diambil', lambda: all(c('GET', j)[0] in (400, 404) for j in ('/contoh/villa-terjemah/%2e%2e/isian.json', '/contoh/villa-terjemah/..%5cisian.json', '/contoh/villa-terjemah/manifest.json')))

# ---------- temuan pemeriksaan akhir ----------
kosong = {'id': '', 'en': ''}
def pesan_bersih():
    c('POST', '/api/penginapan', {'nama': 'Villa Baru'}); r = c.json('POST', '/api/villa-baru/contoh', {})[1]; t = '\n'.join(r['pesan'])
    return not r['berhasil'] and 'Telepon resepsionis' in t and not any(x in t for x in ('metadata', 'tema', 'fasilitas', 'waResepsionis', 'whatsapp', 'jadi tidak tampil'))
cek('penginapan baru: hanya yang wajib, tanpa istilah teknis', pesan_bersih)
def setengah():
    r = bikin(lambda v: v.update(darurat=v['darurat'] + [{'j': dict(kosong), 'n': '0361000000'}],
        menu=[{'kelompok': {'id': 'Makanan', 'en': ''}, 'isi': [{'n': dict(kosong), 'i': dict(kosong), 'harga': '', 'foto': ''}, {'n': dict(kosong), 'i': dict(kosong), 'harga': 25000, 'foto': ''}]}],
        wisata=[{'n': '', 'i': dict(kosong), 'menit': '', 'foto': ''}, {'n': 'Pantai', 'i': dict(kosong), 'menit': 5, 'foto': ''}],
        penting=v['penting'] + [{'j': {'id': 'Parkir', 'en': ''}, 'i': dict(kosong)}]))
    t = '\n'.join(r['pesan'])
    return not r['berhasil'] and all(x in t for x in ('Nomor darurat baris 5', 'Menu kelompok 1, baris 2', 'Tempat wisata baris 2', 'Info menginap baris 5')) and 'baris 1:' not in t
cek('baris terisi setengah disebut dengan nomor di layar', setengah)
def harga_kecil():
    r = bikin(lambda v: (v['menu'][0]['isi'][0].update(harga=30), v.update(darurat=v['darurat'][:4], penting=v['penting'][:4])))
    return r['berhasil'] and any('Nasi goreng' in x and 'Rp30' in x for x in r['pesan'])
cek('harga yang terlalu kecil diperingatkan', harga_kecil)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def halaman(x, slug):
        ctx = b.new_context(viewport={'width': 375, 'height': 800}); g = ctx.new_page(); g.set_default_timeout(8000)
        g.goto(x.a); g.fill('#s', SANDI); g.click('form button'); g.wait_for_selector('#baru'); g.click(f'#daftar button >> text={slug}'); g.wait_for_selector('[data-k="nama"]', state='attached')
        g.evaluate('document.querySelectorAll("details").forEach(d=>d.open=true)'); return ctx, g
    c('POST', '/api/penginapan', {'nama': 'Villa Halaman'})
    ctx, g = halaman(c, 'Villa Halaman')
    def harga():
        g.click('[data-tambah="menu"]'); g.fill('[data-k="menu.0.kelompok.id"]', 'Minuman'); g.click('[data-tambah="menu.0.isi"]'); g.fill('[data-k="menu.0.isi.0.n.id"]', 'Kopi'); g.fill('[data-k="menu.0.isi.0.harga"]', '30.000')
        g.click('#simpan'); g.wait_for_selector('#status:has-text("Tersimpan")'); return c.json('GET', '/api/villa-halaman')[1]['menu'][0]['isi'][0]['harga'] == 30000
    cek('harga "30.000" disimpan sebagai 30000', harga)
    def saat_unggah():
        g.evaluate("const asli = fetch; window.fetch = (u, a) => String(u).endsWith('/foto') ? new Promise(r => setTimeout(r, 1200)).then(() => asli(u, a)) : asli(u, a)")
        g.set_input_files('[data-foto="sampul"]', str(foto)); g.click('#simpan'); g.wait_for_selector('#status:has-text("Tersimpan")', timeout=15000)
        return c.json('GET', '/api/villa-halaman')[1]['sampul'].startswith('assets/foto/')
    cek('Simpan saat foto masih diunggah: foto tetap tersimpan', saat_unggah)
    def sesi():
        g.fill('[data-k="waResepsionis"]', '081211112222'); ctx.clear_cookies(); g.click('#simpan'); g.wait_for_selector('#status:has-text("Sesi habis")', timeout=4000)
        return g.input_value('[data-k="waResepsionis"]') == '081211112222'
    cek('sesi habis: isian tidak hilang', sesi)
    def jenis_menu():
        g.click('text=Tambah daftar minuman'); i = g.evaluate('document.querySelectorAll(\'[data-k$=".kelompok.id"]\').length') - 1
        g.click(f'[data-tambah="menu.{i}.isi"]'); label = g.locator(f'label:has([data-k="menu.{i}.isi.0.n.id"])').inner_text()
        return g.input_value(f'[data-k="menu.{i}.kelompok.id"]') == 'Minuman' and 'Nama minuman' in label
    cek('daftar minuman: isiannya bertuliskan minuman', jenis_menu)
    def cepat():
        g.click('text=+ Dilarang merokok di dalam kamar'); return g.input_value('[data-k="aturan.0.id"]') == 'Dilarang merokok di dalam kamar' and g.locator('text=+ Dilarang merokok di dalam kamar').count() == 0
    cek('pilihan cepat menambah aturan sekali klik', cepat)
    cek('contoh isian sesuai judul barisnya', lambda: 'sarapan' in g.get_attribute('[data-k="penting.1.i.id"]', 'placeholder').lower() and '12.00' in g.get_attribute('[data-k="penting.0.i.id"]', 'placeholder'))
    cek('judul bagian menunjukkan jumlah isian', lambda: '1 baris' in g.inner_text('#b-aturan > summary'))
    cek('tombol foto berbahasa Indonesia', lambda: g.locator('.foto >> text=Pilih foto').count() >= 1)
    ctx.close()
    t5 = mulai('t7', CF_URL=CF)
    ctx, g = halaman(t5, 'Villa Terjemah')
    def tetap_diberi_tahu():
        g.click('[data-tambah="aturan"]'); g.fill('[data-k="aturan.0.id"]', 'Dilarang merokok'); g.fill('[data-k="waResepsionis"]', '081298760001'); g.fill('[data-k="telResepsionis"]', '081298760002')
        tab(g, 'lihat'); g.click('#lihat'); g.wait_for_selector('#buka', timeout=60000); return 'Kunci Cloudflare' in g.inner_text('#galat')
    cek('Lihat contoh tetap memberi tahu terjemahan belum dibuat', tetap_diberi_tahu)
    b.close()

# ---------- terbit ke Cloudflare (API tiruan) ----------
awan = {'status': {}, 'panggil': [], 'kiriman': b'', 'nomor': 0, 'tayang': {}, 'log': '', 'ada': [], 'nyala': {}}
class Awan(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def jawab(self, status, hasil_=None):
        b = json.dumps({'success': status < 300, 'errors': [] if status < 300 else [{'message': 'tolak'}], 'result': hasil_}).encode()
        self.send_response(status); self.send_header('content-type', 'application/json'); self.end_headers(); self.wfile.write(b)
    def urus(self):
        isi = self.rfile.read(int(self.headers.get('content-length') or 0)); j = self.path.split('?')[0].replace('/accounts/akun-uji/workers', ''); c = self.command
        awan['panggil'].append((c, j, isi, self.headers.get('authorization'))); awan['kiriman'] += isi
        for (cara, akhir), st in awan['status'].items():
            if c == cara and j.endswith(akhir): return self.jawab(st)
        if (c, j) == ('GET', '/subdomain'): return self.jawab(200, {'subdomain': 'akunuji'})
        if (c, j) == ('GET', '/scripts'): return self.jawab(200, [{'id': x} for x in ['sudah-ada', *awan['ada']]])
        if j.endswith('/assets-upload-session'): return self.jawab(200, {'jwt': 'UNGGAH', 'buckets': [[x['hash'] for x in json.loads(isi)['manifest'].values()]]})
        if j == '/assets/upload': return self.jawab(201, {'jwt': 'SELESAI'})
        if j.endswith('/subdomain'):
            nama = j.split('/')[2]
            if c == 'POST': awan['nyala'][nama] = json.loads(isi)['enabled']
            return self.jawab(200, {'enabled': awan['nyala'].get(nama, False)})
        if j.endswith('/deployments'):
            nama = j.split('/')[2]
            if c == 'POST': awan['tayang'][nama] = json.loads(isi)['versions'][0]['version_id']
            return self.jawab(200, {'deployments': [{'versions': [{'version_id': awan['tayang'].get(nama), 'percentage': 100}]}]})
        if c == 'PUT': awan['nomor'] += 1; awan['tayang'][j.split('/')[2]] = f"v{awan['nomor']}"; return self.jawab(200, {})
        if c == 'DELETE' and j.startswith('/scripts/'): return self.jawab(200)
        self.jawab(404)
    do_GET = do_POST = do_PUT = do_DELETE = urus
aw = ThreadingHTTPServer(('127.0.0.1', 0), Awan); threading.Thread(target=aw.serve_forever, daemon=True).start()
AWAN = dict(CF_URL=f'http://127.0.0.1:{aw.server_port}', CF_AKUN='akun-uji', CF_TOKEN='token-rahasia-uji')
def bahan(nama):
    f = tmp / 'terbit' / nama; w = f / 'contoh' / 'web'; (w / 'assets').mkdir(parents=True, exist_ok=True)
    (w / 'index.html').write_text('<!doctype html>halo ' + nama, encoding='utf-8'); (w / 'assets' / 'a.svg').write_text('<svg/>', encoding='utf-8')
    (f / 'isian.json').write_text('{"wifi":{"sandi":"sandi-wifi-karangan"}}', encoding='utf-8'); return f
def jalankan(kode, **env):
    r = subprocess.run(['node', '--input-type=module', '-e', f"import * as t from {json.dumps((R / 'aplikasi/terbit.mjs').as_uri())}; try {{ console.log(JSON.stringify(await (async () => {{ {kode} }})() ?? null)); }} catch (e) {{ console.log(JSON.stringify({{ galat: e.message }})); }}"], env={**os.environ, **AWAN, **env}, capture_output=True, text=True, encoding='utf-8', timeout=60)
    awan['log'] += r.stdout + r.stderr; return json.loads(r.stdout.strip().splitlines()[-1])
def terbit(f, slug, sidik='s1', **env): return jalankan(f"return t.terbitkan({json.dumps(str(f))}, {json.dumps(slug)}, {json.dumps(sidik)})", **env)
def status(f): return jalankan(f"return t.statusOnline({json.dumps(str(f))})")
def bersih(): awan.update(status={}, panggil=[], kiriman=b'')
def selaras(f, slug): return jalankan(f"return t.selaraskan({json.dumps(str(f))}, {json.dumps(slug)})")
def balikkan(f, slug): return jalankan(f"return t.kembalikan({json.dumps(str(f))}, {json.dumps(slug)})")
catat = lambda f: (f / 'online.json').read_text(encoding='utf-8') if (f / 'online.json').exists() else None
m = bahan('villa-mawar')
def pertama():
    bersih(); r = terbit(m, 'villa-mawar'); manifes = json.loads(next(i for c, j, i, _ in awan['panggil'] if j.endswith('/assets-upload-session')))['manifest']
    put = next(i for c, j, i, _ in awan['panggil'] if c == 'PUT')
    return r['alamat'] == 'https://villa-mawar.akunuji.workers.dev' and sorted(manifes) == ['/assets/a.svg', '/index.html'] and b'X-Robots-Tag: noindex' in put and b'Content-Security-Policy' in put and any(c == 'POST' and j == '/scripts/villa-mawar/subdomain' and json.loads(i)['enabled'] for c, j, i, _ in awan['panggil'])
cek('terbit: hanya isi folder web, dengan header dan noindex', pertama)
cek('terbit: unggah berkas memakai tiket dari Cloudflare, bukan token', lambda: next(a for c, j, i, a in awan['panggil'] if j == '/assets/upload') == 'Bearer UNGGAH')
cek('terbit: kata sandi WiFi tidak pernah dikirim', lambda: b'sandi-wifi' not in awan['kiriman'] and __import__('base64').b64encode(b'sandi-wifi-karangan') not in awan['kiriman'])
def bentrok():
    bersih(); f = bahan('sudah-ada'); r = terbit(f, 'sudah-ada')
    return 'sudah dipakai' in r['galat'] and not [1 for c, j, i, a in awan['panggil'] if c in ('PUT', 'POST')] and catat(f) is None
cek('terbit: nama Worker orang lain tidak ditimpa', bentrok)
def gagal_tengah():
    bersih(); lama = status(m); awan['status'] = {('PUT', '/scripts/villa-mawar'): 500}; r = terbit(m, 'villa-mawar', 's2'); bersih(); selaras(m, 'villa-mawar')
    return 'galat' in r and status(m) == lama
cek('terbit: unggahan gagal tidak mengubah catatan online', gagal_tengah)
def pertama_gagal():
    bersih(); f = bahan('villa-baru'); awan['status'] = {('PUT', '/scripts/villa-baru'): 400}; terbit(f, 'villa-baru'); a = status(f)
    bersih(); return a is None and terbit(f, 'villa-baru')['alamat'].startswith('https://villa-baru.')
cek('terbit: unggahan pertama yang gagal bisa dicoba lagi', pertama_gagal)
def setengah_jalan():
    bersih(); f = bahan('villa-putus'); awan['status'] = {('POST', '/scripts/villa-putus/subdomain'): 500}; a = terbit(f, 'villa-putus'); bersih(); return 'galat' in a and terbit(f, 'villa-putus')['alamat'].startswith('https://villa-putus.')
cek('terbit: gagal sesudah berkas terunggah juga bisa dicoba lagi', setengah_jalan)
def izin():
    bersih(); awan['status'] = {('POST', '/assets-upload-session'): 403}; return 'Workers Scripts' in terbit(m, 'villa-mawar')['galat']
cek('terbit: token kurang izin, pesannya menyebut izin', izin)
def tanpa_internet():
    return 'tidak bisa dihubungi' in terbit(m, 'villa-mawar', CF_URL='http://127.0.0.1:1')['galat'] and 'belum diisi' in terbit(m, 'villa-mawar', CF_TOKEN='')['galat']
cek('terbit: internet putus atau kunci kosong, pesannya jelas', tanpa_internet)
def balik():
    bersih(); a = status(m); terbit(m, 'villa-mawar', 's3'); b = status(m); jalankan(f"return t.kembalikan({json.dumps(str(m))}, 'villa-mawar')"); c = status(m)
    return not a['bisaKembali'] and b['bisaKembali'] and b['sidik'] == 's3' and c['sidik'] == 's1' and awan['tayang']['villa-mawar'] == 'v1' and not c['bisaKembali']
cek('terbit: versi sebelumnya bisa dikembalikan', balik)
def mati():
    bersih(); jalankan(f"return t.matikan({json.dumps(str(m))}, 'villa-mawar')"); a = status(m); kirim_ = json.loads(awan['panggil'][-1][2]); terbit(m, 'villa-mawar', 's4'); return kirim_['enabled'] is False and a['aktif'] is False and status(m)['aktif'] is True
cek('terbit: bisa dimatikan lalu dinyalakan lagi', mati)
cek('terbit: token tidak muncul di pesan atau catatan', lambda: 'token-rahasia-uji' not in awan['log'] and 'token-rahasia-uji' not in catat(m))

# ---------- temuan pemeriksaan tahap online ----------
def galat_server_pertama():
    bersih(); f = bahan('villa-502'); awan['status'] = {('PUT', '/scripts/villa-502'): 502}; a = terbit(f, 'villa-502'); bersih(); awan['ada'] = ['villa-502']
    r = terbit(f, 'villa-502'); awan['ada'] = []; return 'galat' in a and r.get('alamat', '').startswith('https://villa-502.')
cek('temuan: galat 502 tidak mengunci nama penginapan', galat_server_pertama)
def gagal_sesudah_tayang():
    bersih(); f = bahan('villa-telat'); terbit(f, 'villa-telat', 's1'); awan['status'] = {('POST', '/scripts/villa-telat/subdomain'): 500}; terbit(f, 'villa-telat', 's2'); bersih()
    selaras(f, 'villa-telat'); a = status(f); balikkan(f, 'villa-telat')
    return a['sidik'] == 's2' and a['aktif'] and status(f)['sidik'] == 's1'
cek('temuan: gagal sesudah berkas tayang, layar menunjukkan versi yang dilihat tamu', gagal_sesudah_tayang)
def pertama_setengah():
    bersih(); f = bahan('villa-separuh'); awan['status'] = {('GET', '/scripts/villa-separuh/deployments'): 500}; terbit(f, 'villa-separuh', 's1'); bersih()
    selaras(f, 'villa-separuh'); a = status(f); jalankan(f"return t.matikan({json.dumps(str(f))}, 'villa-separuh')")
    return a and a['aktif'] and a['sidik'] == 's1' and awan['nyala']['villa-separuh'] is False
cek('temuan: unggahan pertama yang setengah jadi tetap bisa dilihat dan dimatikan', pertama_setengah)
def tolak_dulu():
    bersih(); f = bahan('villa-tolak'); terbit(f, 'villa-tolak', 's1'); lama = status(f)
    awan['status'] = {('PUT', '/scripts/villa-tolak'): 500}; terbit(f, 'villa-tolak', 's2'); awan['status'] = {('GET', '/deployments'): 500}; selaras(f, 'villa-tolak'); a = status(f); bersih()
    return a['takPasti'] and 'takPasti' in a and not lama['takPasti']
cek('temuan: bila belum bisa dipastikan, ditandai belum pasti', tolak_dulu)
def urutan():
    bersih(); f = bahan('villa-urut'); n = 'villa-urut'
    terbit(f, n, 'baik'); terbit(f, n, 'buruk'); balikkan(f, n); terbit(f, n, 'ketiga'); balikkan(f, n); return status(f)['sidik'] == 'baik'
cek('temuan: versi yang sudah ditolak tidak muncul lagi saat dikembalikan', urutan)
def kembar():
    bersih(); f = bahan('villa-kembar'); n = 'villa-kembar'
    terbit(f, n, 'baik'); terbit(f, n, 'buruk'); terbit(f, n, 'buruk'); balikkan(f, n); return status(f)['sidik'] == 'baik'
cek('temuan: Online-kan tanpa perubahan tidak menambah versi', kembar)
def pesan_kunci():
    bersih(); awan['status'] = {('POST', '/assets-upload-session'): 401}; a = terbit(m, 'villa-mawar')['galat']; awan['status'] = {('GET', '/subdomain'): 404}; b_ = terbit(m, 'villa-mawar')['galat']; bersih()
    return 'Workers Scripts' in a and 'CF_AKUN' in b_ and 'workers.dev' in b_
cek('temuan: kunci ditolak dan akun salah, pesannya menyebut yang harus diperiksa', pesan_kunci)

# ---------- rute online ----------
bersih(); ko = Klien(server(tmp / 't8', **AWAN)); ko.masuk(); ko('POST', '/api/penginapan', {'nama': 'Villa Online'}); J = '/api/villa-online/online'; AL = 'https://villa-online.akunuji.workers.dev'
ubahan = lambda: [(c, j) for c, j, i, a in awan['panggil'] if c != 'GET']
def lengkapi(wa='081298760001'):
    v = ko.json('GET', '/api/villa-online')[1]; v.update(waResepsionis=wa, telResepsionis='081298760002'); ko('PUT', '/api/villa-online', v)
cek('online: tanpa masuk ditolak', lambda: (lambda x: x('GET', J)[0] == 401 and x('POST', J, {'setuju': AL})[0] == 401 and x('POST', J + '/matikan', {})[0] == 401)(Klien(ko.a)))
cek('online: belum pernah, alamat barunya disebut', lambda: (lambda r: r['status'] is None and r['alamatBaru'] == AL)(ko.json('GET', J)[1]))
def belum_lengkap():
    bersih(); r = ko.json('POST', J, {'setuju': AL})[1]; return not r['berhasil'] and 'Telepon resepsionis' in ' '.join(r['pesan']) and not ubahan()
cek('online: isian belum lengkap tidak diunggah', belum_lengkap)
def tanpa_setuju():
    lengkapi(); bersih(); r = ko.json('POST', J, {'setuju': 'https://lain.workers.dev'})[1]; return not r['berhasil'] and not ubahan()
cek('online: tanpa persetujuan alamat yang cocok tidak diunggah', tanpa_setuju)
def dobel():
    bersih(); h = []; t_ = [threading.Thread(target=lambda: h.append(ko.json('POST', J, {'setuju': AL})[1])) for _ in range(2)]; [x.start() for x in t_]; [x.join() for x in t_]
    return all(x['berhasil'] and x['alamat'] == AL for x in h) and sum(c == 'PUT' for c, j in ubahan()) == 1
cek('online: dua ketukan hanya satu unggahan', dobel)
def berubah_():
    a = ko.json('GET', J)[1]; lengkapi('081298760009'); b = ko.json('GET', J)[1]
    return a['status']['aktif'] and not a['berubah'] and b['berubah']
cek('online: perubahan yang belum diunggah ditandai', berubah_)
def kembali_mati():
    bersih(); ko.json('POST', J, {'setuju': AL}); a = ko.json('POST', J + '/kembali', {})[1]; b = ko.json('POST', J + '/matikan', {})[1]
    return a['berhasil'] and b['berhasil'] and ko.json('GET', J)[1]['status']['aktif'] is False
cek('online: kembalikan dan matikan', kembali_mati)
def gagal_awan():
    bersih(); awan['status'] = {('GET', '/subdomain'): 401}; s_, r = ko.json('GET', J); p_ = ko.json('POST', J, {'setuju': AL})[1]; bersih()
    return s_ == 200 and 'ditolak' in r['galat'] and r['status'] and not p_['berhasil'] and 'ditolak' in p_['pesan'][0]
cek('online: Cloudflare menolak, pesannya sampai ke layar', gagal_awan)
def tanpa_kunci():
    x = Klien(server(tmp / 't9')); x.masuk(); x('POST', '/api/penginapan', {'nama': 'Villa Online'}); return 'belum diisi' in x.json('POST', J, {'setuju': AL})[1]['pesan'][0]
cek('online: tanpa kunci pesannya jelas', tanpa_kunci)

# ---------- tombol Online-kan di halaman isian ----------
bersih(); awan['tayang'].clear()
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); x = b.new_context(viewport={'width': 375, 'height': 800}); g = x.new_page(); g.set_default_timeout(8000); er = []; g.on('pageerror', lambda e: er.append(str(e)))
    ko('POST', '/api/penginapan', {'nama': 'Villa Layar'}); alamat_l = 'https://villa-layar.akunuji.workers.dev'
    g.goto(ko.a); g.fill('#s', SANDI); g.click('form button'); g.wait_for_selector('#baru'); g.click('#daftar button:has-text("Villa Layar")')
    setuju = {'ya': False, 'tanya': []}
    g.on('dialog', lambda d: (setuju['tanya'].append(d.message), d.accept() if setuju['ya'] else d.dismiss()))
    def awal_():
        tab(g, 'tayang'); g.wait_for_selector('#online:has-text("Belum online")'); return g.locator('#terbit').is_visible() and g.locator('#balik').count() == 0 and g.locator('#mati').count() == 0
    cek('layar online: awalnya belum online', awal_)
    def lengkap_():
        bagian(g, 'dasar'); g.fill('[data-k="waResepsionis"]', '081298760001'); g.fill('[data-k="telResepsionis"]', '081298760002'); tab(g, 'tayang'); g.click('#terbit'); g.wait_for_function('!document.querySelector("#terbit").disabled'); g.wait_for_timeout(300)
        t = setuju['tanya'][-1]; return alamat_l in t and 'tidak bisa diganti' in t and not [1 for c, j, i, a in awan['panggil'] if c != 'GET']
    cek('layar online: batal tidak mengunggah, persetujuan menyebut alamat', lengkap_)
    def terbit_():
        setuju['ya'] = True; g.click('#terbit'); g.wait_for_selector('#online a[href="%s"]' % alamat_l, timeout=60000); return 'Sudah online' in g.inner_text('#online') and g.locator('#mati').is_visible()
    cek('layar online: setuju lalu alamat tampil', terbit_)
    def beda_():
        bagian(g, 'dasar'); g.fill('[data-k="waResepsionis"]', '081298760007'); g.click('#simpan'); g.wait_for_selector('#status:has-text("Tersimpan")'); tab(g, 'tayang'); g.wait_for_selector('#online:has-text("Ada perubahan yang belum online")'); g.click('#terbit'); g.wait_for_selector('#balik'); g.wait_for_selector('#online:has-text("Ada perubahan")', state='attached') if False else None
        g.wait_for_function('!document.querySelector("#online").textContent.includes("Ada perubahan")', timeout=60000); return 'tidak bisa diganti' not in setuju['tanya'][-1]
    cek('layar online: perubahan ditandai lalu diperbarui', beda_)
    def mati_():
        g.click('#balik'); g.wait_for_selector('#online:has-text("Ada perubahan yang belum online")'); g.click('#mati'); g.wait_for_selector('#online:has-text("Dimatikan")'); return g.locator('#mati').count() == 0
    cek('layar online: kembalikan lalu matikan', mati_)
    def terjemah_gagal():
        bagian(g, 'aturan'); g.click('#b-aturan [data-tambah="aturan"]'); g.fill('[data-k="aturan.0.id"]', 'Jangan merokok'); n = len(setuju['tanya']); tab(g, 'tayang'); g.click('#terbit'); g.wait_for_selector('#galat li:has-text("ersi Inggris")', timeout=60000)
        return 'ersi Inggris' in setuju['tanya'][n]
    cek('temuan: terjemahan gagal disebut sebelum dan sesudah online', terjemah_gagal)
    def putus():
        g.route('**/api/villa-layar/online', lambda r: r.abort()); tab(g, 'isi'); g.click('#simpan'); tab(g, 'tayang'); g.wait_for_selector('#online:has-text("Status belum diketahui")'); ok = g.locator('#mati').count() == 1 and 'Belum online' not in g.inner_text('#online') and g.locator('#online a').count() == 1; g.unroute('**/api/villa-layar/online'); return ok
    cek('temuan: server tak terjangkau, layar tidak menyebut belum online', putus)
    cek('layar online: muat 375px, tombol minimal 44px, tanpa kesalahan' , lambda: g.evaluate('document.documentElement.scrollWidth') <= 375 and all(h >= 44 for h in g.eval_on_selector_all('#online button', 'x => x.map(e => e.getBoundingClientRect().height)')) and not er)
    g.screenshot(path=os.environ.get('FOTO_ONLINE') or str(tmp / 'online.png')); b.close()
# ---------- kartu kamar ----------
bersih()
def qr_di(img, x, y):
    k = cv2.copyMakeBorder(img[y:y + 510, x:x + 510], 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=(255, 255, 255)); return cv2.QRCodeDetectorAruco().detectAndDecode(k)[0]
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); x = b.new_context(viewport={'width': 375, 'height': 800}); g = x.new_page(); g.set_default_timeout(8000); er = []; g.on('pageerror', lambda e: er.append(str(e))); g.on('dialog', lambda d: d.accept())
    ko('POST', '/api/penginapan', {'nama': 'Villa Kartu'}); AK = 'https://villa-kartu.akunuji.workers.dev'
    def atur(**lebih):
        v = ko.json('GET', '/api/villa-kartu')[1]; v.update(waResepsionis='081298760001', telResepsionis='081298760002', **lebih); ko('PUT', '/api/villa-kartu', v)
    atur(kamar=['1', 'Kamar 1', '2', '3', '4', 'Laut Biru', '***'], wifi={'nama': 'Villa;Net', 'sandi': 'ra:ha,si"a'})
    g.goto(ko.a); g.fill('#s', SANDI); g.click('form button'); g.wait_for_selector('#baru'); g.click('#daftar button:has-text("Villa Kartu")'); tab(g, 'tayang'); g.wait_for_selector('#online:has-text("Belum online")')
    cek('kartu: belum online, dijelaskan dan tidak ada gambar', lambda: (g.click('#cetak'), g.wait_for_selector('#kartu:has-text("Online-kan dulu")'), g.locator('#kartu img').count() == 0)[-1])
    def jadi():
        g.click('#terbit'); g.wait_for_selector('#mati', timeout=60000); g.click('#cetak'); g.wait_for_selector('#kartu img'); return g.locator('#kartu img').count() == 2 and g.locator('#kartu a[download]').count() == 2
    cek('kartu: enam kamar menjadi dua lembar A4', jadi)
    def baca(i):
        import base64
        return cv2.imdecode(numpy.frombuffer(base64.b64decode(g.locator('#kartu img').nth(i).get_attribute('src').split(',')[1]), numpy.uint8), 1)
    cek('kartu: QR panduan memuat alamat dan nomor kamar', lambda: (lambda a, c: a.shape[:2] == (3508, 2480) and [qr_di(a, 80, 720), qr_di(a, 1320, 720), qr_di(a, 80, 2474), qr_di(a, 1320, 2474)] == [AK + '/#kamar-' + n for n in ('1', '2', '3', '4')] and qr_di(c, 80, 720) == AK + '/#kamar-laut-biru')(baca(0), baca(1)))
    cek('kartu: QR WiFi benar walau sandinya bertanda baca', lambda: qr_di(baca(0), 650, 720) == 'WIFI:T:WPA;S:Villa\\;Net;P:ra\\:ha\\,si\\"a;;')
    cek('kartu: kamar kembar dan yang tak terbaca diberi tahu', lambda: (lambda t: 'Kamar 1' in t and '***' in t)(g.inner_text('#kartu')))
    def cetak_():
        g.emulate_media(media='print'); ok = g.locator('#kartu img').first.is_visible() and not g.locator('#simpan').is_visible() and not g.locator('#online').is_visible(); g.emulate_media(media='screen'); return ok
    cek('kartu: saat dicetak hanya lembar kartu yang tampil', cetak_)
    cek('kartu: 375px tidak bergeser, tanpa kesalahan', lambda: g.evaluate('document.documentElement.scrollWidth') <= 375 and not er)
    LU = 'https://g.page/r/Cabc123/review'
    cek('pesan check-out: tanpa link, diminta mengisi', lambda: 'Isi Link ulasan' in g.inner_text('#pesan-ulasan') and g.locator('#teks-pesan').count() == 0)
    def belum(): atur(ulasanGoogle=LU); g.reload(); g.wait_for_selector('#mati'); g.click('#cetak'); g.wait_for_selector('#kartu:has-text("Tekan Online-kan dulu")'); return g.locator('#kartu img').count() == 0
    cek('kartu ulasan: link belum online, kartu ditahan', belum)
    def potong(a, x, y, w): return cv2.QRCodeDetectorAruco().detectAndDecode(cv2.copyMakeBorder(a[y:y + w, x:x + w], 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=(255, 255, 255)))[0]
    def bertiga():
        g.click('#terbit'); g.wait_for_function("document.querySelector('#status').textContent==='Sudah online.'", timeout=60000); g.click('#cetak'); g.wait_for_selector('#kartu img'); a = baca(0); cv2.imwrite(os.environ.get('FOTO_ULASAN') or str(tmp / 'kartu-ulasan.png'), a)
        return [potong(a, X, Y + 505, 470) for X, Y in ((100, 0), (1340, 0), (100, 1754))] == [AK + '/#kamar-1', AK + '/#kamar-2', AK + '/#kamar-3'] and potong(a, 670, 505, 470).startswith('WIFI:T:WPA;') and all(potong(a, X + 820, Y + 1060, 320) == AK + '/#ulasan' for X in (0, 1240) for Y in (0, 1754))
    cek('kartu ulasan: tiga QR terbaca di tiap kartu', bertiga)
    def pesan_():
        t = g.input_value('#teks-pesan'); g.click('#pesan-ulasan button:has-text("Inggris")'); e = g.input_value('#teks-pesan'); g.evaluate('window.open = u => { window.dibuka = u }'); g.click('#buka-wa'); u = g.evaluate('window.dibuka'); g.click('#salin-pesan'); g.wait_for_selector('#pesan-ulasan:has-text("Pesan disalin")')
        if os.environ.get('FOTO_PESAN'): g.locator('#pesan-ulasan').screenshot(path=os.environ['FOTO_PESAN'])
        return LU in t and 'Villa Kartu' in t and 'thank you for staying at Villa Kartu' in e and LU in e and u.startswith('https://wa.me/?text=Hello') and g.evaluate('document.documentElement.scrollWidth') <= 375 and not er
    cek('pesan check-out: dua bahasa, disalin, dan dibuka di WhatsApp', pesan_)
    atur(ulasanGoogle=''); g.reload(); g.wait_for_selector('#mati')
    def tanpa_wifi():
        bagian(g, 'kamar'); g.fill('[data-k="wifi.nama"]', ''); tab(g, 'tayang'); g.click('#cetak'); g.wait_for_function('document.querySelectorAll("#kartu img").length == 2 && !document.querySelector("#cetak").disabled'); g.wait_for_timeout(300); a = baca(0); return qr_di(a, 365, 720) == AK + '/#kamar-1'
    cek('kartu: tanpa WiFi, QR panduan di tengah', tanpa_wifi)
    def tanpa_kamar():
        atur(kamar=[]); g.reload(); g.wait_for_selector('#mati'); g.click('#cetak'); g.wait_for_selector('#kartu:has-text("nomor kamar")'); return g.locator('#kartu img').count() == 0
    cek('kartu: belum ada kamar, diminta mengisi', tanpa_kamar)
    def basi():
        atur(kamar=['1', '2', '3', '4', '5']); g.reload(); g.wait_for_selector('#mati')
        g.evaluate('(() => { const asli = document.createElement.bind(document); window.kanvas = []; document.createElement = (t, ...a) => { const e = asli(t, ...a); if (t === "canvas") kanvas.push(e); return e; }; })()')
        g.click('#cetak'); g.wait_for_selector('#kartu img'); lepas = g.evaluate('kanvas.length === 7 && kanvas.every(c => c.width === 0)')
        bagian(g, 'kamar'); g.fill('[data-k="wifi.nama"]', 'Baru'); return lepas, g.locator('#kartu img').count()
    cek('kartu: kanvas dilepas dan kartu lama hilang saat isian diubah', lambda: basi() == (True, 0))
    cek('kartu: kartu hilang saat panduan dimatikan', lambda: (tab(g, 'tayang'), g.click('#cetak'), g.wait_for_selector('#kartu img'), g.click('#mati'), g.wait_for_selector('#online:has-text("Dimatikan")'), g.locator('#kartu img').count() == 0)[-1])
    cek('kartu: gagal menggambar diberi pesan', lambda: (g.click('#terbit'), g.wait_for_selector('#mati', timeout=60000), g.evaluate('() => { window.lembarKartu = () => { throw Error("x") }; }'), g.click('#cetak'), g.wait_for_selector('#kartu:has-text("Kartu gagal dibuat")'), True)[-1])
    def dimatikan():
        atur(kamar=['1']); g.reload(); g.wait_for_selector('#mati'); g.click('#mati'); g.wait_for_selector('#online:has-text("Dimatikan")'); g.click('#cetak'); g.wait_for_selector('#kartu:has-text("Online-kan dulu")'); return g.locator('#kartu img').count() == 0
    cek('kartu: panduan dimatikan, kartu tidak dibuat', dimatikan)
    b.close()

# ---------- header keamanan diuji di browser ----------
def header_():
    from http.server import SimpleHTTPRequestHandler
    import functools, re
    bersih(); ko.a; k_ = ko
    v = k_.json('GET', '/api/villa-online')[1]
    f = json.loads(k_('POST', '/api/villa-online/foto', jpg(400, 300), {'content-type': 'image/jpeg'})[1])['alamat']
    v.update(sampul=f, fotoAsli=True); k_('PUT', '/api/villa-online', v); k_.json('POST', J, {'setuju': AL})
    put = [i for c, j, i, a in awan['panggil'] if c == 'PUT'][-1].decode('utf-8', 'replace')
    teks = json.loads(re.search(r'\{"compatibility_date".*\}', put).group(0))['assets']['config']['_headers']
    kepala = [tuple(x.strip() for x in l.split(':', 1)) for l in teks.splitlines() if l.startswith('  ')]
    class Saji(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
        def end_headers(self):
            for n, i in kepala: self.send_header(n, i)
            super().end_headers()
    s = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Saji, directory=str(tmp / 't8' / 'villa-online' / 'contoh' / 'web'))); threading.Thread(target=s.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome'); g = b.new_context(viewport={'width': 375, 'height': 800}).new_page(); g.set_default_timeout(8000); salah = []; wa = []
        g.on('console', lambda m: salah.append(m.text) if 'Content Security Policy' in m.text else None); g.on('pageerror', lambda e: salah.append(str(e))); g.on('request', lambda q: wa.append(q.url) if q.url.startswith('https://wa.me/') else None)
        g.route('https://wa.me/**', lambda r: r.abort())
        g.goto(f'http://127.0.0.1:{s.server_port}/#kamar-3'); g.wait_for_selector('#smp.berfoto, .berfoto'); lama = g.get_attribute('html', 'lang'); g.click('#bhs'); ganti = g.get_attribute('html', 'lang') != lama
        g.click('#hub a[href="#help"]'); g.click('#mnt button >> nth=0'); g.wait_for_timeout(800); b.close(); s.shutdown()
    return len(kepala) == 6 and ganti and len(wa) == 1 and not salah
cek('header keamanan: foto, ganti bahasa, dan WhatsApp tetap bekerja', header_)

# ---------- hapus penginapan ----------
bersih(); hp = Klien(server(tmp / 't10', **AWAN)); hp.masuk(); D = tmp / 't10'
def baru_online(nama, slug):
    hp('POST', '/api/penginapan', {'nama': nama}); v = hp.json('GET', f'/api/{slug}')[1]; v.update(waResepsionis='081298760001', telResepsionis='081298760002'); hp('PUT', f'/api/{slug}', v)
    return hp.json('POST', f'/api/{slug}/online', {'setuju': f'https://{slug}.akunuji.workers.dev'})[1]['berhasil']
buang = lambda slug, nama: hp.json('POST', f'/api/{slug}/hapus', {'setuju': nama})[1]
dihapus = lambda: [(c, j) for c, j, i, a in awan['panggil'] if c == 'DELETE']
ada = lambda slug: (D / slug / 'isian.json').exists() and hp('GET', f'/api/{slug}')[0] == 200
simpanan = lambda slug: sorted((D / '_terhapus').glob(slug + '-[0-9]*'))
cek('hapus: tanpa masuk ditolak', lambda: Klien(hp.a)('POST', '/api/villa-hapus/hapus', {'setuju': 'Villa Hapus'})[0] == 401)
def salah_nama():
    baru_online('Villa Hapus', 'villa-hapus'); bersih(); r = buang('villa-hapus', 'villa hapus!'); return not r['berhasil'] and not awan['panggil'] and ada('villa-hapus')
cek('hapus: nama yang diketik tidak cocok, tidak ada yang dihapus', salah_nama)
def awan_gagal():
    bersih(); awan['status'] = {('DELETE', '/scripts/villa-hapus'): 500}; r = buang('villa-hapus', 'Villa Hapus'); bersih()
    return not r['berhasil'] and 'Cloudflare' in r['pesan'][0] and ada('villa-hapus')
cek('hapus: Cloudflare gagal, data di server tetap ada', awan_gagal)
def masih_ada():
    bersih(); awan['status'] = {('DELETE', '/scripts/villa-hapus'): 404}; awan['ada'] = ['villa-hapus']; r = buang('villa-hapus', 'Villa Hapus'); awan['ada'] = []; bersih()
    return not r['berhasil'] and ada('villa-hapus')
cek('hapus: Cloudflare bilang tidak ada tapi namanya masih terdaftar, dibatalkan', masih_ada)
def berhasil():
    bersih(); r = buang('villa-hapus', 'Villa Hapus'); f = simpanan('villa-hapus')
    return r['berhasil'] and dihapus() == [('DELETE', '/scripts/villa-hapus')] and not ada('villa-hapus') and len(f) == 1 and (f[0] / 'isian.json').exists() and (f[0] / 'online.json').exists() and all(x['slug'] != 'villa-hapus' for x in hp.json('GET', '/api/penginapan')[1])
cek('hapus: halaman Cloudflare dihapus, data dipindah ke _terhapus', berhasil)
def sudah_hilang():
    baru_online('Villa Hapus', 'villa-hapus'); bersih(); awan['status'] = {('DELETE', '/scripts/villa-hapus'): 404}; r = buang('villa-hapus', 'Villa Hapus'); bersih()
    return r['berhasil'] and not ada('villa-hapus') and len(simpanan('villa-hapus')) == 2
cek('hapus: sudah hilang di Cloudflare tetap bisa dibersihkan, simpanan lama utuh', sudah_hilang)
def belum_online():
    hp('POST', '/api/penginapan', {'nama': 'Villa Draf'}); bersih(); r = buang('villa-draf', 'Villa Draf'); return r['berhasil'] and not awan['panggil'] and not ada('villa-draf')
cek('hapus: yang belum pernah online tidak menghubungi Cloudflare', belum_online)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); g = b.new_context(viewport={'width': 375, 'height': 800}).new_page(); g.set_default_timeout(8000); er = []; g.on('pageerror', lambda e: er.append(str(e)))
    ketik = {'isi': None, 'tanya': []}
    g.on('dialog', lambda d: (ketik['tanya'].append(d.message), d.dismiss() if ketik['isi'] is None else d.accept(ketik['isi'])))
    baru_online('Villa Layar', 'villa-layar'); bersih()
    g.goto(hp.a); g.fill('#s', SANDI); g.click('form button'); g.wait_for_selector('#baru'); g.click('#daftar button:has-text("Villa Layar")'); tab(g, 'tayang'); g.wait_for_selector('#mati')
    def batal():
        g.click('#hapus'); g.wait_for_timeout(400); return 'Villa Layar' in ketik['tanya'][-1] and 'kartu' in ketik['tanya'][-1] and not dihapus() and ada('villa-layar')
    cek('layar hapus: batal tidak menghapus, peringatan menyebut kartu', batal)
    def keliru():
        ketik['isi'] = 'keliru'; g.click('#hapus'); g.wait_for_selector('#hapus-kotak [role=alert]'); return ada('villa-layar') and not dihapus()
    cek('layar hapus: nama keliru diberi tahu', keliru)
    cek('layar hapus: 375px tidak bergeser, tombol minimal 44px', lambda: g.evaluate('document.documentElement.scrollWidth') <= 375 and g.locator('#hapus').bounding_box()['height'] >= 44)
    def jadi_hapus():
        ketik['isi'] = 'Villa Layar'; g.click('#hapus'); g.wait_for_selector('#baru'); return 'Villa Layar sudah dihapus' in g.inner_text('#isi') and g.locator('#daftar button:has-text("Villa Layar")').count() == 0 and not ada('villa-layar') and not er
    cek('layar hapus: nama benar, kembali ke daftar', jadi_hapus)
    b.close()

# ---------- jeda halaman ----------
bersih(); jd = Klien(server(tmp / 't11', **AWAN)); jd.masuk(); jd('POST', '/api/penginapan', {'nama': 'Villa <Teduh>'}); S = 'villa-teduh'; JD = f'/api/{S}/online'; AD = f'https://{S}.akunuji.workers.dev'
def isi_jeda(**ubah):
    v = jd.json('GET', f'/api/{S}')[1]; v.update(waResepsionis='081298760001', telResepsionis='081298760002', **ubah); jd('PUT', f'/api/{S}', v)
isi_jeda()
st = lambda: jd.json('GET', JD)[1]['status']
jeda_ = lambda: jd.json('POST', JD + '/jeda', {})[1]
online_ = lambda: jd.json('POST', JD, {'setuju': AD})[1]
unggahan_ = lambda: b''.join(i for c, j, i, a in awan['panggil'] if j == '/assets/upload')
cek('jeda: yang belum pernah online ditolak', lambda: (lambda r: not r['berhasil'] and 'belum pernah online' in r['pesan'][0] and not [1 for c, j, i, a in awan['panggil'] if c != 'GET'])(jeda_()))
def dijeda():
    import base64, re
    online_(); lama = st(); bersih(); r = jeda_(); s = st()
    halaman_ = [base64.b64decode(m).decode('utf-8', 'replace') for m in re.findall(rb'\r\n\r\n([A-Za-z0-9+/]{100,}={0,2})\r\n', unggahan_())]
    t = ' '.join(halaman_)
    return r['berhasil'] and s['aktif'] and s['jeda'] and not lama['jeda'] and 'Villa &lt;Teduh&gt;' in t and '<Teduh>' not in t and 'resepsionis' in t and 'reception' in t and '081298760' not in t
cek('jeda: tamu melihat pemberitahuan dua bahasa, tanpa data penginapan', dijeda)
def tidak_dobel():
    bersih(); r = jeda_(); return r['berhasil'] and not [1 for c, j, i, a in awan['panggil'] if c == 'PUT']
cek('jeda: menjeda dua kali tidak mengunggah lagi', tidak_dobel)
def dilanjutkan():
    bersih(); r = online_(); s = st(); return r['berhasil'] and s['aktif'] and not s['jeda'] and sum(c == 'PUT' for c, j, i, a in awan['panggil']) == 1
cek('jeda: Online-kan menayangkan lagi di alamat yang sama', dilanjutkan)
def kembali_bukan_jeda():
    isi_jeda(aturan=[{'id': 'Dilarang merokok', 'en': 'No smoking', 'otomatis': False}]); online_(); jeda_(); online_()
    bersih(); r = jd.json('POST', JD + '/kembali', {})[1]; s = st(); v = awan['tayang'][S]
    return r['berhasil'] and not s['jeda'] and s['aktif'] and s['bisaKembali'] is False and v.startswith('v') and jd.json('GET', JD)[1]['berubah']
cek('jeda: kembalikan versi tidak pernah menuju halaman jeda', kembali_bukan_jeda)
def jeda_tak_pasti():
    online_(); awan['status'] = {('POST', f'/scripts/{S}/subdomain'): 500}; r = jeda_(); bersih(); s = st()
    return not r['berhasil'] and s['jeda'] and not s['takPasti']
cek('jeda: hasil yang belum pasti dicocokkan sebagai jeda', jeda_tak_pasti)
def gagal_saat_dijeda():
    awan['status'] = {('PUT', f'/scripts/{S}'): 500}; r = online_(); bersih(); s = st(); return not r['berhasil'] and s['jeda']
cek('jeda: Online-kan yang gagal saat dijeda tetap tercatat dijeda', gagal_saat_dijeda)
with sync_playwright() as p:
    online_(); b = p.chromium.launch(channel='chrome'); g = b.new_context(viewport={'width': 375, 'height': 800}).new_page(); g.set_default_timeout(8000); er = []; g.on('pageerror', lambda e: er.append(str(e))); g.on('dialog', lambda d: d.accept())
    g.goto(jd.a); g.fill('#s', SANDI); g.click('form button'); g.wait_for_selector('#baru'); g.click('#daftar button:has-text("Teduh")'); tab(g, 'tayang'); g.wait_for_selector('#jeda')
    def layar_jeda():
        tinggi = g.locator('#jeda').bounding_box()['height']; g.click('#jeda'); g.wait_for_selector('#online:has-text("Dijeda")')
        return tinggi >= 44 and g.locator('#jeda').count() == 0 and g.locator('#balik').count() == 0 and g.evaluate('document.documentElement.scrollWidth') <= 375
    cek('layar jeda: status Dijeda, tombolnya hilang', layar_jeda)
    cek('layar jeda: kartu tidak dibuat selagi dijeda', lambda: (g.click('#cetak'), g.wait_for_selector('#kartu:has-text("Online-kan dulu")'), g.locator('#kartu img').count() == 0 and not er)[-1])
    b.close()

# ---------- unduh cadangan ----------
import io, zipfile
def unduh(x=None):
    s, b_, h = (x or jd)('GET', '/cadangan.zip'); return s, b_, h
cek('cadangan: tanpa masuk ditolak', lambda: unduh(Klien(jd.a))[0] == 401)
def isi_cadangan():
    T = tmp / 't11'; u = json.loads(jd('POST', f'/api/{S}/foto', jpg(60, 40), {'content-type': 'image/jpeg'})[1])['alamat']
    jd('POST', '/api/penginapan', {'nama': 'Villa Buang'}); jd('POST', '/api/villa-buang/hapus', {'setuju': 'Villa Buang'})
    s, b_, h = unduh(); z = zipfile.ZipFile(io.BytesIO(b_)); n = z.namelist()
    return (s == 200 and h['content-type'] == 'application/zip' and 'attachment; filename="cadangan-panduan-tamu-' in h['content-disposition'] and z.testzip() is None
            and {f'{S}/isian.json', f'{S}/online.json', f'{S}/{u}'} <= set(n) and z.read(f'{S}/{u}') == (T / S / u).read_bytes()
            and not [x for x in n if x.startswith('_') or '/contoh/' in x or '/jeda/' in x or x.endswith('.tmp') or '.env' in x])
cek('cadangan: berisi isian, foto, dan catatan online saja', isi_cadangan)
def pulih():
    zipfile.ZipFile(io.BytesIO(unduh()[1])).extractall(tmp / 't12'); x = Klien(server(tmp / 't12', **AWAN)); x.masuk()
    return x.json('GET', '/api/penginapan')[1] == jd.json('GET', '/api/penginapan')[1] and x.json('GET', JD)[1]['status']['alamat'] == AD
cek('cadangan: diekstrak ke folder data baru, semuanya terbaca lagi', pulih)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); g = b.new_context(viewport={'width': 375, 'height': 800}, accept_downloads=True).new_page(); g.set_default_timeout(8000)
    g.goto(jd.a); g.fill('#s', SANDI); g.click('form button'); g.wait_for_selector('#baru')
    def tombol_unduh():
        with g.expect_download() as d: g.click('#cadangan')
        return d.value.suggested_filename.endswith('.zip') and g.locator('#cadangan').bounding_box()['height'] >= 44 and g.evaluate('document.documentElement.scrollWidth') <= 375
    cek('layar cadangan: tombol di daftar mengunduh berkas', tombol_unduh)
    b.close()

# ---------- isi wadah Docker ----------
def wadah():
    app = tmp / 'app'
    for baris in (R / 'aplikasi/Dockerfile').read_text(encoding='utf-8').splitlines():
        if baris.startswith('COPY '):
            *asal, _ = baris.split()[1:]
            for x in asal:
                t = app / x.rstrip('/'); t.parent.mkdir(parents=True, exist_ok=True)
                (shutil.copytree if (R / x).is_dir() else shutil.copy)(R / x, t)
    w = Klien(server(tmp / 't6', akar=app)); w.masuk(); w('POST', '/api/penginapan', {'nama': 'Villa Wadah'})
    v = w.json('GET', '/api/villa-wadah')[1]; v.update(waResepsionis='081298760001', telResepsionis='081298760002'); w('PUT', '/api/villa-wadah', v)
    return w.json('POST', '/api/villa-wadah/contoh', {})[1]['berhasil']
cek('berkas yang disalin Dockerfile cukup untuk membuat contoh', wadah)

# ---------- bantu isi dengan contoh ----------
ko('POST', '/api/penginapan', {'nama': 'Villa Bantu'})
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); g = b.new_context(viewport={'width': 375, 'height': 800}).new_page(); g.set_default_timeout(8000); er = []; g.on('pageerror', lambda e: er.append(str(e)))
    g.goto(ko.a); g.fill('#s', SANDI); g.click('form button'); g.wait_for_selector('#baru'); g.click('#daftar button >> text=Villa Bantu'); g.wait_for_selector('[data-k="nama"]', state='attached')
    buka_ = lambda: g.evaluate('document.querySelectorAll("details").forEach(d=>d.open=true)')
    nilai = lambda j: g.input_value(f'[data-k="{j}"]')
    tanda = lambda j: g.is_visible(f'[data-contoh="{j}"]')
    ambil_ = lambda: ko.json('GET', '/api/villa-bantu')[1]
    def terisi():
        buka_(); g.fill('[data-k="penting.1.i.id"]', 'Sarapan jam 08.00'); g.click('#bantu'); g.wait_for_selector('[data-k="caraPakai.0.a.id"]', state='attached'); buka_()
        v = [g.input_value(f'[data-k="penting.{i}.i.id"]') for i in range(5)]
        return (nilai('penting.0.j.id') == 'Check-in' and 'Sarapan jam 08.00' in v and all(v) and g.locator('[data-k^="caraPakai."][data-k$=".q.id"]').count() >= 18
                and g.locator('[data-k^="aturan."][data-k$=".id"]').count() >= 5 and nilai('menu.0.isi.0.harga') == '' and nilai('transportasi.0.harga') == ''
                and nilai('waResepsionis') == '' and g.locator('[data-k^="wisata."]').count() == 0 and g.locator('[data-k^="kamar."]').count() == 0 and nilai('darurat.3.n') == '')
    cek('bantu isi: yang kosong terisi, yang sudah diisi dan data khusus tidak disentuh', terisi)
    cek('bantu isi: contoh ditandai, isian sendiri tidak', lambda: tanda('penting.0.i') and tanda('aturan.0') and not tanda('penting.2.i'))
    def diubah():
        g.fill('[data-k="aturan.0.id"]', 'Dilarang merokok sama sekali'); a = not tanda('aturan.0'); g.click('[data-contoh="aturan.1"] button'); return a and not tanda('aturan.1') and tanda('aturan.2')
    cek('bantu isi: tanda hilang bila diubah atau dinyatakan benar', diubah)
    def dua_kali():
        n = g.locator('[data-k^="caraPakai."][data-k$=".q.id"]').count(); g.click('#bantu'); g.wait_for_timeout(300); buka_()
        return g.locator('[data-k^="caraPakai."][data-k$=".q.id"]').count() == n and nilai('aturan.0.id') == 'Dilarang merokok sama sekali'
    cek('bantu isi: ditekan dua kali tidak menggandakan', dua_kali)
    def tersimpan():
        g.fill('[data-k="waResepsionis"]', '081298760001'); g.fill('[data-k="telResepsionis"]', '081298760002'); g.click('#simpan'); g.wait_for_selector('#status:has-text("Tersimpan")'); g.reload(); g.wait_for_selector('[data-k="nama"]', state='attached'); buka_()
        v = ambil_(); return tanda('penting.0.i') and not tanda('aturan.1') and v['penting'][0]['i']['en'] != '' and 'contoh' in g.inner_text('#b-aturan > summary')
    cek('bantu isi: tanda bertahan setelah disimpan', tersimpan)
    def diingatkan():
        t_ = []; g.once('dialog', lambda d: (t_.append(d.message), d.dismiss())); tab(g, 'tayang'); g.click('#terbit'); g.wait_for_timeout(1500); return bool(t_) and 'contoh yang belum diperiksa' in t_[0]
    cek('bantu isi: Online-kan mengingatkan contoh yang belum diperiksa', diingatkan)
    cek('bantu isi: hasilnya bisa dijadikan panduan', lambda: ko.json('POST', '/api/villa-bantu/contoh', {})[1]['berhasil'])
    cek('bantu isi: tanpa kesalahan JavaScript dan tidak bergeser di HP', lambda: (buka_(), not er and g.evaluate('document.documentElement.scrollWidth') <= 375)[1])
    g.screenshot(path=os.environ.get('FOTO_BANTU') or str(tmp / 'bantu.png'))
    b.close()

# ---------- warna mengikuti foto ----------
def warna_js(kode):
    r = subprocess.run(['node', '--input-type=module', '-e', f"await import({json.dumps((R / 'aplikasi/publik/warna.js').as_uri())});\nconst polos = (r, g, b) => Uint8ClampedArray.from({{ length: 400 }}, (_, i) => [r, g, b, 255][i % 4]);\nconsole.log(JSON.stringify({kode}))"], capture_output=True, text=True, encoding='utf-8', timeout=60)
    if r.returncode: raise RuntimeError(r.stderr.strip().splitlines()[-1])
    return json.loads(r.stdout)
def kontras(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return 1.05 / (.2126 * c[0] + .7152 * c[1] + .0722 * c[2] + .05)
def kanal(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
def dominan(h, i): return kanal(h)[i] == max(kanal(h)) and max(kanal(h)) > min(kanal(h)) + 20
cek('warna: biru muda menjadi biru yang terbaca', lambda: (lambda h: dominan(h, 2) and kontras(h) >= 4.5)(warna_js('warnaDariFoto(polos(90, 170, 240))')))
cek('warna: kuning terang digelapkan sampai terbaca', lambda: (lambda h: len(h) == 7 and kontras(h) >= 4.5)(warna_js('warnaDariFoto(polos(230, 210, 40))')))
cek('warna: abu-abu, putih, hitam memakai warna bawaan', lambda: warna_js('[warnaDariFoto(polos(128, 128, 128)), warnaDariFoto(polos(255, 255, 255)), warnaDariFoto(polos(5, 5, 5))]') == ['', '', ''])
def satu_warna(nama, bgr):
    f = tmp / nama; f.write_bytes(cv2.imencode('.jpg', numpy.full((300, 400, 3), bgr, numpy.uint8))[1].tobytes()); return str(f)
hijau = satu_warna('hijau.jpg', (60, 160, 40)); merah = satu_warna('merah.jpg', (40, 40, 190))
wm = mulai('warna')
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); g = b.new_context(viewport={'width': 375, 'height': 800}).new_page(); g.set_default_timeout(8000)
    g.goto(wm.a); g.fill('#s', SANDI); g.click('form button'); g.click('#daftar button >> text=Villa Terjemah'); bagian(g, 'dasar')
    nilai_warna = lambda: g.input_value('[data-k="warna"]')
    def pasang(f):
        lama = g.locator('#b-dasar .foto img').get_attribute('src') if g.locator('#b-dasar .foto img').count() else ''
        g.set_input_files('[data-foto="sampul"]', f); g.wait_for_function('l => { const i = document.querySelector("#b-dasar .foto img"); return i && i.getAttribute("src") !== l }', arg=lama); g.wait_for_timeout(300)
    def simpan_(): g.click('#simpan'); g.wait_for_selector('#status:has-text("Tersimpan")'); return wm.json('GET', '/api/villa-terjemah')[1]
    cek('warna: foto depan hijau membuat warna kehijauan', lambda: (pasang(hijau), dominan(nilai_warna(), 1) and simpan_()['warna'] == nilai_warna())[1])
    garis = lambda: g.evaluate('(() => { const [r, g, b] = getComputedStyle(document.querySelector("header")).borderBottomColor.match(/\\d+/g).map(Number); return "#" + [r, g, b].map(x => x.toString(16).padStart(2, "0")).join("") })()')
    def garis_():
        a = garis() == nilai_warna(); g.click('#kembali'); g.wait_for_selector('#tab-isi'); g.click('#kembali'); g.wait_for_selector('#baru'); b_ = garis() == '#0d4a55'
        g.click('#daftar button >> text=Villa Terjemah'); bagian(g, 'dasar'); return a and b_ and garis() == nilai_warna()
    cek('warna: garis judul mengikuti warna penginapan, di daftar kembali bawaan', garis_)
    def manual():
        g.fill('[data-k="warna"]', '#552288'); pasang(merah); v = simpan_(); return nilai_warna() == '#552288' and v['warna'] == '#552288' and v['warnaManual'] is True
    cek('warna: pilihan tangan tidak ditimpa foto baru', manual)
    def kembali_():
        g.click('text=Pakai warna dari foto'); g.wait_for_function('document.querySelector(\'[data-k="warna"]\').value !== "#552288"'); v = simpan_(); return dominan(nilai_warna(), 0) and v['warnaManual'] is False
    cek('warna: tombol Pakai warna dari foto mengikuti foto lagi', kembali_)
    def lama_():
        v = wm.json('GET', '/api/villa-terjemah')[1]; v.pop('warnaManual'); v['warna'] = '#123456'; wm('PUT', '/api/villa-terjemah', v); g.reload(); g.wait_for_selector('[data-k="nama"]'); pasang(hijau); return nilai_warna() == '#123456'
    cek('warna: penginapan lama yang sudah berwarna tidak berubah', lama_)
    b.close()

# ---------- daftar penginapan bergambar ----------
dk = mulai('kartu_daftar')
satu_d = lambda slug: next(x for x in dk.json('GET', '/api/penginapan')[1] if x['slug'] == slug)
cek('daftar: penginapan baru belum online, dengan jumlah bagian terisi', lambda: (lambda x: (x['keadaan'], x['terisi'], x['total'], x['sampul'], x['warna']) == ('belum', 3, 10, '', ''))(satu_d('villa-terjemah')))
def keadaan_online():
    f = tmp / 'kartu_daftar' / 'villa-terjemah' / 'online.json'; lihat = []
    for aktif, jeda in ((True, None), (True, 'j1'), (False, None)):
        c_ = {'nama': 'villa-terjemah', 'alamat': 'https://x.workers.dev', 'aktif': aktif, 'tayang': 'v1', 'versi': [{'id': 'v1', 'waktu': '2026-12-30T00:00:00Z', 'sidik': 's'}]}
        if jeda: c_['jeda'] = jeda
        f.write_text(json.dumps(c_), encoding='utf-8'); lihat.append(satu_d('villa-terjemah')['keadaan'])
    f.unlink(); return lihat == ['online', 'jeda', 'mati']
cek('daftar: keadaan online, jeda, dan mati terbaca', keadaan_online)
def rusak():
    dk('POST', '/api/penginapan', {'nama': 'Villa Retak'}); dk('POST', '/api/penginapan', {'nama': 'Villa Catatan'})
    (tmp / 'kartu_daftar' / 'villa-retak' / 'isian.json').write_text('{rusak', encoding='utf-8'); (tmp / 'kartu_daftar' / 'villa-catatan' / 'online.json').write_text('{rusak', encoding='utf-8')
    s_, x = dk.json('GET', '/api/penginapan'); return s_ == 200 and {y['slug']: y['keadaan'] for y in x} == {'villa-catatan': 'rusak', 'villa-retak': 'rusak', 'villa-terjemah': 'belum'} and dk('GET', '/api/villa-terjemah')[0] == 200
cek('daftar: satu berkas rusak tidak menjatuhkan daftar', rusak)
def bergambar():
    a = dk.json('POST', '/api/villa-terjemah/foto', jpg(800, 600), {'content-type': 'image/jpeg'})[1]['alamat']; v = dk.json('GET', '/api/villa-terjemah')[1]; v['sampul'] = a; dk('PUT', '/api/villa-terjemah', v)
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome'); g = b.new_context(viewport={'width': 375, 'height': 800}).new_page(); g.set_default_timeout(8000)
        g.goto(dk.a); g.fill('#s', SANDI); g.click('form button'); g.wait_for_selector('#daftar img'); g.wait_for_function('document.querySelector("#daftar img").naturalWidth > 0')
        t_ = g.inner_text('#daftar'); ok = g.locator('#daftar button').count() == 3 and g.locator('#daftar img').count() == 1 and '3 dari 10 terisi' in t_ and 'Data rusak' in t_ and g.evaluate('document.documentElement.scrollWidth') <= 375
        g.screenshot(path=os.environ.get('FOTO_DAFTAR') or str(tmp / 'daftar.png'), full_page=True); b.close(); return ok
cek('daftar: kartu memuat foto dan keadaan, muat di HP', bergambar)

# ---------- halaman isian di HP: tiga tab ----------
hp3 = mulai('tab3')
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); g = b.new_context(viewport={'width': 375, 'height': 800}).new_page(); g.set_default_timeout(8000); er = []; g.on('pageerror', lambda e: er.append(str(e)))
    g.goto(hp3.a); g.fill('#s', SANDI); g.click('form button'); g.click('#daftar button >> text=Villa Terjemah'); g.wait_for_selector('#tab-isi')
    terlihat = lambda: g.eval_on_selector_all('details.bagian', 'x => x.filter(e => e.offsetParent).map(e => e.id)')
    lebar = lambda: g.evaluate('document.documentElement.scrollWidth') <= 375
    cek('tab: daftar bagian tampil tertutup, urusan tayang tidak ikut', lambda: len(terlihat()) == 10 and g.locator('details.bagian[open]').count() == 0 and g.is_visible('#bantu') and not g.is_visible('#online') and not g.is_visible('#hapus') and lebar())
    def satu():
        g.click('#b-menu > summary'); return terlihat() == ['b-menu'] and g.is_visible('#lanjut') and not g.is_visible('#bantu') and not g.is_visible('#tab-tayang') and g.url.endswith('/isi/menu') and lebar()
    cek('tab: satu bagian memenuhi layar', satu)
    def mundur():
        g.click('[data-tambah="menu"]'); g.fill('[data-k="menu.0.kelompok.id"]', 'Camilan'); g.go_back(); g.wait_for_selector('#tab-isi'); a = len(terlihat()) == 10
        g.click('#b-menu > summary'); return a and g.input_value('[data-k="menu.0.kelompok.id"]') == 'Camilan'
    cek('tab: tombol kembali HP ke daftar bagian, isian belum disimpan tetap ada', mundur)
    def lanjut():
        g.click('#lanjut'); g.wait_for_selector('body[data-bagian="wisata"]'); a = hp3.json('GET', '/api/villa-terjemah')[1]['menu'][0]['kelompok']['id'] == 'Camilan' and terlihat() == ['b-wisata']
        g.click('#kembali'); g.wait_for_selector('#tab-isi'); return a and len(terlihat()) == 10
    cek('tab: Simpan & lanjut menyimpan lalu membuka bagian berikutnya', lanjut)
    cek('tab: Tayang berisi online, kartu, dan hapus saja', lambda: (g.click('#tab-tayang'), g.is_visible('#online') and g.is_visible('#cetak') and g.is_visible('#hapus') and terlihat() == [] and not g.is_visible('#simpan') and g.get_attribute('#tab-tayang', 'aria-current') == 'page' and lebar())[1])
    cek('tab: Lihat berisi tombol contoh saja', lambda: (g.click('#tab-lihat'), g.is_visible('#lihat') and not g.is_visible('#online') and terlihat() == [] and lebar())[1])
    cek('tab: dibuka lagi di tab yang sama', lambda: (g.reload(), g.wait_for_selector('#lihat'), not g.is_visible('#online'))[2])
    def ke_daftar():
        g.click('#kembali'); g.wait_for_selector('#baru'); return not g.is_visible('#tab-isi') and not er
    cek('tab: tombol Daftar kembali ke daftar penginapan', ke_daftar)
    b.close()

# ---------- bisa dipasang di HP ----------
pw_data = tmp / 'pwa'; pw_alamat = server(pw_data); pw = Klien(pw_alamat); luar_pw = Klien(pw_alamat)
BEBAS = {'/manifest.webmanifest': 'application/manifest+json', '/sw.js': 'text/javascript', '/putus.html': 'text/html', '/ikon.svg': 'image/svg+xml', '/ikon-192.png': 'image/png', '/ikon-512.png': 'image/png'}
cek('pwa: manifest, ikon, dan service worker terbuka tanpa masuk, yang lain tidak', lambda: all((lambda s_, b_, h: s_ == 200 and h['content-type'].startswith(j))(*luar_pw('GET', x)) for x, j in BEBAS.items()) and luar_pw('GET', '/isian.js')[0] == 401 and luar_pw('GET', '/warna.js')[0] == 401)
def manifest_():
    m = luar_pw.json('GET', '/manifest.webmanifest')[1]
    ukuran = [cv2.imdecode(numpy.frombuffer(luar_pw('GET', i['src'])[1], numpy.uint8), 1).shape[0] for i in m['icons'] if i['type'] == 'image/png']
    return (m['name'], m['short_name'], m['start_url'], m['display'], m['theme_color'], m['background_color']) == ('Panduan Tamu', 'Panduan', '/', 'standalone', '#0d4a55', '#f4f7f7') and ukuran == [192, 512] and all(i['purpose'] == 'any maskable' for i in m['icons'])
cek('pwa: manifest lengkap dan ikonnya sesuai ukuran', manifest_)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); x = b.new_context(viewport={'width': 375, 'height': 800}); g = x.new_page(); g.set_default_timeout(8000); er = []; g.on('pageerror', lambda e: er.append(str(e)))
    aktif = lambda: g.evaluate('Promise.race([navigator.serviceWorker.ready.then(r => !!r.active), new Promise(r => setTimeout(() => r(false), 4000))])')
    cek('pwa: halaman sandi sudah bisa dipasang', lambda: (g.goto(pw_alamat), aktif() and g.locator('link[rel=manifest]').count() == 1 and g.locator('link[rel=apple-touch-icon]').count() == 1)[1])
    def masuk_():
        g.fill('#s', SANDI); g.click('form button'); g.wait_for_selector('#baru'); g.reload(); g.wait_for_selector('#baru')
        return aktif() and g.locator('link[rel=manifest]').count() == 1 and g.evaluate('caches.keys().then(async k => (await Promise.all(k.map(async n => (await (await caches.open(n)).keys()).map(r => new URL(r.url).pathname)))).flat())') == ['/putus.html', '/audit', '/qrcode.js']
    cek('pwa: hanya halaman putus dan alat audit kosong yang disimpan di HP', masuk_)
    cek('pwa: sesi habis menampilkan sandi, bukan halaman putus', lambda: (x.clear_cookies(), g.reload(), g.wait_for_selector('#s'), 'tidak bisa dihubungi' not in g.content())[-1])
    def putus_():
        jalan[[i for i, q in enumerate(jalan) if str(pw_data) == q.args_env][0]].kill(); g.wait_for_timeout(500); g.reload(); g.wait_for_selector('h1:has-text("Server tidak bisa dihubungi")')
        return 'Tailscale' in g.content() and g.evaluate('document.documentElement.scrollWidth') <= 375 and not er
    cek('pwa: server mati menampilkan penjelasan', putus_)
    def gerbang():
        # tailscale serve tetap menjawab 502 saat aplikasinya mati
        import http.server as hs
        mati = {'ya': False}; asal = server(tmp / 'pwa2')
        class Antara(hs.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_GET(self):
                if mati['ya']: s_, b_, t_ = 502, b'Bad Gateway', 'text/plain'
                else:
                    s_, b_, h = Klien(asal)('GET', self.path); t_ = h['content-type']
                self.send_response(s_); self.send_header('content-type', t_); self.end_headers(); self.wfile.write(b_)
        sv = hs.ThreadingHTTPServer(('127.0.0.1', 0), Antara); threading.Thread(target=sv.serve_forever, daemon=True).start()
        g.goto(f'http://127.0.0.1:{sv.server_port}/'); ok = aktif(); mati['ya'] = True; g.reload(); g.wait_for_selector('h1:has-text("Server tidak bisa dihubungi")'); sv.shutdown(); return ok
    cek('pwa: jawaban 502 dari perantara juga menampilkan penjelasan', gerbang)
    b.close()

# ---------- halaman tamu di HP ----------
tm = mulai('tamu_hp')
def tamu_():
    v = tm.json('GET', '/api/villa-terjemah')[1]; v.update(waResepsionis='081298760001', telResepsionis='081298760002', menu=[{'kelompok': {'id': 'Minuman', 'en': 'Drinks'}, 'isi': [{'n': {'id': 'Kopi', 'en': 'Coffee'}, 'i': {'id': '', 'en': ''}, 'harga': 15000, 'foto': ''}]}], caraPakai=[{'q': {'id': 'AC', 'en': 'AC'}, 'a': {'id': 'Tekan tombol', 'en': 'Press the button'}, 'foto': ''}]); tm('PUT', '/api/villa-terjemah', v)
    if not tm.json('POST', '/api/villa-terjemah/contoh', {})[1]['berhasil']: raise RuntimeError('contoh gagal')
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome'); x = b.new_context(viewport={'width': 375, 'height': 800}); x.add_cookies([{'name': k_.name, 'value': k_.value, 'url': tm.a} for k_ in tm.kue]); g = x.new_page(); g.set_default_timeout(8000); g.route('https://**', lambda r: r.abort())
        kecil, diam = [], []; lebar = True
        for h in ('', '#menu', '#help', '#howto', '#rules'):
            g.goto(tm.a + '/contoh/villa-terjemah/' + h); g.wait_for_timeout(300); lebar = lebar and g.evaluate('document.documentElement.scrollWidth') <= 375
            r = g.evaluate("""() => { const e = [...document.querySelectorAll('button,.b,#hub a,summary,.kb,#logo')].filter(x => x.offsetParent); return { kecil: e.filter(x => x.getBoundingClientRect().height < 43.5).map(x => x.id || x.textContent.trim().slice(0, 20)), diam: e.filter(x => x.matches('button,.b,#hub a') && !getComputedStyle(x).transitionProperty.split(', ').includes('transform')).map(x => x.id || x.textContent.trim().slice(0, 20)) } }""")
            kecil += r['kecil']; diam += r['diam']
        g.screenshot(path=os.environ.get('FOTO_TAMU') or str(tmp / 'tamu.png')); b.close()
    if kecil or diam or not lebar: raise RuntimeError(f'kecil={sorted(set(kecil))} diam={sorted(set(diam))} lebar={lebar}')
    return True
cek('halaman tamu: sasaran sentuh 44px, respons tekan halus, muat di HP', tamu_)

# ---------- temuan pemeriksaan akhir: pekerjaan yang masih berjalan ----------
ak = mulai('akhir'); ak('POST', '/api/penginapan', {'nama': 'Villa Lain'})
data_ak = lambda slug: ak.json('GET', f'/api/{slug}')[1]
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def baru():
        x = b.new_context(viewport={'width': 375, 'height': 800}); g = x.new_page(); g.set_default_timeout(6000); g.on('dialog', lambda d: d.accept('Villa Terjemah') if d.type == 'prompt' else d.accept())
        g.goto(ak.a); g.fill('#s', SANDI); g.click('form button'); g.wait_for_selector('#daftar'); return x, g
    def buka_villa(g, nama): g.click(f'#daftar button >> text={nama}'); g.wait_for_selector('#tab-isi')
    def lambat(g, akhiran, cara): g.evaluate("([u, c]) => { const asli = window.fetch; window.fetch = (j, a) => String(j).endsWith(u) && (a?.method || 'GET') === c ? new Promise(r => setTimeout(r, 2500)).then(() => asli(j, a)) : asli(j, a) }", [akhiran, cara])
    def lain_lalu_villa(g):
        buka_villa(g, 'Villa Lain'); g.click('#kembali'); g.wait_for_selector('#daftar'); buka_villa(g, 'Villa Terjemah')
    def saat_simpan():
        x, g = baru(); lama = data_ak('villa-lain'); lain_lalu_villa(g); bagian(g, 'dasar'); g.fill('[data-k="waResepsionis"]', '081200000001')
        lambat(g, '/api/villa-terjemah', 'PUT'); g.click('#simpan'); [(g.go_back(), g.wait_for_timeout(150)) for _ in range(3)]; g.wait_for_selector('#status:has-text("Tersimpan")', timeout=8000)
        ok = '#villa-terjemah' in g.url and g.inner_text('#judul') == 'Villa Terjemah' and data_ak('villa-lain') == lama and data_ak('villa-terjemah')['waResepsionis'] == '081200000001'; x.close(); return ok
    cek('akhir: tombol kembali selagi menyimpan tidak menukar data penginapan', saat_simpan)
    def saat_warna():
        x, g = baru(); lain_lalu_villa(g); bagian(g, 'dasar'); g.evaluate("() => { window.warnaFoto = () => new Promise(r => setTimeout(() => r('#228721'), 2000)) }")
        g.set_input_files('[data-foto="sampul"]', hijau); g.wait_for_timeout(700); g.go_back(); g.wait_for_selector('#tab-isi'); g.go_back(); g.wait_for_selector('#daftar'); g.go_back(); g.wait_for_selector('#judul:has-text("Villa Lain")'); g.wait_for_timeout(2000)
        bagian(g, 'dasar'); ok = g.input_value('[data-k="warna"]') != '#228721' and g.inner_text('#status') == ''; x.close(); return ok
    cek('akhir: warna foto yang terlambat tidak pindah ke penginapan lain', saat_warna)
    def warna_gagal():
        x, g = baru(); buka_villa(g, 'Villa Terjemah'); bagian(g, 'dasar'); g.evaluate("() => { window.warnaFoto = () => Promise.reject(Error('memori habis')) }"); v = data_ak('villa-terjemah'); v['warnaManual'] = False; ak('PUT', '/api/villa-terjemah', v); g.reload(); g.wait_for_selector('[data-k="nama"]'); g.evaluate("() => { window.warnaFoto = () => Promise.reject(Error('memori habis')) }")
        g.set_input_files('[data-foto="sampul"]', merah); g.wait_for_selector('#b-dasar .foto img'); g.click('#simpan'); g.wait_for_selector('#status:has-text("Tersimpan")'); ok = not g.evaluate('document.querySelector("#isi").inert') and data_ak('villa-terjemah')['sampul'] != ''; x.close(); return ok
    cek('akhir: warna gagal dihitung, foto tetap terpasang dan bisa disimpan', warna_gagal)
    def sesi_habis():
        x, g = baru(); buka_villa(g, 'Villa Terjemah'); bagian(g, 'dasar'); g.fill('[data-k="waResepsionis"]', '081200000002'); x.clear_cookies(); g.click('#simpan'); g.wait_for_selector('#sesi')
        g.fill('#sesi input', 'salah-sekali'); g.click('#sesi button'); g.wait_for_selector('#sesi:has-text("salah")'); g.fill('#sesi input', SANDI); g.click('#sesi button'); g.wait_for_selector('#sesi', state='detached'); g.click('#simpan'); g.wait_for_selector('#status:has-text("Tersimpan")')
        k_ = Klien(ak.a); k_.masuk(); ok = k_.json('GET', '/api/villa-terjemah')[1]['waResepsionis'] == '081200000002'; x.close(); return ok
    cek('akhir: sesi habis, bisa masuk lagi tanpa meninggalkan isian', sesi_habis)
    ak.masuk()
    def putus_daftar():
        x, g = baru(); buka_villa(g, 'Villa Terjemah'); g.evaluate("() => { window.fetch = () => Promise.reject(Error('putus')) }"); g.click('#kembali'); g.wait_for_selector('#status:has-text("tidak bisa dihubungi")')
        ok = g.is_visible('#kembali') and g.is_visible('#tab-isi') and g.locator('details.bagian').count() == 10 and '#villa-terjemah' in g.url; x.close(); return ok
    cek('akhir: server tak terjangkau, tombol Daftar tidak mengosongkan layar', putus_daftar)
    def saat_hapus():
        x, g = baru(); lain_lalu_villa(g); tab(g, 'tayang'); lambat(g, '/hapus', 'POST'); g.click('#hapus'); g.wait_for_timeout(500); g.go_back(); g.wait_for_timeout(200); g.go_back(); g.wait_for_timeout(200); ok = g.inner_text('#judul') == 'Villa Terjemah'
        g.wait_for_selector('#daftar', timeout=10000); ok = ok and 'sudah dihapus' in g.inner_text('#isi'); x.close(); return ok
    cek('akhir: tombol kembali selagi menghapus ditahan sampai selesai', saat_hapus)
    def saat_contoh():
        x, g = baru(); ak('POST', '/api/penginapan', {'nama': 'Villa Tiga'}); g.reload(); g.wait_for_selector('#daftar'); buka_villa(g, 'Villa Lain'); g.click('#kembali'); g.wait_for_selector('#daftar'); buka_villa(g, 'Villa Tiga'); tab(g, 'lihat')
        lambat(g, '/contoh', 'POST'); g.click('#lihat'); g.wait_for_selector('#status:has-text("Menyiapkan")'); g.go_back(); g.wait_for_timeout(200); g.go_back(); g.wait_for_timeout(200); ok = g.inner_text('#judul') == 'Villa Tiga'; x.close(); return ok
    cek('akhir: tombol kembali selagi membuat contoh ditahan', saat_contoh)
    b.close()

# ---------- daftar contoh yang belum diperiksa ----------
dc = mulai('daftar_contoh')
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); g = b.new_context(viewport={'width': 375, 'height': 800}).new_page(); g.set_default_timeout(6000); er = []; g.on('pageerror', lambda e: er.append(str(e)))
    g.goto(dc.a); g.fill('#s', SANDI); g.click('form button'); g.click('#daftar button >> text=Villa Terjemah'); g.wait_for_selector('#bantu')
    butir = g.locator('#daftar-contoh button')
    cek('daftar contoh: tidak tampil selagi tidak ada contoh', lambda: not g.is_visible('#belum') and butir.count() == 0)
    def lengkap_():
        g.click('#bantu'); g.wait_for_selector('#belum'); g.click('#belum > summary'); n = butir.count()
        return n > 7 and g.inner_text('#sisa').startswith(f'{n} contoh') and butir.first.bounding_box()['height'] >= 44 and g.evaluate('document.documentElement.scrollWidth') <= 375
    cek('daftar contoh: satu baris untuk tiap contoh', lengkap_)
    def lompat():
        t_ = butir.filter(has_text='Aturan').first; t_.click(); g.wait_for_selector('body[data-bagian="aturan"]'); g.wait_for_timeout(300)
        r = g.locator('[data-contoh="aturan.0"]').bounding_box(); return 0 <= r['y'] < 650
    cek('daftar contoh: diketuk membuka bagiannya dan menggulir ke contohnya', lompat)
    def berkurang():
        g.click('[data-contoh="aturan.0"] button'); g.click('#kembali'); g.wait_for_selector('#tab-isi'); n = butir.count()
        return g.inner_text('#sisa').startswith(f'{n} contoh') and g.is_visible('#daftar-contoh') and not er
    cek('daftar contoh: yang sudah diperiksa hilang dari daftar', berkurang)
    b.close()

# ---------- baris isian jadi kartu tertutup ----------
lp = mulai('lipat')
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); g = b.new_context(viewport={'width': 375, 'height': 800}).new_page(); g.set_default_timeout(6000); er = []; g.on('pageerror', lambda e: er.append(str(e)))
    g.goto(lp.a); g.fill('#s', SANDI); g.click('form button'); g.click('#daftar button >> text=Villa Terjemah'); g.wait_for_selector('#bantu'); g.click('#bantu'); g.wait_for_selector('#belum')
    kartu = g.locator('#b-cara details.lipat')
    def tertutup():
        bagian(g, 'cara'); t_ = kartu.first.locator(':scope > summary').inner_text(); n = kartu.count()
        return n > 5 and g.locator('#b-cara details.lipat[open]').count() == 0 and g.input_value('[data-k="caraPakai.0.q.id"]') in t_ and 'periksa' in t_ and not g.is_visible('[data-k="caraPakai.0.a.id"]') and kartu.first.locator(':scope > summary').bounding_box()['height'] >= 48 and g.evaluate('document.documentElement.scrollWidth') <= 375
    cek('kartu baris: tertutup, berjudul isinya, contoh ditandai', tertutup)
    def dibuka_():
        kartu.first.locator(':scope > summary').click(); g.fill('[data-k="caraPakai.0.q.id"]', 'Air hangat'); return g.is_visible('[data-k="caraPakai.0.a.id"]') and 'Air hangat' in kartu.first.locator(':scope > summary').inner_text()
    cek('kartu baris: diketuk terbuka, judul ikut berubah', dibuka_)
    def baru_():
        n = kartu.count(); g.click('[data-tambah="caraPakai"]'); return kartu.count() == n + 1 and g.is_visible(f'[data-k="caraPakai.{n}.q.id"]') and g.is_visible('[data-k="caraPakai.0.a.id"]') and g.locator('#b-cara details.lipat[open]').count() == 2
    cek('kartu baris: baris baru langsung terbuka, yang sedang dibuka tetap terbuka', baru_)
    def lompat_():
        g.click('#kembali'); g.wait_for_selector('#tab-isi'); g.click('#belum > summary'); g.locator('#daftar-contoh button').filter(has_text='Makanan dan minuman').last.click(); g.wait_for_selector('body[data-bagian="menu"]'); g.wait_for_timeout(300)
        return g.locator('#b-menu details.lipat[open]').count() >= 1 and any(0 <= (e.bounding_box() or {'y': -1})['y'] < 700 for e in g.locator('#b-menu [data-contoh]:visible').all()) and not er
    cek('kartu baris: daftar contoh membuka kartunya', lompat_)
    g.screenshot(path=os.environ.get('FOTO_KARTU') or str(tmp / 'kartu_baris.png')); b.close()

# ---------- halaman isian yang ringkas ----------
rk = mulai('ringkas')
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); g = b.new_context(viewport={'width': 375, 'height': 760}).new_page(); g.set_default_timeout(6000); er = []; g.on('pageerror', lambda e: er.append(str(e))); g.on('dialog', lambda d: d.accept())
    g.goto(rk.a); g.fill('#s', SANDI); g.click('form button'); g.click('#daftar button >> text=Villa Terjemah'); g.wait_for_selector('#bantu')
    tinggi = lambda sel: g.locator(sel).first.bounding_box()['height']
    cek('ringkas: kotak bantuan tidak memenuhi layar', lambda: (g.click('#bantu'), g.wait_for_selector('#belum'), tinggi('#bantuan') <= 270)[2])
    def bar_():
        bagian(g, 'aturan'); g.click('#simpan'); g.wait_for_selector('#status:has-text("Tersimpan")'); y = [g.locator(x).bounding_box()['y'] for x in ('#kembali', '#simpan', '#lanjut')]
        return tinggi('#bar') <= 100 and len(set(y)) == 1 and all(tinggi(x) >= 44 for x in ('#kembali', '#simpan', '#lanjut')) and g.evaluate('document.documentElement.scrollWidth') <= 375
    cek('ringkas: tombol bawah satu baris', bar_)
    cek('ringkas: satu aturan tidak makan banyak tempat', lambda: tinggi('#b-aturan .butir') <= 135 and g.get_by_role('textbox', name='Aturan').count() >= 5)
    def inggris():
        a = not g.is_visible('[data-k="aturan.0.en"]') and not g.is_visible('#b-aturan .en >> nth=0'); g.click('#b-aturan .tombol-en'); g.click('#b-aturan .en >> nth=0 >> summary'); b_ = g.is_visible('[data-k="aturan.0.en"]')
        g.click('#b-aturan .tombol-en'); return a and b_ and not g.is_visible('#b-aturan .en >> nth=0')
    cek('ringkas: versi Inggris disembunyikan sampai diminta', inggris)
    def hapus_():
        n = g.locator('#b-aturan .butir').count(); t_ = g.locator('#b-aturan .butir').first.get_by_role('button', name='Hapus'); ok = t_.bounding_box()['width'] >= 44 and t_.bounding_box()['height'] >= 44; t_.click(); return ok and g.locator('#b-aturan .butir').count() == n - 1
    cek('ringkas: hapus satu aturan lewat ikon', hapus_)
    cek('ringkas: foto depan ada di atas data dasar', lambda: (bagian(g, 'dasar'), g.locator('#b-dasar .foto').bounding_box()['y'] < g.locator('[data-k="nama"]').bounding_box()['y'] and not er)[1])
    b.close()

# ---------- batalkan, setujui sekaligus, dan petunjuk langkah ----------
bt = mulai('batal')
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); g = b.new_context(viewport={'width': 375, 'height': 760}).new_page(); g.set_default_timeout(6000); er = []; dl = []; g.on('pageerror', lambda e: er.append(str(e))); g.on('dialog', lambda d: (dl.append(d.message), d.accept()))
    g.goto(bt.a); g.fill('#s', SANDI); g.click('form button'); g.click('#daftar button >> text=Villa Terjemah'); g.wait_for_selector('#bantu'); g.click('#bantu')
    isi_at = lambda: g.eval_on_selector_all('#b-aturan .butir.satu [data-k$=".id"]', 'a => a.map(e => e.value)')
    def batal_():
        bagian(g, 'aturan'); awal = isi_at(); g.locator('#b-aturan .buang').nth(1).click(); tengah = isi_at(); lihat_ = g.is_visible('#batal') and g.locator('#batal button').bounding_box()['height'] >= 44
        g.click('#batal button'); return tengah == awal[:1] + awal[2:] and lihat_ and isi_at() == awal and not g.is_visible('#batal') and not dl
    cek('batalkan: baris yang dihapus kembali ke tempatnya, tanpa pertanyaan', batal_)
    def batal_simpan():
        awal = isi_at(); g.locator('#b-aturan .buang').nth(0).click(); g.click('#simpan'); g.wait_for_selector('#status:has-text("Tersimpan")'); g.click('#batal button'); ok = isi_at() == awal
        g.click('#simpan'); g.wait_for_timeout(100); g.wait_for_selector('#status:has-text("Tersimpan")'); return ok and [x['id'] for x in bt.json('GET', '/api/villa-terjemah')[1]['aturan']] == awal
    cek('batalkan: masih bisa sesudah disimpan', batal_simpan)
    def batal_pindah():
        g.locator('#b-aturan .buang').nth(0).click(); g.click('#batal button'); g.locator('#b-aturan .buang').nth(0).click(); g.click('#kembali'); g.wait_for_selector('#tab-isi'); h = not g.is_visible('#batal'); return h
    cek('batalkan: tawaran hilang sesudah pindah bagian', batal_pindah)
    def batal_dalam():
        bagian(g, 'menu'); k = g.locator('#b-menu .butir.lipat .butir.lipat'); n = k.count(); g.click('#b-menu .butir.lipat >> nth=0 >> summary >> nth=0'); g.click('#b-menu .butir.lipat .butir.lipat >> nth=0 >> summary >> nth=0')
        nama = lambda: g.input_value('[data-k="menu.0.isi.0.n.id"]'); a_ = nama(); k.first.get_by_role('button', name='Hapus').click(); beda_ = nama() != a_; g.click('#batal button'); return beda_ and nama() == a_ and k.count() == n
    cek('batalkan: juga untuk isi menu', batal_dalam)
    def setuju_():
        bagian(g, 'minta'); n = g.locator('#b-minta [data-contoh]:visible').count(); g.click('#b-minta .semua-benar'); nol = g.locator('#b-minta [data-contoh]:visible').count(); s1 = g.is_visible('#b-minta .semua-benar')
        g.click('#batal button'); lagi = g.locator('#b-minta [data-contoh]:visible').count(); g.click('#b-minta .semua-benar'); return n >= 2 and nol == 0 and not s1 and lagi == n
    cek('contoh satu bagian bisa disetujui sekaligus dan dibatalkan', setuju_)
    def maju_():
        tab(g, 'isi'); t_ = g.inner_text('#maju'); w_ = g.get_attribute('#b-minta', 'data-keadaan'), g.get_attribute('#b-cara', 'data-keadaan'); d_ = g.inner_text('#b-dasar > summary small')
        g.click('#terus'); buka_ = g.get_attribute('body', 'data-bagian'); return 'bagian siap' in t_ and w_ == ('siap', 'cek') and 'WhatsApp' in d_ and 'foto' in d_ and buka_ == 'dasar'
    cek('petunjuk: bagian siap dihitung, tombol membawa ke yang belum', maju_)
    def siap_():
        g.fill('[data-k="waResepsionis"]', '081298760001'); g.fill('[data-k="telResepsionis"]', '081298760002'); g.set_input_files('[data-foto="sampul"]', str(foto)); g.wait_for_selector('#b-dasar .foto img'); g.check('[data-k="fotoAsli"]'); g.wait_for_timeout(300); tab(g, 'isi')
        return g.get_attribute('#b-dasar', 'data-keadaan') == 'siap' and g.inner_text('#terus') == 'Lanjutkan: Info menginap' and g.evaluate('document.documentElement.scrollWidth') <= 375 and not er
    cek('petunjuk: data dasar siap setelah WhatsApp dan foto ada', siap_)
    b.close()

# ---------- satu kamar tidak ditanya nomor ----------
sk = mulai('satu_kamar')
def kamar_(daftar):
    v = sk.json('GET', '/api/villa-terjemah')[1]; v.update(waResepsionis='081298760001', telResepsionis='081298760002', kamar=daftar); sk('PUT', '/api/villa-terjemah', v)
    if not sk.json('POST', '/api/villa-terjemah/contoh', {})[1]['berhasil']: raise RuntimeError('contoh gagal')
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome'); x = b.new_context(viewport={'width': 375, 'height': 800}, locale='id-ID'); x.add_cookies([{'name': k_.name, 'value': k_.value, 'url': sk.a} for k_ in sk.kue]); g = x.new_page(); g.set_default_timeout(6000); g.route('https://**', lambda r: r.abort())
        wa = []; g.on('request', lambda q: wa.append(q.url) if q.url.startswith('https://wa.me/') else None)
        g.goto(sk.a + '/contoh/villa-terjemah/#help'); g.wait_for_selector('#mnt button'); ditanya = g.is_visible('#nokamar'); g.click('#mnt button >> nth=0'); g.wait_for_timeout(500); b.close()
    from urllib.parse import unquote
    return ditanya, [unquote(u) for u in wa]
cek('satu kamar: tidak ditanya nomor, pesan tanpa baris kamar', lambda: (lambda d, w: not d and len(w) == 1 and 'Kamar:' not in w[0] and 'Room:' not in w[0])(*kamar_(['Utama'])))
cek('kamar belum didaftar: tidak ditanya nomor', lambda: (lambda d, w: not d and len(w) == 1)(*kamar_([])))
cek('empat kamar: tetap ditanya nomor sebelum mengirim', lambda: (lambda d, w: d and w == [])(*kamar_(['1', '2', '3', '4'])))
# ---------- halaman info tamu mudah dibaca ----------
def info_():
    dw = lambda x: {'id': x, 'en': x, 'otomatis': False}
    v = sk.json('GET', '/api/villa-terjemah')[1]; v['caraPakai'] = [{'q': dw(q_), 'a': dw('Jawabannya.'), 'foto': ''} for q_ in ('Check-in lebih awal atau check-out lebih lambat', 'WiFi lambat atau tidak tersambung', 'Air panas', 'TV')]; v['aturan'] = [dw('Dilarang merokok di kamar')]; sk('PUT', '/api/villa-terjemah', v)
    if not sk.json('POST', '/api/villa-terjemah/contoh', {})[1]['berhasil']: raise RuntimeError('contoh gagal')
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome'); x = b.new_context(viewport={'width': 375, 'height': 800}, locale='id-ID'); x.add_cookies([{'name': k_.name, 'value': k_.value, 'url': sk.a} for k_ in sk.kue]); g = x.new_page(); g.set_default_timeout(6000); g.route('https://**', lambda r: r.abort())
        g.goto(sk.a + '/contoh/villa-terjemah/#guest'); g.wait_for_selector('#lin small'); kotak = g.inner_text('#lin small')
        g.goto(sk.a + '/contoh/villa-terjemah/#info'); g.wait_for_selector('#cp summary'); y = lambda sel: g.locator(sel).first.bounding_box()
        atas = y('#atr')['y'] < y('#cp summary')['y']; judul = g.is_visible('text=Cara pakai >> nth=-1') and g.inner_text('[data-t="cpJ"]') == 'Cara pakai'
        rapat = y('#cp details >> nth=1')['y'] - y('#cp details >> nth=0')['y'] - y('#cp details >> nth=0')['height'] <= 1 and y('#cp summary >> nth=3')['height'] >= 44; b.close()
    return kotak, atas, judul, rapat
hasil_info = info_()
cek('info tamu: kotak depan pendek', lambda: hasil_info[0] == 'TV, Air panas, aturan')
cek('info tamu: aturan di atas, cara pakai berjudul', lambda: hasil_info[1] and hasil_info[2])
cek('info tamu: daftar cara pakai rapat dan mudah ditekan', lambda: hasil_info[3])

# ---------- cepat di HP ----------
cp = mulai('cepat')
nama_foto = cp.json('POST', '/api/villa-terjemah/foto', (lambda: cv2.imencode('.jpg', numpy.random.default_rng(1).integers(0, 255, (1200, 1600, 3), numpy.uint8), [cv2.IMWRITE_JPEG_QUALITY, 70])[1].tobytes())(), {'content-type': 'image/jpeg'})[1]['alamat'].split('/')[-1]
def pasang_sampul():
    v = cp.json('GET', '/api/villa-terjemah')[1]; v['sampul'] = 'assets/foto/' + nama_foto; cp('PUT', '/api/villa-terjemah', v)
pasang_sampul()
F = '/foto/villa-terjemah/' + nama_foto
cek('cepat: foto disimpan di HP, data tidak', lambda: 'immutable' in cp('GET', F)[2]['cache-control'] and cp('GET', '/api/penginapan')[2]['cache-control'] == 'no-store')
cek('cepat: foto kecil yang belum ada dikirim aslinya tanpa disimpan', lambda: (lambda s_, b_, h: s_ == 200 and h['cache-control'] == 'no-store')(*cp('GET', F + '?kecil')))
cek('cepat: kiriman foto kecil yang salah ditolak', lambda: cp('POST', '/api/villa-terjemah/kecil/0000000000000000.jpg', jpg(40, 30), {'content-type': 'image/jpeg'})[0] == 404 and cp('POST', '/api/villa-terjemah/kecil/..%2f..%2fisian.json', jpg(40, 30), {'content-type': 'image/jpeg'})[0] in (400, 404) and cp('POST', '/api/villa-terjemah/kecil/' + nama_foto, b'bukan', {'content-type': 'image/jpeg'})[0] == 400 and cp('POST', '/api/villa-terjemah/kecil/' + nama_foto, b'\xff\xd8' + b'0' * 400_000, {'content-type': 'image/jpeg'})[0] == 413)
def daftar_ringan():
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome'); g = b.new_context(viewport={'width': 375, 'height': 800}).new_page(); g.set_default_timeout(8000)
        g.goto(cp.a); g.fill('#s', SANDI); g.click('form button'); g.wait_for_selector('#daftar img'); f = tmp / 'cepat' / 'villa-terjemah' / 'kecil' / nama_foto
        for _ in range(40):
            if f.exists(): break
            g.wait_for_timeout(200)
        g.reload(); g.wait_for_function('document.querySelector("#daftar img")?.naturalWidth > 0'); w = g.evaluate('document.querySelector("#daftar img").naturalWidth')
        g.click('#daftar button >> nth=0'); g.wait_for_selector('#tab-isi'); malas = g.get_attribute('#b-dasar .foto img', 'loading'); b.close()
    return f.exists() and f.stat().st_size < 150_000 and w == 640 and malas == 'lazy'
cek('cepat: daftar memakai foto kecil, foto di isian dimuat saat dibuka', daftar_ringan)
def padat():
    cp.masuk(); s_, b_, h = cp('GET', '/isian.js', kepala={'accept-encoding': 'gzip'}); import gzip
    return s_ == 200 and h['content-encoding'] == 'gzip' and b'function' in gzip.decompress(b_) and cp('GET', '/isian.js')[2]['content-encoding'] is None
cek('cepat: berkas teks dikirim padat bila browser bisa', padat)

shutil.rmtree(tmp, ignore_errors=True)
print(f"\nJumlah {len(hasil)} | LULUS {hasil.count('LULUS')} | GAGAL {hasil.count('GAGAL')}"); sys.exit(1 if 'GAGAL' in hasil else 0)
