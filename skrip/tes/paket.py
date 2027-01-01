"""Tes tiga paket, QR kamar, rujukan berkas, dan isi folder tayang.
Jalankan dari folder proyek:  python skrip/tes/paket.py
Perlu: Python, playwright, Google Chrome. Untuk tes membaca QR: opencv-python.
Penyesuaian Tahap 3: data memakai contoh Villa Kelapa Miring beserta gambar contohnya, dan bagian
data baru (galeri, profil, aturan, transportasi) ikut dihapus di paket ringkas."""
import base64, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parents[2]; CEK = R / 'skrip/cek-data/cek-isi.py'
hasil = []
def cek(nama, fn):
    try: ok, ket = fn(), ''
    except Exception as e: ok, ket = False, str(e).splitlines()[0][:110]
    st = 'DILEWATI' if ok == 'lewati' else 'LULUS' if ok else 'GAGAL'; hasil.append(st); print(f'{st:9}{nama} {ket}')
tmp = Path(tempfile.mkdtemp()); C = R / 'dokumen/contoh-konfigurasi'; S = (C / 'villa-kelapa-miring.js').read_text(encoding='utf-8')
def buang(d, *blok):
    for k in blok:
        n = re.sub(rf'^  {k}: (?:\[.*?^  \]|\{{.*?\}}),?\n', '', d, count=1, flags=re.S | re.M); assert n != d, k; d = n
    return d
def pasang(nama, paket, data=S):
    d = tmp / nama; shutil.copytree(R / 'template', d); [shutil.copy(x, d / ('assets/icons' if x.stem in ('contoh-ikon', 'contoh-logo') else 'assets/foto')) for x in (C / 'foto-contoh').iterdir()]; (d / 'villa.js').write_text(data.replace('paket: "complete"', f'paket: {paket}'), encoding='utf-8'); return d
WEB, TAMU = ('ota', 'kamar', 'fasilitas', 'jarak', 'tanya', 'galeri', 'profil'), ('menuInfo', 'menu', 'wisata', 'penting', 'minta', 'caraPakai', 'darurat', 'aturan', 'transportasi')
F = {'web': pasang('web', '"website_only"'), 'tamu': pasang('tamu', '"guest_directory_only"'), 'lengkap': pasang('lengkap', '"complete"'),
     'web-ringkas': pasang('web-ringkas', '"website_only"', buang(S, *TAMU)), 'tamu-ringkas': pasang('tamu-ringkas', '"guest_directory_only"', buang(S, *WEB)),
     'salah': pasang('salah', '"premium"'), 'kosong': pasang('kosong', '""')}
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def buka(f, h='', w=390):
        g = b.new_context(viewport={'width': w, 'height': 844}, locale='id-ID').new_page(); g.set_default_timeout(4000); g.er = []; g.gagal = []
        g.on('pageerror', lambda e: g.er.append(str(e))); g.route('https://**', lambda r: r.abort()); g.on('requestfailed', lambda q: g.gagal.append(q.url) if q.url.startswith('file:') else None)
        g.goto((F[f] / 'index.html').as_uri() + h); g.wait_for_timeout(150); return g
    link = lambda g: g.eval_on_selector_all('a', "a=>a.filter(x=>x.checkVisibility()).map(x=>x.getAttribute('href'))")
    TH = ('#guest', '#info', '#menu', '#trips', '#help', '#emergency', '#kamar-3')
    for f in ('web', 'web-ringkas'):
        g = buka(f)
        cek(f'{f}: web tampil, tanpa error', lambda: g.is_visible('#web') and g.locator('#kmr article').count() == 3 and not g.er)
        cek(f'{f}: tidak ada link ke Guest Directory', lambda: not set(link(g)) & set(TH) and 'Panduan Tamu' not in g.inner_text('body'))
        cek(f'{f}: alamat Guest Directory tidak bisa dibuka', lambda: all((lambda x: not x.is_visible('#tamu') and x.is_visible('#web') and not x.er)(buka(f, h)) for h in TH))
        cek(f'{f}: pemesanan berjalan', lambda: (g.fill('#masuk', '2027-02-01'), g.fill('#keluar', '2027-02-03'), g.click('#f .b'), '2 malam' in g.inner_text('#isi'))[3])
    for f in ('tamu', 'tamu-ringkas'):
        g = buka(f)
        cek(f'{f}: langsung ke Guest Directory, tanpa error', lambda: g.is_visible('#hub') and not g.is_visible('#web') and not g.er)
        cek(f'{f}: tidak ada link ke web penginapan', lambda: not set(link(g)) & {'#rooms', '#location', '#book'})
        cek(f'{f}: alamat web tidak bisa dibuka', lambda: all((lambda x: not x.is_visible('#web') and x.is_visible('#hub') and not x.er)(buka(f, h)) for h in ('#rooms', '#book', '#location', '#home')))
        cek(f'{f}: lima halaman terbuka', lambda: all((lambda x: x.locator('[data-p]:visible').count() == 1 and not x.er)(buka(f, h)) for h in TH[1:6]))
        cek(f'{f}: nomor kamar dari QR ikut ke pesan', lambda: (lambda x: (x.click('#hub a[href="#help"]'), x.click('#mnt button >> nth=0'), 'Kamar: 3' in x.inner_text('#isi'))[2])(buka(f, '#kamar-3')))
        cek(f'{f}: ganti bahasa', lambda: (g.click('#bhs'), 'Welcome' in g.inner_text('#ps') and g.inner_text('#pj') == 'Villa Kelapa Miring' and not g.er)[1])
    g = buka('lengkap')
    cek('lengkap: web tampil dan ada link Guest Directory', lambda: g.is_visible('#web') and '#guest' in link(g))
    cek('lengkap: pindah ke Guest Directory lalu kembali', lambda: (g.click('nav a[href="#guest"]'), g.wait_for_timeout(100), g.is_visible('#hub') and not g.is_visible('#web'), g.click('nav .nm'), g.wait_for_timeout(100), g.is_visible('#web') and not g.is_visible('#hub'))[2::3] == (True, True))
    for f in ('salah', 'kosong'):
        g = buka(f); cek(f'paket {f}: pesan jelas, bukan paket lain', lambda: 'tidak dikenal' in g.inner_text('#salahpaket') and 'website_only' in g.inner_text('#salahpaket') and not g.er)
    for w in (320, 1280):
        cek(f'tiga paket rapi di lebar {w}', lambda w=w: all(buka(f, '', w).evaluate('document.documentElement.scrollWidth') <= w for f in ('web', 'tamu', 'lengkap')))
    cek('tidak ada berkas lokal yang gagal dimuat', lambda: not any(buka(f).gagal for f in ('web', 'tamu', 'lengkap')))
    # QR: buat di alat internal, baca gambarnya, lalu buka isinya di paket Guest Directory
    g = b.new_context(viewport={'width': 390, 'height': 844}).new_page(); g.set_default_timeout(4000); g.er = []; g.gagal = []; g.on('pageerror', lambda e: g.er.append(str(e))); g.route('https://**', lambda r: r.abort()); g.on('requestfailed', lambda q: g.gagal.append(q.url) if q.url.startswith('file:') else None)
    g.goto((R / 'alat-internal/index.html').as_uri()); g.wait_for_timeout(200); g.fill('#namabaru', 'Villa QR'); g.click('#tambah label:has([value=cek])'); g.click('#tambah .b'); g.click('#dtl summary'); g.select_option('#e-status', 'klien'); g.click('a[href="#kartu"]'); g.fill('#web', 'villa.example'); g.fill('#kmr', '7, Laut'); g.wait_for_timeout(400)
    cek('alat internal: berkas lengkap dan tanpa error', lambda: not g.er and not g.gagal)
    def qr():
        try: import cv2, numpy
        except ImportError: return 'lewati'
        for kamar, tampil in (('7', '7'), ('Laut', 'Laut')):
            g.select_option('#lkmr', kamar); g.wait_for_timeout(300); a = cv2.imdecode(numpy.frombuffer(base64.b64decode(g.get_attribute('#gk', 'src').split(',')[1]), 'uint8'), 1)
            isi = next(x for x in cv2.QRCodeDetector().detectAndDecodeMulti(a)[1] if x.startswith('https://villa.example/#kamar-'))
            x = buka('tamu', isi.split('/')[-1])
            if x.input_value('#nokamar') != tampil or not x.is_visible('#hub'): return False
        return True
    cek('QR kamar terbaca dan membuka kamar yang benar', qr)
# foto di Panduan Tamu (Tahap 1)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    FOTO = 'assets/foto/contoh-kamar.svg'
    isi = S + f"\nfor(const x of [VILLA,VILLA.menu[0].isi[0],VILLA.wisata[0],VILLA.caraPakai[0]]){{}}\nVILLA.contoh=false;VILLA.sampul={{foto:'{FOTO}',contoh:false}};for(const x of [VILLA.menu[0].isi[0],VILLA.wisata[0],VILLA.caraPakai[0]]){{x.foto='{FOTO}';x.contoh=false}}\n"
    d = pasang('foto', '"guest_directory_only"', isi); tanpa = pasang('tanpa-foto', '"guest_directory_only"', S + '\nVILLA.contoh=false;\n')
    def lihat(f, h):
        g = b.new_context(viewport={'width': 375, 'height': 800}, locale='id-ID').new_page(); g.set_default_timeout(4000); g.route('https://**', lambda r: r.abort()); g.goto((f / 'index.html').as_uri() + h); g.wait_for_timeout(200); return g
    for h, sel, nama in (('#guest', '#smp img', 'sampul'), ('#menu', '#mn li img', 'menu'), ('#trips', '#jln article img', 'wisata'), ('#info', '#cp img', 'cara pakai')):
        def tampil(h=h, sel=sel):
            g = lihat(d, h)
            if h == '#info': g.click('#cp summary >> nth=0')
            return g.locator(sel).count() == 1 and g.locator(sel).is_visible() and g.locator(sel).evaluate('i => i.complete && i.naturalWidth > 0') and g.evaluate('document.documentElement.scrollWidth') <= 375
        cek(f'foto {nama} tampil dan rapi di 375', tampil)
    cek('tanpa foto: tidak ada gambar kosong di Panduan Tamu', lambda: all(lihat(tanpa, h).locator('#tamu img, #tamu .tanpafoto').count() == 0 for h in ('#guest', '#info', '#menu', '#trips')))
    def pisah(paket):
        js = "import('./skrip/buat-klien/pisah.mjs').then(m=>console.log(JSON.stringify(m.pisahkan({paket:process.argv[1],nama:'X',sampul:{foto:'assets/a.jpg',contoh:false}}).data)))"
        return subprocess.run(['node', '-e', js, paket], cwd=R, capture_output=True, text=True, encoding='utf-8', check=True).stdout
    for f, nama in ((d, 'berfoto'), (tanpa, 'tanpa foto')):
        def muat(f=f):
            g = b.new_context(viewport={'width': 360, 'height': 700}, locale='id-ID').new_page(); g.set_default_timeout(4000); g.route('https://**', lambda r: r.abort()); g.goto((f / 'index.html').as_uri() + '#kamar-3'); g.wait_for_timeout(300)
            return g.locator('#hub a:visible').count() == 5 and g.locator('#chat').bounding_box()['y'] + g.locator('#chat').bounding_box()['height'] <= 700 and g.locator('#pen').bounding_box()['y'] < g.locator('#chat').bounding_box()['y'] < g.locator('#hub').bounding_box()['y'] and g.inner_text('#pj') == 'Villa Kelapa Miring'
        cek(f'halaman depan {nama}: nama, info penting, dan tombol WhatsApp di layar pertama, menu di bawahnya', muat)
    def chat():
        g = lihat(F['tamu'], '#kamar-3'); g.click('#chat'); t = g.inner_text('#isi'); return 'Kamar: 3' in t and g.locator('#chat').bounding_box()['height'] >= 44
    cek('halaman depan: tombol WhatsApp membawa nomor kamar', chat)
    cek('halaman depan: WhatsApp tanpa nomor kamar minta diisi dulu', lambda: (lambda g: (g.click('#chat'), g.is_visible('#ek') and not g.is_visible('#dlg'))[1])(lihat(F['tamu'], '#guest')))
    def tanpa_nomor():
        x = pasang('tanpa-nomor', '"guest_directory_only"', S + "\nVILLA.contoh=false;VILLA.whatsapp='';VILLA.waResepsionis='';\n"); return lihat(x, '#guest').locator('#chat').is_disabled()
    cek('halaman depan: tanpa nomor resepsionis tombolnya mati', tanpa_nomor)
    def keterangan():
        g = lihat(d, '#guest'); m, w, h = (g.inner_text(f'{x} small') for x in ('#lmn', '#lwt', '#hub a[href="#help"]'))
        return 'pilihan, mulai Rp' in m and 'menit' in w and ',' in h and all(g.inner_text(f'{x} small').strip() for x in ('#lin', '#hub a[href="#emergency"]'))
    cek('menu depan menyebut isinya', keterangan)
    kotak = "els => els.map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width)]; })"
    def empat():
        k = lihat(d, '#guest').eval_on_selector_all('#pen > div', kotak)
        return len(k) == 4 and k[0][1] == k[1][1] < k[2][1] == k[3][1] and k[0][0] == k[2][0] < k[1][0] == k[3][0]
    cek('info penting tampil sebagai 4 kotak, dua per baris', empat)
    def dua():
        k = lihat(d, '#guest').eval_on_selector_all('#hub a', kotak)
        return k[0][1] == k[1][1] < k[2][1] == k[3][1] < k[4][1] and k[0][0] < k[1][0] and k[4][2] > 2 * k[0][2]
    cek('menu depan 2 kolom, yang ganjil selebar penuh', dua)
    def bahasa():
        g = lihat(d, '#guest'); a = g.inner_text('#bhs'), g.inner_text('#bhs [aria-current]'); g.click('#bhs'); b2 = g.inner_text('#bhs'), g.inner_text('#bhs [aria-current]')
        return a == ('ID | EN', 'ID') and b2 == ('ID | EN', 'EN')
    cek('tombol bahasa menulis ID | EN dan menandai yang dipakai', bahasa)
    cek('nama tidak tertulis dua kali di halaman depan', lambda: not lihat(d, '#guest').is_visible('#logo') and lihat(d, '#help').is_visible('#logo') and lihat(F['lengkap'], '#guest').is_visible('#logo'))
    def latar():
        g = lihat(d, '#kamar-3'); h, i = g.locator('.gt').bounding_box(), g.locator('#smp img').bounding_box(); t = g.locator('#pj').bounding_box()
        return abs(h['y'] - i['y']) < 2 and abs(h['height'] - i['height']) < 2 and h['y'] < t['y'] < h['y'] + h['height'] and g.locator('#nokamar').is_visible()
    cek('foto depan jadi latar, nama dan kamar di atasnya', latar)
    def dalam():
        g = lihat(d, '#help'); return g.locator('#smp img:visible').count() == 0 and g.locator('.gt').bounding_box()['height'] - g.evaluate("document.querySelector('#nwa2').offsetHeight") <= 190 and g.inner_text('#pj') == 'Minta bantuan'
    cek('halaman dalam: bagian atas pendek tanpa foto depan', dalam)
    cek('foto makanan kecil di samping nama', lambda: (lambda g: (lambda i, n: i['width'] <= 90 and i['height'] <= 90 and i['x'] + i['width'] <= n['x'])(g.locator('#mn li img').bounding_box(), g.locator('#mn li b').first.bounding_box()))(lihat(d, '#menu')))
    def rusak():
        x = pasang('foto-rusak', '"guest_directory_only"', S + "\nVILLA.contoh=false;VILLA.sampul={foto:'assets/foto/tidak-ada.jpg',contoh:false};\n"); g = lihat(x, '#guest')
        return g.locator('#tamu .tanpafoto, #smp img').count() == 0 and 'berfoto' not in g.get_attribute('.gt', 'class')
    cek('foto depan gagal dimuat: kembali ke tampilan ringkas', rusak)
    sepi = pasang('sepi', '"guest_directory_only"', S + "\nVILLA.caraPakai=[];VILLA.aturan=[];VILLA.fasilitas=[];VILLA.menuInfo={};VILLA.menu=[{kelompok:{en:'Drinks',id:'Minuman'},isi:[{n:{en:'Tea',id:'Teh'},harga:10000}]}];\n")
    def genap():
        k = lihat(sepi, '#guest').eval_on_selector_all('#hub a:not([hidden])', kotak)
        return len(k) == 4 and k[2][1] == k[3][1] and k[2][2] == k[3][2]
    cek('menu depan berjumlah genap: tidak ada yang selebar penuh', lambda: genap())
    cek('keterangan menu dihitung dari isian', lambda: lihat(sepi, '#guest').inner_text('#lmn small') == '1 pilihan, mulai Rp10.000')
    cek('tombol Info disembunyikan bila halamannya kosong', lambda: (lambda g: not g.is_visible('#hub a[href="#info"]') and g.is_visible('#hub a[href="#help"]'))(lihat(sepi, '#guest')))
    cek('menu hanya minuman: judulnya Minuman', lambda: (lambda g: g.inner_text('#pj') == 'Minuman')(lihat(sepi, '#menu')) and lihat(sepi, '#guest').inner_text('#lmn span') == 'Minuman')
    cek('menu campuran: judulnya Makanan dan minuman', lambda: lihat(d, '#menu').inner_text('#pj') == 'Makanan dan minuman')
    cek('tidak ada jarak kosong besar di atas isi halaman', lambda: all((lambda g: g.locator(sel).first.bounding_box()['y'] - (lambda h: h['y'] + h['height'])(g.locator('.gt').bounding_box()) <= 40)(lihat(sepi, h)) for h, sel in (('#menu', '#mn h2'), ('#help', '[data-p="help"] p'))))
    def lebar():
        g = lihat(d, '#guest'); g.set_viewport_size({'width': 1280, 'height': 720}); h = g.locator('#hub').bounding_box(); return h['width'] <= 760 and abs(h['x'] + h['width'] / 2 - 640) < 12
    cek('di layar lebar isi panduan di tengah, tidak melebar', lebar)
    def kurang():
        g = lihat(d, '#menu'); m, t = g.locator('#mn button[data-d="-1"]').first, g.locator('#mn button[data-d="1"]').first; awal = m.is_disabled(); t.click(); sesudah = m.is_disabled(); m.click(); return awal and not sesudah and m.is_disabled()
    cek('tombol kurang mati saat jumlahnya 0', kurang)
    def ditekan():
        g = lihat(d, '#guest'); e = g.locator('#hub a[href="#help"]'); e.hover(); g.mouse.down(); g.wait_for_timeout(250); x = e.evaluate('e => getComputedStyle(e).transform'); g.mouse.up(); return x != 'none'
    cek('tombol memberi tanda saat ditekan', ditekan)
    cek('nama di bilah atas cukup besar untuk jempol', lambda: lihat(d, '#guest').locator('#logo').bounding_box()['height'] >= 44)
    cek('foto depan diberi prioritas muat', lambda: lihat(d, '#guest').get_attribute('#smp img', 'fetchpriority') == 'high')
    cek('daftar minuman memakai ikon gelas, bukan mangkuk', lambda: (lambda a, c: a != c)(lihat(sepi, '#guest').inner_html('#lmn svg'), lihat(d, '#guest').inner_html('#lmn svg')))
    putih = pasang('putih', '"guest_directory_only"', S + "\nVILLA.contoh=false;VILLA.nama='Penginapan Dengan Nama Yang Sangat Panjang Sekali';VILLA.sampul={foto:'assets/foto/putih.svg',contoh:false};\n")
    (putih / 'assets/foto/putih.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4 3"><rect width="4" height="3" fill="#fff"/></svg>', encoding='utf-8')
    def terbaca():
        g = b.new_context(viewport={'width': 320, 'height': 560}, locale='id-ID').new_page(); g.route('https://**', lambda r: r.abort()); g.goto((putih / 'index.html').as_uri() + '#guest'); g.wait_for_timeout(500)
        k = g.locator('#pj').bounding_box(); g.add_style_tag(content='.gt .in>*{visibility:hidden}'); px = g.screenshot(clip={'x': k['x'], 'y': k['y'], 'width': k['width'], 'height': 4})
        t = g.evaluate("async u => { const i = new Image(); i.src = u; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const x = c.getContext('2d'); x.drawImage(i, 0, 0); const d = x.getImageData(0, 0, c.width, c.height).data; let m = 0; for (let n = 0; n < d.length; n += 4) m = Math.max(m, d[n]); return m; }", 'data:image/png;base64,' + __import__('base64').b64encode(px).decode())
        l = ((t / 255 + .055) / 1.055) ** 2.4; return 1.05 / (l + .05) >= 4.5
    cek('nama tetap terbaca di atas foto yang putih semua', terbaca)
    cek('keterangan menu tidak menempel ke judul kelompok', lambda: (lambda g: g.locator('#mn h2').first.bounding_box()['y'] - (lambda m: m['y'] + m['height'])(g.locator('#mi').bounding_box()) >= 16)(lihat(d, '#menu')))
    cek('urutan judul tidak meloncat', lambda: all(lihat(d, h).evaluate("(() => { let a = 0; return [...document.querySelectorAll('h1,h2,h3,h4')].filter(e => e.getClientRects().length).every(e => { const n = +e.tagName[1], ok = n <= a + 1; a = n; return ok; }); })()") for h in ('#guest', '#info', '#menu', '#trips', '#help', '#emergency')))
    def lapang():
        g = lihat(d, '#kamar-3'); h = g.locator('.gt').bounding_box()['height']; g.add_style_tag(content='#smp img{content:url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27/%3E");background:#fff}#nwa2,#nkb{display:none!important}nav,.gt .in>*{visibility:hidden!important}')
        px = g.screenshot(clip={'x': 100, 'y': 80, 'width': 2, 'height': 2}); t = g.evaluate("async u => { const i = new Image(); i.src = u; await i.decode(); const c = document.createElement('canvas'), x = c.getContext('2d'); x.drawImage(i, 0, 0); return x.getImageData(0, 0, 1, 1).data[0]; }", 'data:image/png;base64,' + __import__('base64').b64encode(px).decode())
        return h >= 250 and t >= 150
    cek('foto depan: di atas tulisan tidak digelapkan', lapang)
    cek('tombol WhatsApp dan ikon menu memakai warna penginapan', lambda: (lambda g: g.evaluate("(() => { const w = getComputedStyle(document.querySelector('.gt')).backgroundColor; return getComputedStyle(document.querySelector('#chat')).backgroundColor === w })()"))(lihat(d, '#guest')))
    cek('darurat: satu baris pendek, tidak menenggelamkan menu lain', lambda: (lambda g: g.locator('#hub a[href="#emergency"]').bounding_box()['height'] <= 76)(lihat(d, '#guest')))
    def pesan_():
        g = lihat(d, '#menu'); a_ = g.is_visible('#psl'); g.click('[data-q="0"][data-d="1"]'); k = g.locator('#psl').bounding_box(); t = g.inner_text('#psl'); g.click('#psl'); g.wait_for_timeout(900); p_ = g.locator('#psb').bounding_box()
        return not a_ and k['y'] + k['height'] <= g.viewport_size['height'] and k['height'] >= 44 and '1' in t and 'Rp' in t and p_['y'] < g.viewport_size['height'] - 80
    cek('menu: pesanan yang dipilih selalu terlihat dan membawa ke rinciannya', pesan_)
    cek('halaman dalam: judul bagian tidak lebih besar dari judul halaman', lambda: (lambda g: g.evaluate("(() => { const f = s => parseFloat(getComputedStyle(document.querySelector(s)).fontSize); return f('#atb h2') < f('#pj') })()"))(lihat(d, '#info')))
    cek('paket website_only tidak membawa sampul', lambda: 'sampul' not in pisah('website_only') and 'sampul' in pisah('guest_directory_only'))
    def periksa_bahan():
        x = Path(tempfile.mkdtemp()); shutil.copytree(d / 'assets', x / 'assets'); (x / FOTO).write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4 3"></svg>', encoding='utf-8'); (x / 'villa.js').write_text(isi.replace('paket: "complete"', 'paket: "guest_directory_only"') + "\ndelete VILLA.sampul.contoh;delete VILLA.menu[0].isi[0].contoh;\n", encoding='utf-8')
        o = subprocess.run(['node', str(R / 'skrip/cek-data/cek-klien.mjs'), str(x), '--bahan'], capture_output=True, text=True, encoding='utf-8').stdout
        return all(f'**{k}' in o for k in ('sampul', 'menu 1.1, foto')) and 'belum dipastikan asli' in o
    cek('foto yang belum dipastikan asli ditolak di folder bahan', periksa_bahan)
    b.close()
# folder tayang dan pemeriksa isi
jalan = lambda *a: subprocess.run([sys.executable, str(CEK), *map(str, a)], capture_output=True, text=True, encoding='utf-8')
for f in ('web', 'tamu', 'lengkap'):
    cek(f'folder tayang {f}: hanya index.html, villa.js, dan assets', lambda f=f: {x.name for x in F[f].iterdir()} == {'index.html', 'villa.js', 'assets'} and jalan('--tayang', F[f]).returncode == 0)
def tolak(nama, isi, *a):
    d = Path(tempfile.mkdtemp()); shutil.copytree(R / 'template', d / 't'); (d / 't' / nama).write_text(isi, encoding='utf-8'); o = jalan(*a, d / 't'); return o.returncode == 1 and nama in o.stdout and isi not in o.stdout
cek('pemeriksa menolak alat internal di folder tayang', lambda: tolak('alat.html', (R / 'alat-internal/index.html').read_text(encoding='utf-8'), '--tayang'))
cek('pemeriksa menemukan password', lambda: tolak('a.js', 'const password = "' + 'rahasia' + '123"'))
cek('pemeriksa menemukan token GitHub', lambda: tolak('b.js', 'x="ghp_' + 'a1' * 18 + '"'))
cek('pemeriksa menemukan nomor telepon', lambda: tolak('c.txt', '0812' + '34567890'))
cek('pemeriksa menemukan kode WiFi', lambda: tolak('d.txt', 'WIFI:T:WPA;S:' + 'Villa;P:abcd1234;;'))
cek('lisensi QR lengkap', lambda: all(x in (R / 'alat-internal/LICENSE').read_text() for x in ('Permission is hereby granted', 'Kazuhiko Arase', 'WITHOUT WARRANTY')))
shutil.rmtree(tmp, ignore_errors=True)
print(f"\nJumlah {len(hasil)} | LULUS {hasil.count('LULUS')} | GAGAL {hasil.count('GAGAL')} | DILEWATI {hasil.count('DILEWATI')}"); sys.exit(1 if 'GAGAL' in hasil else 0)
