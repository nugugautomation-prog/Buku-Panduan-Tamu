"""Tes menu Audit: simpan di home server, server mati, dua perangkat, dan bentrok.
Jalankan dari folder proyek:  python skrip/tes/audit.py
Perlu: Node.js, Python, playwright, Google Chrome."""
import atexit, http.cookiejar, io, json, os, shutil, socket, subprocess, sys, tempfile, threading, time, urllib.error, urllib.request, zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parents[2]; hasil = []; SANDI = 'sandi-uji-panjang'
def cek(nama, fn):
    try: ok, ket = bool(fn()), ''
    except Exception as e: ok, ket = False, f'{type(e).__name__} {(str(e).splitlines() or [""])[0][:140]}'
    hasil.append(ok); print(f"{'LULUS' if ok else 'GAGAL':9}{nama} {ket}", flush=True)
with socket.socket() as s: s.bind(('127.0.0.1', 0)); PORT = s.getsockname()[1]
A = f'http://127.0.0.1:{PORT}'; tmp = Path(tempfile.mkdtemp()); data = tmp / 'data'; data.mkdir(); jalan = []
def hidup():
    p = subprocess.Popen(['node', str(R / 'aplikasi/server.mjs')], env={**os.environ, 'SANDI': SANDI, 'DATA': str(data), 'PORT': str(PORT), 'CF_AKUN': '', 'CF_TOKEN': ''}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8')
    jalan.append(p); assert 'http://' in p.stdout.readline(); threading.Thread(target=lambda: [None for _ in p.stdout], daemon=True).start()
def matikan(): jalan[-1].kill(); jalan[-1].wait()
atexit.register(lambda: ([p.kill() for p in jalan], shutil.rmtree(tmp, ignore_errors=True)))
class Klien:
    def __init__(s): s.o = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def __call__(s, cara, jalur, isi=None, kepala=None):
        h = {**({'content-type': 'application/json'} if isi is not None else {}), **(kepala or {})}
        try:
            with s.o.open(urllib.request.Request(A + jalur, data=None if isi is None else json.dumps(isi).encode(), method=cara, headers=h), timeout=20) as r: return r.status, r.read()
        except urllib.error.HTTPError as e: return e.code, e.read()
    def j(s, *a, **k): c, b = s(*a, **k); return c, json.loads(b)
    def masuk(s): assert s('POST', '/masuk', {'sandi': SANDI})[0] == 204; return s
v = lambda n, **k: {'nama': n, 'status': 'cek', 'dibuat': '2026-12-31T00:00:00.000Z', 'u': {}, 'd': {}, 'jalur': 'audit', **k}
berkas = lambda id: json.loads((data / '_audit' / f'{id}.json').read_text(encoding='utf-8'))
hidup(); luar = Klien(); k = Klien().masuk(); ID = 'vaaaaaaa1'
print('--- Server')
cek('tanpa masuk, data audit ditolak', lambda: luar('GET', '/api-audit')[0] == 401 and luar('PUT', f'/api-audit/{ID}', {'dasar': 0, 'isi': v('X')})[0] == 401)
cek('tanpa masuk, alatnya terbuka tetapi kosong', lambda: (lambda c, b: c == 200 and b'<html lang="id" data-server>' in b)(*luar('GET', '/audit')))
cek('villa disimpan dan dibaca', lambda: k.j('PUT', f'/api-audit/{ID}', {'dasar': 0, 'isi': v('Villa Aster')}) == (200, {'rev': 1}) and k.j('GET', '/api-audit')[1][ID] == {'rev': 1, 'isi': v('Villa Aster')})
cek('versi usang tidak menimpa', lambda: (lambda c, x: c == 409 and x['isi']['nama'] == 'Villa Aster')(*k.j('PUT', f'/api-audit/{ID}', {'dasar': 0, 'isi': v('Lama')})) and berkas(ID)['isi']['nama'] == 'Villa Aster')
cek('kiriman aneh ditolak', lambda: [k('PUT', *x)[0] for x in (('/api-audit/..%2Fx', {'dasar': 0, 'isi': v('X')}), ('/api-audit/abc', {'dasar': 0, 'isi': v('X')}), (f'/api-audit/{ID}', {'dasar': 1, 'isi': [1]}), (f'/api-audit/{ID}', {'dasar': 1, 'isi': {'nama': ' '}}), (f'/api-audit/{ID}', {'isi': v('X')}), ('/api-audit/_saya', {'dasar': 0, 'isi': None}))] == [400, 404, 400, 400, 400, 400])
cek('kiriman dari situs lain ditolak', lambda: k('PUT', f'/api-audit/{ID}', {'dasar': 1, 'isi': v('X')}, {'origin': 'https://jahat.example'})[0] == 403)
cek('dihapus: tanda disimpan, isi terakhir masih bisa diambil', lambda: k.j('PUT', f'/api-audit/{ID}', {'dasar': 1, 'isi': None})[1] == {'rev': 2} and berkas(ID)['isi'] is None and json.loads(next((data / '_audit/_terhapus').glob('*.json')).read_text(encoding='utf-8'))['isi']['nama'] == 'Villa Aster')
def rusak():
    f = data / '_audit/vrusak0001.json'; f.write_text('{rusak', encoding='utf-8'); a = k.j('GET', '/api-audit')[1]['vrusak0001'] == {'rusak': True} and k('PUT', '/api-audit/vrusak0001', {'dasar': 0, 'isi': v('X')})[0] == 422 and f.read_text(encoding='utf-8') == '{rusak'; f.unlink(); return a
cek('berkas rusak disebut dan tidak ditimpa', rusak)
def terpisah():
    assert k('POST', '/api/penginapan', {'nama': 'Audit'})[0] == 201; k('PUT', '/api-audit/vrahasia01', {'dasar': 0, 'isi': v('Villa Rahasia', wa='081299998888')}); d = k.j('GET', '/api/penginapan')[1]; c = k.j('POST', '/api/audit/contoh', {})[1]
    web = b''.join(f.read_bytes() for f in (data / 'audit').rglob('*') if f.is_file()); return [x['slug'] for x in d] == ['audit'] and k.j('GET', '/api/audit')[1]['nama'] == 'Audit' and b'Rahasia' not in web and b'081299998888' not in web
cek('data audit tidak masuk daftar penginapan maupun halaman tamu', terpisah)
cek('data audit ikut cadangan', lambda: '_audit/vrahasia01.json' in zipfile.ZipFile(io.BytesIO(k('GET', '/cadangan.zip')[1])).namelist())
shutil.rmtree(data / '_audit')
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); er = []
    def alat(masuk=True, **o):
        c = b.new_context(viewport={'width': 390, 'height': 844}, **o); c.route('https://**', lambda r: r.abort()); g = c.new_page(); g.set_default_timeout(6000); g.on('pageerror', lambda e: er.append(str(e))); g.goto(A + '/audit'); g.wait_for_timeout(300)
        if masuk: isi_sandi(g)
        return g
    def isi_sandi(g): g.wait_for_selector('#srv:not([hidden])'); g.wait_for_function("document.querySelector('#srvb').textContent==='Masuk'"); g.click('#srvb'); g.fill('#mds', SANDI); g.click('#mdf .b:not(.g)'); g.wait_for_selector('#srv', state='hidden')
    def tambah(g, n): g.goto(A + '/audit#audit'); g.fill('#anb', n); g.click('#atb .b'); g.wait_for_selector('#i-nama')
    beres = lambda g: (g.wait_for_timeout(1100), g.wait_for_selector('#srv', state='hidden'), g.wait_for_timeout(200))
    def sinkron(g): g.evaluate("window.dispatchEvent(new Event('online'))"); g.wait_for_timeout(700)
    di_server = lambda: {json.loads(f.read_text(encoding='utf-8'))['isi']['nama']: f.stem for f in (data / '_audit').glob('v*.json') if json.loads(f.read_text(encoding='utf-8'))['isi']}
    buka = lambda g, n: (g.goto(A + '/audit#audit'), g.wait_for_timeout(200), g.click(f'#adf button:has-text("{n}")'), g.wait_for_selector('#alk button'), g.click('#alk button >> nth=0'))
    print('--- Dua perangkat')
    hp = alat(False)
    cek('belum masuk: bisa dipakai, lalu diminta masuk', lambda: (tambah(hp, 'Villa Senja'), hp.wait_for_function("document.querySelector('#srvt').textContent.includes('1 perubahan menunggu')"))[1] and not (data / '_audit').exists())
    def salah_sandi(): hp.click('#srvb'); hp.fill('#mds', 'salah-sekali'); hp.click('#mdf .b:not(.g)'); hp.wait_for_selector('#mdp:has-text("Kata sandi salah")'); hp.click('#mdb'); return True
    cek('sandi salah disebut', salah_sandi)
    cek('setelah masuk, tersimpan di server', lambda: (isi_sandi(hp), beres(hp))[1] and 'Villa Senja' in di_server())
    pc = alat()
    cek('perangkat lain melihat villa yang sama', lambda: (pc.goto(A + '/audit#audit'), pc.wait_for_selector('#adf button:has-text("Villa Senja")'))[1] is not None)
    def dua_arah(): buka(pc, 'Villa Senja'); pc.fill('#i-lokasi', 'Senggigi'); beres(pc); sinkron(hp); buka(hp, 'Villa Senja'); return hp.input_value('#i-lokasi') == 'Senggigi'
    cek('perubahan di PC sampai ke HP', dua_arah)
    print('--- Server mati')
    hp.evaluate('navigator.serviceWorker.ready'); hp.wait_for_timeout(600); matikan()
    def mati(): hp.goto(A + '/audit#audit'); hp.wait_for_selector('#adf button:has-text("Villa Senja")'); buka(hp, 'Villa Senja'); hp.fill('#i-a-kamar', '6'); hp.wait_for_function("document.querySelector('#srvt').textContent.includes('1 perubahan aman')"); return True
    cek('server mati: Audit tetap terbuka dan mencatat', mati)
    cek('server mati: muat ulang, catatan masih ada', lambda: (hp.reload(), hp.wait_for_timeout(400), hp.input_value('#i-a-kamar') == '6')[-1])
    cek('server mati: halaman Panduan Tamu menawarkan Audit', lambda: (hp.goto(A + '/'), hp.click('a[href="/audit"]'), hp.wait_for_selector('#atb, #alk button', state='attached'))[-1] is not None)
    cek('server mati: PC mengubah villa yang sama', lambda: (pc.fill('#i-a-kamar', '9'), pc.wait_for_timeout(300), True)[-1])
    hidup()
    cek('server hidup lagi: diminta masuk, lalu terkirim', lambda: (sinkron(hp), isi_sandi(hp), beres(hp))[-1] and json.loads((data / '_audit' / f"{di_server()['Villa Senja']}.json").read_text(encoding='utf-8'))['isi']['a']['kamar'] == '6')
    print('--- Bentrok')
    def bentrok(): sinkron(pc); pc.wait_for_selector('#srvb:has-text("Masuk")'); pc.click('#srvb'); pc.fill('#mds', SANDI); pc.click('#mdf .b:not(.g)'); pc.wait_for_selector('#btr:not([hidden])'); t = pc.inner_text('#btr'); return 'di dua tempat' in t and 'perangkat lain' in t and 'tab' not in t
    cek('dua perangkat mengubah villa yang sama: muncul pilihan', bentrok)
    cek('selama belum dipilih, isi server tidak berubah', lambda: (sinkron(pc), json.loads((data / '_audit' / f"{di_server()['Villa Senja']}.json").read_text(encoding='utf-8'))['isi']['a']['kamar'] == '6')[-1])
    def keduanya(): pc.click('#bt2'); beres(pc); d = di_server(); K = lambda n: json.loads((data / '_audit' / f'{d[n]}.json').read_text(encoding='utf-8'))['isi']['a']['kamar']; return K('Villa Senja') == '6' and K('Villa Senja (salinan)') == '9'
    cek('Simpan keduanya: dua-duanya sampai di server', keduanya)
    print('--- Hapus dan kehilangan')
    def hapus(): buka(pc, 'salinan'); pc.goto(A + '/audit#cek'); pc.wait_for_timeout(200); pc.evaluate("document.querySelector('#dtl').open=true"); pc.click('#hapus'); pc.click('#dy'); beres(pc); sinkron(hp); hp.goto(A + '/audit#audit'); hp.wait_for_timeout(300); return list(di_server()) == ['Villa Senja'] and hp.locator('#adf li').count() == 1
    cek('dihapus di PC: hilang juga di HP', hapus)
    cek('data browser dibersihkan: isi kembali dari server, bukan terhapus', lambda: (hp.evaluate('localStorage.clear()'), hp.reload(), sinkron(hp), hp.wait_for_selector('#adf button:has-text("Villa Senja")'), 'Villa Senja' in di_server())[-1])
    cek('folder server kosong: diisi lagi dari HP, HP tidak ikut kosong', lambda: (shutil.rmtree(data / '_audit'), sinkron(hp), beres(hp), 'Villa Senja' in di_server() and hp.locator('#adf li').count() == 1)[-1])
    def halaman(): hp.goto(A + '/'); hp.wait_for_selector('#menu'); a = hp.inner_text('#menu'); hp.screenshot(path=str(tmp / 'daftar.png')); hp.click('#menu a >> nth=1'); hp.wait_for_selector('.ks'); return 'Audit' in a and hp.is_visible('.ks') and hp.evaluate('document.documentElement.scrollWidth') <= 390
    cek('menu: pindah Panduan Tamu dan Audit', halaman)
    if len(sys.argv) > 1: [shutil.copy(tmp / 'daftar.png', sys.argv[1]), hp.screenshot(path=sys.argv[1] + '-audit.png')]
    print('--- Ringkasan panduan')
    def ringkas():
        h = (R / 'alat-internal/index.html').read_text(encoding='utf-8'); kode = h[h.index("const PH='"):h.index('/* Saringan sebelum')] + h[h.index('const RK={'):h.index('/* ---------- PENYIMPANAN')]
        k = json.loads(subprocess.run(['node', '-e', kode + ";console.log(JSON.stringify([Object.keys(SB).join(), Object.keys(RK).join(), RKI.every(x=>SB[x][1].includes('/id/')||SB[x][1].includes('hl=id')), Object.keys(SB).every(x=>RKI.includes(x)||SB[x][1].includes('/en-')), AU.flatMap(x=>x[1]).every(x=>SB[x.d]||['banding','amat'].includes(x.d))]))"], capture_output=True, text=True, encoding='utf-8', check=True).stdout); return k[0] == k[1] and all(k[2:])
    cek('tiap panduan punya ringkasan dan label bahasa yang benar', ringkas)
    def buka_ringkas():
        hp.goto(A + '/audit#audit'); hp.wait_for_timeout(200); buka(hp, 'Villa Senja'); hp.evaluate("document.querySelectorAll('.bl').forEach(e=>e.open=true)"); hp.locator('[data-rk]:visible').first.click() if hp.locator('[data-rk]:visible').count() else (hp.click('#alk button >> nth=1'), hp.evaluate("document.querySelectorAll('.bl').forEach(e=>e.open=true)"), hp.locator('[data-rk]:visible').first.click())
        t = hp.inner_text('#rkd'); u = hp.evaluate("(()=>{const r=document.querySelector('#rkd').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.bottom<=innerHeight})()")
        if len(sys.argv) > 1: hp.screenshot(path=sys.argv[1] + '-rk.png')
        hp.click('#rkt'); return 'Minimal 10 foto' in t and 'bahasa Indonesia' in t and u and not hp.is_visible('#rkd')
    cek('ringkasan terbuka di aplikasi, muat di layar HP, bisa ditutup', buka_ringkas)
    print('--- Buat Panduan Tamu dan tombol ulasan')
    def status(g, s): g.goto(A + '/audit#audit'); g.wait_for_timeout(200); buka(g, 'Villa Senja'); g.goto(A + '/audit#cek'); g.wait_for_selector('#e-status', state='attached'); g.eval_on_selector('#e-status', "(e,s)=>{e.closest('details')&&(e.closest('details').open=true);e.value=s;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}", s); g.wait_for_timeout(500)
    daftar = lambda: {x['nama']: x['slug'] for x in Klien().masuk().j('GET', '/api/penginapan')[1]}
    cek('belum tertarik: tombol panduan belum muncul', lambda: (status(hp, 'kirim'), hp.locator('#pdt').count() == 0)[-1])
    cek('tertarik: tombol muncul', lambda: (status(hp, 'tertarik'), hp.wait_for_selector('[data-pd=buat]'))[-1] is not None)
    def buat(): hp.click('[data-pd=buat]'); batal = 'Villa Senja' not in daftar(); hp.click('#dy'); hp.wait_for_selector('#pdt a'); beres(hp); d = daftar(); i = Klien().masuk().j('GET', '/api/villa-senja')[1]; return batal and d.get('Villa Senja') == 'villa-senja' and i['waResepsionis'] == '' and hp.get_attribute('#pdt a', 'href') == '/#villa-senja' and berkas(di_server()['Villa Senja'])['isi']['pt'] == 'villa-senja'
    cek('dibuat setelah disetujui, nama terisi, nomor WA tidak disalin', buat)
    cek('dimuat ulang: tetap tersambung, tidak ada tombol buat kedua', lambda: (hp.reload(), hp.wait_for_selector('#pdt a'), hp.locator('[data-pd=buat]').count() == 0)[-1])
    if len(sys.argv) > 1: hp.locator('#pdt').scroll_into_view_if_needed(); hp.screenshot(path=sys.argv[1] + '-buat.png')
    def sambung(): Klien().masuk()('POST', '/api/penginapan', {'nama': 'Villa Pagi'}); tambah(hp, 'villa pagi'); hp.evaluate("location.hash='cek'"); hp.wait_for_timeout(300); hp.eval_on_selector('#e-status', "e=>{e.value='klien';e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}"); hp.wait_for_selector('[data-pd^=sambung]'); n = len(daftar()); hp.click('[data-pd^=sambung]'); hp.wait_for_selector('#pdt a'); return len(daftar()) == n
    cek('nama yang sudah ada: ditawari sambung, bukan dibuat dobel', sambung)
    def isian(): hp.click('#pdt a'); hp.wait_for_selector('#b-dasar', state='attached'); hp.goto('about:blank'); hp.goto(A + '/#villa-senja/isi/dasar'); hp.reload(); hp.wait_for_selector('[data-k=ulasanGoogle]'); hp.fill('[data-k=ulasanGoogle]', 'https://g.page/r/Cabc123/review'); hp.click('#simpan'); hp.wait_for_timeout(900); return Klien().masuk().j('GET', '/api/villa-senja')[1]['ulasanGoogle'] == 'https://g.page/r/Cabc123/review'
    cek('link ulasan diisi dari HP dan tersimpan', isian)
    def tamu(link, lama=False):
        q = Klien().masuk(); i = q.j('GET', '/api/villa-senja')[1]; i.update(waResepsionis='081298760001', telResepsionis='081298760002', ulasanGoogle=link)
        if lama: del i['ulasanGoogle']
        assert q('PUT', '/api/villa-senja', i)[0] < 300; r = q.j('POST', '/api/villa-senja/contoh', {})[1]
        if not r['berhasil']: return r['pesan']
        h = {}
        for L in ('id-ID', 'en-US'):
            c = b.new_context(viewport={'width': 375, 'height': 800}, locale=L, storage_state=hp.context.storage_state()); g = c.new_page(); g.on('pageerror', lambda e: er.append(str(e)))
            for s in ('guest', 'info'): g.goto(A + '/contoh/villa-senja/#' + s); g.wait_for_timeout(500); e = g.locator('.uls:visible'); h[L[:2], s] = (e.count() and (e.locator('a').inner_text(), e.locator('a').get_attribute('href')), g.evaluate('document.documentElement.scrollWidth<=innerWidth'))
            if len(sys.argv) > 1 and link and L == 'id-ID': g.goto(A + '/contoh/villa-senja/#guest'); g.wait_for_timeout(400); g.screenshot(path=sys.argv[1] + '-tamu.png', full_page=True)
            c.close()
        return h
    L1 = 'https://g.page/r/Cabc123/review'; h1 = tamu(L1)
    cek('tamu: tombol ulasan di halaman depan dan info, dua bahasa', lambda: h1['id', 'guest'] == (('Beri ulasan di Google', L1), True) and h1['en', 'guest'] == (('Review us on Google', L1), True) and h1['id', 'info'][0] and h1['en', 'info'][0] or print(h1))
    def hal(link):
        tamu(link); c = b.new_context(viewport={'width': 375, 'height': 800}, locale='id-ID', storage_state=hp.context.storage_state()); g = c.new_page(); g.on('pageerror', lambda e: er.append(str(e))); g.goto(A + '/contoh/villa-senja/#ulasan'); g.wait_for_timeout(500)
        if len(sys.argv) > 1 and link: g.screenshot(path=sys.argv[1] + '-ulasan.png')
        r = g.is_visible('#ulg') and (g.inner_text('#pj'), g.get_attribute('#ulg', 'href')), g.is_visible('#hub'); c.close(); return r
    cek('halaman ulasan dari QR: judul dan link benar', lambda: hal(L1) == (('Bagaimana menginapnya?', L1), False))
    cek('halaman ulasan tanpa link: kembali ke halaman depan', lambda: hal('') == (False, True))
    for nm, x in (('kosong', {'link': ''}), ('isian lama tanpa kolom', {'link': '', 'lama': True})): cek(f'tamu: link {nm}, tombol tidak tampil', lambda x=x: (lambda h: isinstance(h, dict) and not any(y[0] for y in h.values()) or print(h))(tamu(**x)))
    for x in ('https://g.page.jahat.example/r/x', 'javascript:alert(1)', 'http://g.page/r/x', 'https://jahat.example/google.com/'): cek(f'link bukan Google ditolak: {x[:34]}', lambda x=x: (lambda h: isinstance(h, list) and 'Link ulasan Google' in h[0] or print(h))(tamu(x)))
    def pisah(): q = Klien().masuk(); a = q.j('POST', '/api/villa-senja/hapus', {'setuju': 'Villa Senja'})[1]['berhasil']; status(hp, 'tertarik'); hp.wait_for_selector('#pdt:has-text("sudah dihapus")'); return a and 'Villa Senja' in di_server()
    cek('panduan dihapus: audit tetap ada dan menyebutnya', pisah)
    def putus(): matikan(); hp.reload(); hp.wait_for_selector('#pdt:has-text("home server menyala")'); return hp.locator('[data-pd=buat]').count() == 0
    cek('server mati: tombol buat diganti keterangan', putus)
    cek('tidak ada galat di halaman', lambda: not er or print(er[:3]))
print(f'\n{sum(hasil)} lulus, {len(hasil) - sum(hasil)} gagal'); sys.exit(not all(hasil))
