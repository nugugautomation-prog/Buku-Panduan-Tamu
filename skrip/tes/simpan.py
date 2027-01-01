"""Tes penyimpanan alat internal di PC (Tahap 4): dua tab sungguhan, bentrok, dan cadangan.
Jalankan dari folder proyek:  python skrip/tes/simpan.py
Perlu: Python, playwright, Google Chrome.
Dua tab dibuka di browser yang sama, jadi memakai satu localStorage dan kabar perubahan asli dari Chrome.
"tuli" = tab yang tidak menerima kabar dari tab lain, meniru tab yang tertidur atau kabar yang terlambat."""
import json, re, sys, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parents[2]; hasil = []
def cek(nama, fn):
    try: ok, ket = bool(fn()), ''
    except Exception as e: ok, ket = False, f'{type(e).__name__} {str(e).splitlines()[0][:130] if str(e) else ""}'
    hasil.append(ok); print(f"{'LULUS' if ok else 'GAGAL':9}{nama} {ket}")
class H(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(R))); threading.Thread(target=srv.serve_forever, daemon=True).start()
FILE = (R / 'alat-internal/index.html').as_uri(); HTTP = f'http://127.0.0.1:{srv.server_port}/alat-internal/index.html'
TULI = "addEventListener('storage',e=>{if(window.tuli)e.stopImmediatePropagation()},true)"
VA, VB = 'vaaaaaaa1', 'vbbbbbbb2'; v = lambda n, **k: {'nama': n, 'status': 'cek', 'dibuat': '2026-12-01T00:00:00.000Z', 'u': {}, 'd': {}, 'p': {}, 'b': {}, 'k': {}, 'jalur': 'cek', **k}
AWAL = {'v': {VA: v('Vila Aster'), VB: v('Vila Bakung')}, 'saya': 'Penguji'}
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); er = []
    def dua(alamat=FILE, isi=AWAL, n=2):
        c = b.new_context(viewport={'width': 390, 'height': 844}, permissions=['clipboard-read', 'clipboard-write'] if alamat == HTTP else []); c.add_init_script(TULI); c.route('https://**', lambda r: r.abort()); t = []
        for i in range(n):
            g = c.new_page(); g.set_default_timeout(4000); g.on('pageerror', lambda e: er.append(str(e))); g.goto(alamat); 
            if i == 0 and isi is not None: g.evaluate('x=>localStorage.setItem("audit-villa",x)', isi if isinstance(isi, str) else json.dumps(isi)); g.reload()
            g.wait_for_timeout(200); t.append(g)
        return t
    def buka(g, id): g.click(f'#dft [data-id="{id}"]'); g.wait_for_timeout(100); g.evaluate("document.querySelector('#dtl').open=true")
    toko = lambda g: json.loads(g.evaluate('localStorage["audit-villa"]')); isi = lambda g, id=VA: toko(g)['v'].get(id, {}).get('catatan'); tunggu = lambda g: g.wait_for_timeout(250)
    tuli = lambda g, x=True: g.evaluate(f'window.tuli={str(x).lower()}')
    for nm, al in (('file', FILE), ('http', HTTP)):
        print(f'--- Dua tab, dibuka lewat {nm}')
        def beda():
            m, n = dua(al); buka(m, VA); buka(n, VB); m.fill('#e-catatan', 'dari tab 1'); n.fill('#e-catatan', 'dari tab 2'); tunggu(n); m.reload(); tunggu(m); return isi(m) == 'dari tab 1' and isi(m, VB) == 'dari tab 2' and not m.is_visible('#btr') and not n.is_visible('#btr')
        cek('Villa berbeda diubah di dua tab: keduanya tersimpan', beda)
        def ikut():
            m, n = dua(al); buka(m, VA); buka(n, VA); m.fill('#e-catatan', 'baru'); tunggu(n); return n.input_value('#e-catatan') == 'baru' and 'diubah di tab lain' in n.inner_text('#kbr')
        cek('Tab lain ikut memperbarui tampilan dan memberi tahu', ikut)
        def silih():
            m, n = dua(al); buka(m, VA); buka(n, VB); 
            for i in range(25): m.fill('#e-catatan', f'satu {i}'); n.fill('#e-catatan', f'dua {i}')
            tunggu(m); return isi(m) == 'satu 24' and isi(m, VB) == 'dua 24'
        cek('Mengetik bergantian 25 kali: tidak ada yang hilang', silih)
        def serentak():
            m, n = dua(al); buka(m, VA); buka(n, VB); jl = "async x=>{const e=document.querySelector('#e-catatan');for(let i=0;i<200;i++){e.value=x+i;e.dispatchEvent(new Event('input',{bubbles:true}));if(i%5==0)await new Promise(r=>setTimeout(r))}}"
            m.evaluate(f"()=>{{({jl})('satu ')}}"); n.evaluate(f"()=>{{({jl})('dua ')}}"); m.wait_for_timeout(2500); return isi(m) == 'satu 199' and isi(m, VB) == 'dua 199' and not m.is_visible('#btr') and not n.is_visible('#btr')
        cek('Dua tab menulis bersamaan 200 kali: tidak ada yang hilang', serentak)
        def bentrok():
            m, n = dua(al); buka(m, VA); buka(n, VA); tuli(n); m.fill('#e-catatan', 'versi satu'); tunggu(m); n.fill('#e-catatan', 'versi dua'); tunggu(n); return m, n
        cek('Villa yang sama diubah di dua tab: tidak ditimpa, ada peringatan', lambda: (lambda m, n: isi(n) == 'versi satu' and n.is_visible('#btr') and 'catatan' in n.inner_text('#btp') and n.input_value('#e-catatan') == 'versi dua' and 'belum tersimpan' in n.inner_text('#simpan'))(*bentrok()))
        def duaduanya():
            m, n = bentrok(); n.click('#bt2'); tunggu(n); x = [y['catatan'] for y in toko(n)['v'].values() if 'Aster' in y['nama']]; return sorted(x) == ['versi dua', 'versi satu'] and not n.is_visible('#btr')
        cek('Pilih simpan keduanya: dua versi ada', duaduanya)
        def pilih(t, mau):
            m, n = bentrok(); n.click(t); a = n.is_visible('#dlg') and 'tidak bisa dikembalikan' in n.inner_text('#dlg') and isi(n) == 'versi satu'; n.click('#dy'); tunggu(n); return a and isi(n) == mau and n.input_value('#e-catatan') == mau and not n.is_visible('#btr')
        cek('Pilih isi tab ini: dijelaskan dulu, baru mengganti', lambda: pilih('#btm', 'versi dua'))
        cek('Pilih isi tab lain: dijelaskan dulu, baru membuang', lambda: pilih('#btl', 'versi satu'))
        def batal(): m, n = bentrok(); n.click('#btm'); n.keyboard.press('Escape'); tunggu(n); return isi(n) == 'versi satu' and n.is_visible('#btr') and n.input_value('#e-catatan') == 'versi dua'
        cek('Batal memilih: kedua versi masih ada', batal)
        def muat():
            m, n = bentrok(); n.reload(); tunggu(n); return n.is_visible('#btr') and isi(n) == 'versi satu' and n.input_value('#e-catatan') == 'versi dua'
        cek('Dimuat ulang sebelum memilih: perubahan tidak hilang', muat)
        def tutup():
            m, n = bentrok(); c = n.context; n.close(); k = c.new_page(); k.goto(al); tunggu(k); return k.is_visible('#btr') and isi(k) == 'versi satu'
        cek('Tab ditutup sebelum memilih: pilihan muncul di tab baru', tutup)
        def lagi():
            m, n = bentrok(); m.fill('#e-catatan', 'versi tiga'); tunggu(m); n.click('#btm'); n.click('#dy'); tunggu(n); return isi(n) == 'versi tiga' and n.is_visible('#btr') and 'berubah lagi' in n.inner_text('#kbr')
        cek('Tab lain berubah lagi saat memilih: tidak ditimpa', lagi)
        def ketik(): m, n = bentrok(); n.fill('#e-catatan', 'versi dua lanjut'); tunggu(n); return isi(n) == 'versi satu' and n.is_visible('#btr') and (n.reload(), tunggu(n), n.input_value('#e-catatan') == 'versi dua lanjut')[2]
        cek('Terus mengetik saat bentrok: tetap aman', ketik)
        def hapus():
            m, n = dua(al); buka(n, VA); tuli(n); buka(m, VA); m.click('#hapus'); m.click('#dy'); tunggu(m); n.fill('#e-catatan', 'masih perlu'); tunggu(n); a = n.is_visible('#btr') and 'dihapus' in n.inner_text('#btp') and VA not in toko(n)['v']; n.click('#btm'); n.click('#dy'); tunggu(n); return a and isi(n) == 'masih perlu'
        cek('Dihapus di satu tab, diubah di tab lain: ditanya dulu', hapus)
        def tertutup():
            m, n = dua(al); buka(n, VA); buka(m, VA); m.click('#hapus'); m.click('#dy'); tunggu(n); return 'dihapus di tab lain' in n.inner_text('#kbr') and n.locator('#dft [data-id]').count() == 1
        cek('Villa yang sedang dibuka dihapus di tab lain: kembali ke daftar', tertutup)
        def usang():
            m, n = dua(al); buka(m, VA); lama = m.evaluate('localStorage["audit-villa"]'); tuli(m); m.fill('#e-catatan', 'penting'); n.evaluate('x=>localStorage.setItem("audit-villa",x)', lama); m.fill('#e-lokasi', 'Senaru'); tunggu(m); return isi(m) == 'penting'
        cek('Isi lama tertulis kembali oleh tab usang: perubahan baru dipulihkan', usang)
    print('--- Isi simpanan')
    cek('Data lama tanpa nomor versi tetap terbaca', lambda: dua(n=1)[0].locator('#dft [data-id]').count() == 2)
    def rusak():
        g = dua(n=1, isi='{"v":{"rusak"')[0]; a = g.is_visible('#rsk'); g.fill('#namabaru', 'Baru'); g.click('#tambah .b'); tunggu(g); return a and any(k.startswith('audit-villa-rusak-') and '"rusak"' in x for k, x in g.evaluate('Object.entries(localStorage)'))
    cek('Simpanan tidak terbaca: dipindahkan, tidak dihapus', rusak)
    def satu():
        g = dua(n=1, isi={'v': {VA: v('Vila Aster', kirim1='2026-02-31', status='kirim'), VB: v('Vila Bakung')}, 'saya': ''})[0]; a = g.locator('#dft [data-id]').count() == 1 and '2026-02-31' in g.inner_text('#rsl'); buka(g, VB); g.fill('#e-catatan', 'x'); tunggu(g); return a and toko(g)['v'][VA]['kirim1'] == '2026-02-31' and isi(g, VB) == 'x'
    cek('Satu villa rusak: yang lain tetap jalan, yang rusak tidak dihapus', satu)
    def penuh():
        g = dua(n=1)[0]; buka(g, VA); g.evaluate("()=>{Storage.prototype.setItem=()=>{throw new DOMException('x','QuotaExceededError')}}"); g.fill('#e-catatan', 'x'); tunggu(g); return 'Belum tersimpan' in g.inner_text('#simpan') and g.input_value('#e-catatan') == 'x'
    cek('Penyimpanan penuh: diberi tahu, isian tidak hilang', penuh)
    print('--- Cadangan')
    def impor(x, isi=AWAL):
        g = dua(n=1, isi=isi)[0]; g.click('summary:has-text("Cadangan")'); s = g.evaluate('localStorage["audit-villa"]'); g.fill('#tempel', x if isinstance(x, str) else json.dumps(x)); g.click('#pulih'); tunggu(g); return g, s == g.evaluate('localStorage["audit-villa"]')
    B = 'vccccccc3'
    for n, k in (('format lama', {}), ('format baru', {'skema': 2, 'dicadangkan': '2026-12-29T01:00:00.000Z'})):
        def baik(k=k): g, _ = impor({'v': {B: v('Vila Cemara', status='susul', kirim1='2026-12-01', kirim2='2026-12-05')}, 'saya': '', **k}); return toko(g)['v'][B]['kirim2'] == '2026-12-05' and g.locator('#dft [data-id]').count() == 3 and '1 villa dikembalikan' in g.inner_text('#hsl')
        cek(f'Cadangan {n} dengan tanggal benar: masuk', baik)
    cek('Tanggal 29 Februari di tahun kabisat diterima', lambda: B in toko(impor({'v': {B: v('Vila Cemara', kirim1='2028-02-29', status='kirim')}})[0])['v'])
    for n, k, kata in [('29 Februari bukan kabisat', dict(kirim1='2027-02-29', status='kirim'), 'kirim1'), ('bulan 13', dict(kirim2='2026-13-01', kirim1='2026-01-01', status='susul'), 'kirim2'), ('tanggal angka', dict(kirim1=1, status='kirim'), 'kirim1'), ('bentuk 01/02/2026', dict(setuju='01/02/2026'), 'setuju'), ('tanggal wajib kosong', dict(status='kirim'), 'kosong'), ('waktu dibuat rusak', dict(dibuat='kemarin'), 'dibuat'), ('status tidak dikenal', dict(status='entah'), 'status'), ('nama kosong', dict(nama=''), 'nama'), ('bagian u rusak', dict(u=[]), '"u"')]:
        def tolak(k=k, kata=kata): g, utuh = impor({'v': {B: {**v('Vila Cemara'), **k}, 'vddddddd4': v('Vila Dahlia')}}); t = g.inner_text('#hsl'); return utuh and kata in t and 'tidak berubah' in t and (k.get('nama') == '' or 'Vila Cemara' in t) and g.locator('#dft [data-id]').count() == 2
        cek(f'Ditolak seluruhnya, bagian salah disebut: {n}', tolak)
    for n, x in (('teks terpotong', '{"v":{"va'), ('bukan cadangan', '{"a":1}'), ('daftar berupa larik', '{"v":[]}'), ('kosong', ''), ('null', 'null'), ('versi lebih baru', '{"skema":9,"v":{}}'), ('isi villa null', '{"v":{"vccccccc3":null}}')):
        cek(f'Ditolak tanpa mengubah data: {n}', lambda x=x: (lambda g, u: u and 'tidak berubah' in g.inner_text('#hsl'))(*impor(x)))
    cek('Villa yang sudah ada tidak ditimpa cadangan, dan disebut', lambda: (lambda g, u: u and 'Vila Aster' in g.inner_text('#hsl') and 'tidak diubah' in g.inner_text('#hsl'))(*impor({'v': {VA: v('Vila Aster', catatan='lama')}})))
    def bolak():
        g = dua(HTTP, n=1)[0]; g.click('summary:has-text("Cadangan")'); g.click('#cad'); tunggu(g); s = g.evaluate('navigator.clipboard.readText()'); k = impor(s, isi={'v': {}, 'saya': ''})[0]; return json.loads(s)['skema'] == 3 and toko(k)['v'] == AWAL['v']
    cek('Cadangan disalin lalu dikembalikan: isinya sama persis', bolak)
    def ganti():
        g, _ = impor({'v': {VA: v('Vila Aster', catatan='pulih')}}, {'v': {VA: v('Vila Aster', status='x')}, 'saya': ''}); return isi(g) == 'pulih' and not g.is_visible('#rsk') and g.evaluate(f"!!localStorage['audit-villa-rusak-{VA}']")
    cek('Data rusak bisa diganti dari cadangan, salinan rusaknya disimpan', ganti)
    print('--- Mode Claude, dengan database tiruan')
    TIRU = '''(()=>{const D=window.__D=JSON.parse('%s'),dgr=[],snap=()=>({metadata:{},docs:Object.entries(D).filter(([k])=>k.startsWith('villa/')).map(([k,x])=>({id:k.slice(6),data:()=>x}))}),kabari=()=>dgr.forEach(f=>f(snap()));window.__kabari=kabari;
      window.claude={use:async()=>({doc:k=>({get:async()=>({exists:k in D,data:()=>D[k]}),set:async x=>{D[k]=x;kabari()},delete:async()=>{delete D[k];kabari()}}),collection:()=>({get:async()=>snap(),onSnapshot:f=>{dgr.push(f);setTimeout(()=>f(snap()),20)}})})}})()'''
    def claude(db, lokal=None):
        c = b.new_context(viewport={'width': 390, 'height': 844}); c.route('https://**', lambda r: r.abort()); g = c.new_page(); g.set_default_timeout(4000); g.on('pageerror', lambda e: er.append(str(e)))
        if lokal: g.goto(FILE); g.evaluate('x=>localStorage.setItem("audit-villa",x)', json.dumps(lokal))
        g.add_init_script(TIRU % json.dumps(db)); g.goto(FILE); g.wait_for_timeout(300); return g
    def dbsimpan(): g = claude({f'villa/{VA}': v('Vila Aster')}); buka(g, VA); g.fill('#e-catatan', 'ke akun'); g.wait_for_timeout(800); return g.evaluate(f"__D['villa/{VA}'].catatan") == 'ke akun' and 'akun Claude' in g.inner_text('#simpan') and not g.evaluate("localStorage['audit-villa']")
    cek('Isian tersimpan di akun, bukan di browser', dbsimpan)
    cek('Data rusak di akun tidak mengunci daftar', lambda: (lambda g: g.locator('#dft [data-id]').count() == 1 and '2026-02-31' in g.inner_text('#rsl') and g.evaluate(f"__D['villa/{VB}'].kirim1") == '2026-02-31')(claude({f'villa/{VA}': v('Vila Aster'), f'villa/{VB}': v('Vila Bakung', kirim1='2026-02-31')})))
    cek('Data browser dipindah ke akun, lalu simpanan browser dibersihkan', lambda: (lambda g: g.evaluate(f"!!__D['villa/{VA}']&&!!__D['villa/{VB}']&&!localStorage['audit-villa']"))(claude({}, AWAL)))
    cek('Ada data browser yang rusak: simpanan browser tidak dihapus', lambda: (lambda g: g.evaluate(f"!!__D['villa/{VA}']&&!__D['villa/{VB}']") and toko(g)['v'][VB]['kirim1'] == 'x')(claude({}, {'v': {VA: v('Vila Aster'), VB: v('Vila Bakung', kirim1='x')}, 'saya': ''})))
    cek('Isi browser berbeda dari akun: simpanan browser tidak dihapus', lambda: (lambda g: isi(g) == 'di browser' and g.evaluate(f"__D['villa/{VA}'].catatan") is None)(claude({f'villa/{VA}': v('Vila Aster')}, {'v': {VA: v('Vila Aster', catatan='di browser'), VB: v('Vila Bakung')}, 'saya': ''})))
    print('--- Nomor WA calon klien')
    for n, u in (('0811 1111 1111', '6281111111111'), ('+62 811-1111-1111', '6281111111111'), ('0812', None), ('', '')):
        def wa(n=n, u=u): g = dua(n=1)[0]; buka(g, VA); g.fill('#e-wa', n); tunggu(g); h = g.get_attribute('#wa', 'href') or ''; return (u in h if u else '/62' not in h and '0812' not in h) and g.is_visible('#wah') == (u is None)
        cek(f'Nomor "{n}"', wa)
    cek('Tidak ada error JavaScript', lambda: not er or print(er[:3])); b.close()
srv.shutdown(); g = hasil.count(False); print(f'\nJumlah {len(hasil)} | LULUS {len(hasil) - g} | GAGAL {g} | DILEWATI 0'); sys.exit(1 if g else 0)
