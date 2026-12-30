"""Tes catatan instalasi di alat internal (Tahap 5C). Catatannya dibuat oleh generator sungguhan.
Jalankan dari folder proyek:  python skrip/tes/instalasi.py
Perlu: Python, playwright, Pillow, Google Chrome, dan Node.js. Tes aksesibilitas perlu variabel AXE, kalau tidak ada akan DILEWATI."""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from bahan_uji import bahan, klien
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parents[2]; tmp = Path(tempfile.mkdtemp()).resolve(); A = (R / 'alat-internal/index.html').as_uri(); hasil = []; er = []
def cek(nama, fn):
    try: ok, ket = fn(), ''
    except Exception as e: ok, ket = False, f'{type(e).__name__} {str(e).splitlines()[0][:130] if str(e) else ""}'
    st = 'DILEWATI' if ok == 'lewati' else 'LULUS' if ok else 'GAGAL'; hasil.append(st); print(f'{st:9}{nama} {ket}', flush=True)
def gen(b, p, f): return subprocess.run(['node', str(R / 'skrip/buat-klien/buat-klien.mjs'), str(b), '--paket', p, '--tujuan', str(tmp), '--folder', f], capture_output=True, text=True, encoding='utf-8')
F = {}
for k, p in (('A', 'complete'), ('A', 'website_only'), ('B', 'guest_directory_only')): b = tmp / f'bahan-{k}-{p}'; b.mkdir(); bahan(b, k, p); gen(b, p, f'k-{k}-{p}'.lower().replace('_', '-')); F[k, p] = tmp / f'k-{k}-{p}'.lower().replace('_', '-')
C = {k: (f / 'catatan-alat.json').read_text(encoding='utf-8') for k, f in F.items()}; d = klien('A'); d['galeri'][0]['contoh'] = True; b = tmp / 'bahan-gagal'; b.mkdir(); bahan(b, 'A', data=d); GAGAL = gen(b, 'complete', 'k-gagal').stdout.strip().splitlines()[-1]
VA, VB = 'vaaaaaaa1', 'vbbbbbbb2'; v = lambda n, **k: {'nama': n, 'lokasi': '', 'status': 'klien', 'dibuat': '2026-12-01T00:00:00.000Z', 'u': {}, 'd': {}, 'p': {'web': True, 'buku': True}, 'b': {}, 'k': {}, 'catatan': 'catatan lama', 'biaya': 'Rp1', **k}
AWAL = {'v': {VA: v('Vila Angsana Uji'), VB: v('Losmen Beringin Uji', p={'buku': True})}, 'saya': 'Penguji'}
with sync_playwright() as p:
    br = p.chromium.launch(channel='chrome')
    def buka(isi=AWAL, n=1, w=390, warna='light', pra=''):
        c = br.new_context(viewport={'width': w, 'height': 844}, color_scheme=warna); c.route('https://**', lambda r: r.abort()); t = []
        if pra: c.add_init_script(pra)
        for i in range(n):
            g = c.new_page(); g.set_default_timeout(4000); g.on('pageerror', lambda e: er.append(str(e))); g.goto(A)
            if i == 0 and isi: g.evaluate('x=>localStorage.setItem("audit-villa",x)', json.dumps(isi)); g.reload()
            g.wait_for_timeout(200); t.append(g)
        return t if n > 1 else t[0]
    def masuk(g, id=VA): g.click(f'#dft [data-id="{id}"]'); g.wait_for_timeout(100); return g
    def catat(g, t): g.fill('#tins', t); g.click('#cins'); g.wait_for_timeout(150); return g
    toko = lambda g: json.loads(g.evaluate('localStorage["audit-villa"]'))['v']; pesan = lambda g: g.inner_text('#pins'); ins = lambda g, id=VA: toko(g)[id].get('ins', [])
    jc = lambda k, **u: json.dumps({**json.loads(C[k]), **u}); AC = ('A', 'complete')
    print('--- Mencatat')
    def baik():
        g = catat(masuk(buka()), C[AC]); x, y, t = json.loads(C[AC]), ins(g)[0], g.inner_text('#ins'); return not g.is_visible('#dlg') and 'sudah dicatat' in pesan(g) and (y['id'], y['nama'], y['paket'], y['dibuat'], y['versiTemplate'], y['versiGenerator'], y['status'], y['lokasi'], y['qc']) == (x['idInstalasi'], x['nama'], x['paket'], x['dibuat'], x['versiTemplate'], x['versiGenerator'], 'berhasil', str(F[AC]), x['qc']) and all(z in t for z in (x['idInstalasi'], 'Complete', str(F[AC]), 'Lolos, 0 ERROR')) and g.input_value('#tins') == ''
    cek('Catatan dari generator masuk lengkap dan tampil', baik)
    cek('Isi sama dengan manifest', lambda: all((lambda c, m: all(c[x] == m[x] for x in ('idInstalasi', 'nama', 'paket', 'dibuat', 'versiTemplate', 'versiGenerator')))(json.loads(C[k]), json.loads((F[k] / 'manifest.json').read_text(encoding='utf-8'))) for k in F))
    cek('Data lama dan villa lain tidak berubah', lambda: (lambda t: {k: x for k, x in t[VA].items() if k != 'ins'} == AWAL['v'][VA] and t[VB] == AWAL['v'][VB])(toko(catat(masuk(buka()), C[AC]))))
    cek('Tetap ada setelah dimuat ulang', lambda: (lambda g: (g.reload(), g.wait_for_timeout(200), len(ins(g)) == 1 and json.loads(C[AC])['idInstalasi'] in g.inner_text('#ins'))[2])(catat(masuk(buka()), C[AC])))
    cek('ID sama tidak dicatat dua kali', lambda: (lambda g: (catat(g, C[AC]), len(ins(g)) == 1 and 'sudah tercatat' in pesan(g))[1])(catat(masuk(buka()), C[AC])))
    def lintas(): g = catat(masuk(buka()), C[AC]); g.goto(A + '#daftar'); g.wait_for_timeout(150); masuk(g, VB); catat(g, C[AC]); return 'sudah tercatat di Vila Angsana Uji' in pesan(g) and not ins(g, VB) and not g.is_visible('#dlg')
    cek('ID yang tercatat di villa lain ditolak dan disebut di mana', lintas)
    def gagal(): g = catat(masuk(buka()), GAGAL); return ins(g)[0]['status'] == 'gagal' and 'Gagal dibuat' in g.inner_text('#ins') and 'foto' not in ins(g)[0]['lokasi']
    cek('Pembuatan yang gagal bisa dicatat', gagal)
    print('--- Klien dan paket yang benar')
    def beda(id, k, kata):
        g = catat(masuk(buka(), id), C[k]); a = g.is_visible('#dlg') and all(x in g.inner_text('#dlg') for x in kata) and not ins(g, id); g.click('#dn'); g.wait_for_timeout(100); a = a and not ins(g, id) and g.input_value('#tins') != ''; g.click('#cins'); g.click('#dy'); g.wait_for_timeout(150); return a and len(ins(g, id)) == 1
    cek('Nama berbeda: ditanya, batal tidak menyimpan, setuju menyimpan', lambda: beda(VA, ('B', 'guest_directory_only'), ['Losmen Beringin Uji', 'Vila Angsana Uji']))
    cek('Paket berbeda: ditanya', lambda: beda(VA, ('A', 'website_only'), ['Accommodation Website', 'Complete']))
    cek('Paket berbeda tetap ditandai di daftar', lambda: (lambda g: (g.click('#dy'), g.wait_for_timeout(150), 'Berbeda dengan yang disepakati' in g.inner_text('#ins'))[2])(catat(masuk(buka()), C['A', 'website_only'])))
    cek('Paket mengikuti pekerjaan yang dicentang', lambda: (lambda g: ('Complete' in g.inner_text('#ins'), g.uncheck('#p-buku'), g.wait_for_timeout(100), 'Accommodation Website' in g.inner_text('#ins'))[0::3] == (True, True))(masuk(buka())))
    print('--- Menolak isi yang salah')
    for n, t, kata in [('kosong', '', 'Tempel dulu'), ('terpotong', C[AC][:60], 'tidak terbaca'), ('bukan catatan', '{"a":1}', 'bukan catatan'), ('manifest', (F[AC] / 'manifest.json').read_text(encoding='utf-8'), 'manifest.json'), ('null', 'null', 'bukan catatan'), ('skema lebih baru', jc(AC, skema=9), 'lebih baru'), ('ID salah', jc(AC, idInstalasi='abc'), 'ID'), ('paket salah', jc(AC, paket='premium'), 'premium'), ('tanggal tidak ada', jc(AC, dibuat='2026-02-31T00:00:00.000Z'), 'tanggal'), ('versi salah', jc(AC, versiTemplate='x'), 'versiTemplate'), ('berhasil tetapi QC gagal', jc(AC, qc={'status': 'gagal', 'error': 2, 'warning': 0}), 'QC'), ('QC bukan angka', jc(AC, qc={'status': 'lolos', 'error': '0', 'warning': 0}), 'QC'), ('memuat password', jc(AC, catatan='password hosting: ' + 'abc123'), 'password'), ('memuat token', jc(AC, lokasi='C:\\x\\ghp_' + 'a1' * 18), 'token')]:
        cek(f'Ditolak: {n}', lambda t=t, kata=kata: (lambda g: kata in pesan(g) and not ins(g) and toko(g) == AWAL['v'] and not g.is_visible('#dlg'))(catat(masuk(buka()), t)))
    cek('Bagian tidak dikenal tidak disimpan', lambda: (lambda g: len(ins(g)) == 1 and 'TitipanRahasia' not in g.evaluate('JSON.stringify(localStorage)'))(catat(masuk(buka()), jc(AC, titipan='TitipanRahasia', qc={'status': 'lolos', 'error': 0, 'warning': 1, 'x': 'TitipanRahasia'}))))
    cek('Kode HTML di catatan tidak berjalan', lambda: (lambda g: g.evaluate('window.X') is None and '<img' in g.inner_text('#ins'))(catat(masuk(buka()), jc(AC, catatan='<img src=x onerror=window.X=1>', lokasi='C:\\Klien\\"><b>x'))))
    cek('Alamat folder Windows tersimpan utuh', lambda: ins(catat(masuk(buka()), jc(AC, lokasi='D:\\Klien Saya\\klien-a')))[0]['lokasi'] == 'D:\\Klien Saya\\klien-a')
    print('--- Memilih berkas')
    def pilih(*f): g = masuk(buka()); g.set_input_files('#fins', [str(x) for x in f]); g.wait_for_timeout(200); return g
    cek('Pilih catatan saja', lambda: (lambda g: (g.click('#cins'), g.wait_for_timeout(100), len(ins(g)) == 1)[2])(pilih(F[AC] / 'catatan-alat.json')))
    cek('Pilih catatan dan manifest: dicocokkan', lambda: (lambda g: (g.click('#cins'), g.wait_for_timeout(100), ins(g)[0].get('manifest') is True and 'Sudah dicocokkan' in g.inner_text('#ins'))[2])(pilih(F[AC] / 'catatan-alat.json', F[AC] / 'manifest.json')))
    cek('Manifest dari instalasi lain ditolak', lambda: (lambda g: (g.click('#cins'), g.wait_for_timeout(100), 'tidak cocok dengan manifest' in pesan(g) and not ins(g))[2])(pilih(F[AC] / 'catatan-alat.json', F['A', 'website_only'] / 'manifest.json')))
    cek('Manifest saja tidak cukup', lambda: 'tidak cukup' in pesan(pilih(F[AC] / 'manifest.json')))
    print('--- Hapus, cadangan, dan dua tab')
    def hapus(): g = catat(masuk(buka()), C[AC]); g.click('[data-hi]'); a = 'Folder di PC tidak berubah' in g.inner_text('#dlg') and len(ins(g)) == 1; g.click('#dy'); g.wait_for_timeout(150); return a and toko(g)[VA] == AWAL['v'][VA]
    cek('Hapus catatan: ditanya dulu, data lain tetap', hapus)
    def cadangan(isi, awal={'v': {}, 'saya': ''}): g = buka(awal); g.click('summary:has-text("Cadangan")'); g.fill('#tempel', json.dumps(isi)); g.click('#pulih'); g.wait_for_timeout(200); return g
    def bolak(): x = toko(catat(masuk(buka()), C[AC])); return toko(cadangan({'skema': 2, 'v': x, 'saya': 'Penguji'})) == x
    cek('Cadangan membawa catatan instalasi ke perangkat lain', bolak)
    cek('Cadangan lama tanpa catatan instalasi tetap diterima', lambda: toko(cadangan(AWAL)) == AWAL['v'])
    cek('Cadangan dengan catatan instalasi rusak ditolak dan disebut', lambda: (lambda g: 'catatan instalasi nomor 1' in g.inner_text('#hsl') and 'tidak berubah' in g.inner_text('#hsl'))(cadangan({'v': {VA: v('Vila Angsana Uji', ins=[{'id': 'x'}])}})))
    def duaTab(): m, n = buka(n=2); masuk(m); masuk(n, VB); catat(m, C[AC]); catat(n, C['B', 'guest_directory_only']); m.wait_for_timeout(250); return len(ins(m)) == 1 and len(ins(m, VB)) == 1 and not m.is_visible('#btr')
    cek('Dua tab mencatat di villa berbeda: keduanya tersimpan', duaTab)
    TIRU = '''(()=>{const D=window.__D=%s,dgr=[],snap=()=>({metadata:{},docs:Object.entries(D).filter(([k])=>k.startsWith('villa/')).map(([k,x])=>({id:k.slice(6),data:()=>x}))}),kab=()=>dgr.forEach(f=>f(snap()));
      window.claude={use:async()=>({doc:k=>({get:async()=>({exists:k in D,data:()=>D[k]}),set:async x=>{D[k]=x;kab()},delete:async()=>{delete D[k];kab()}}),collection:()=>({get:async()=>snap(),onSnapshot:f=>{dgr.push(f);setTimeout(()=>f(snap()),20)}})})}})()''' % json.dumps({f'villa/{VA}': AWAL['v'][VA]})
    cek('Mode Claude (database tiruan): tersimpan di akun', lambda: (lambda g: (catat(masuk(g), C[AC]), g.wait_for_timeout(800), g.evaluate(f"__D['villa/{VA}'].ins[0].id") == json.loads(C[AC])['idInstalasi'])[2])(buka(None, pra=TIRU)))
    print('--- Tampilan')
    cek('Ada keterangan bahwa folder PC tidak terbaca otomatis', lambda: 'tidak bisa membaca folder di PC' in masuk(buka()).inner_text('#ins'))
    def tampil(w, c): g = catat(masuk(buka(w=w, warna=c)), jc(AC, lokasi='C:\\Users\\Nama Panjang Sekali\\Documents\\klien-hospitality\\klien-vila-angsana-uji')); return g
    cek('Tidak ada geser ke samping di 320, 390, dan 1280', lambda: all(tampil(w, 'light').evaluate('document.documentElement.scrollWidth') <= w for w in (320, 390, 1280)))
    def aks():
        ax = os.environ.get('AXE')
        if not ax: return 'lewati'
        for c in ('light', 'dark'):
            g = tampil(390, c); g.evaluate(Path(ax).read_text()); x = g.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21aa']}).then(r=>r.violations.map(x=>x.id+' '+x.nodes[0].html.slice(0,90)))"); g.locator('#ins').screenshot(path=f'/tmp/ins-{c}.png')
            if x: print(x); return False
        return True
    cek('Aksesibilitas, terang dan gelap', aks); cek('Tidak ada error JavaScript', lambda: not er or print(er[:3])); br.close()
shutil.rmtree(tmp, ignore_errors=True); g = hasil.count('GAGAL'); print(f"\nJumlah {len(hasil)} | LULUS {hasil.count('LULUS')} | GAGAL {g} | DILEWATI {hasil.count('DILEWATI')}"); sys.exit(1 if g else 0)
