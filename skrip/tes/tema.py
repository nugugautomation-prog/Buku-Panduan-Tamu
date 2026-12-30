"""Tes tema, metadata, galeri, foto gagal, dan keadaan kosong (Tahap 3).
Jalankan dari folder proyek:  python skrip/tes/tema.py
Perlu: Python, playwright, Google Chrome.
Tes aksesibilitas perlu berkas axe.min.js (axe-core). Tunjuk lewat variabel AXE, kalau tidak ada akan DILEWATI.
Penyesuaian Tahap 4: foto dianggap asli hanya bila ditulis contoh: false, jadi dua tes foto asli
sekarang menulisnya. Foto tanpa status diuji di data.py."""
import os, re, shutil, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parents[2]; C = R / 'dokumen/contoh-konfigurasi'
KM, BH, TPL = ((x).read_text(encoding='utf-8') for x in (C / 'villa-kelapa-miring.js', C / 'guesthouse-bukit-hijau.js', R / 'template/villa.js'))
HTML = (R / 'template/index.html').read_text(encoding='utf-8'); hasil = []; tmp = Path(tempfile.mkdtemp()); no = [0]
def cek(nama, fn):
    try: ok, ket = fn(), ''
    except Exception as e: ok, ket = False, f'{type(e).__name__}: {str(e).splitlines()[0][:110]}'
    st = 'DILEWATI' if ok == 'lewati' else 'LULUS' if ok else 'GAGAL'; hasil.append(st); print(f'{st:9}{nama} {ket}')
def ganti(d, a, b): assert a in d, a; return d.replace(a, b, 1)
klien = lambda d: ganti(d, 'contoh: true,', 'contoh: false,')
paket = lambda d, p: ganti(d, 'paket: "complete"', f'paket: "{p}"')
warna = lambda d, **k: re.sub(r'warna: \{.*?\}', 'warna: { ' + ', '.join(f'{a}: "{b}"' for a, b in k.items()) + ' }', d, count=1, flags=re.S)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def buka(d, h='', w=390, bhs='id-ID', tema='light'):
        no[0] += 1; f = tmp / str(no[0]); shutil.copytree(R / 'template', f); (f / 'villa.js').write_text(d, encoding='utf-8')
        for x in (C / 'foto-contoh').iterdir(): shutil.copy(x, f / ('assets/icons' if x.stem in ('contoh-ikon', 'contoh-logo') else 'assets/foto'))
        g = b.new_context(viewport={'width': w, 'height': 844}, locale=bhs, color_scheme=tema).new_page(); g.set_default_timeout(4000); g.er = []; g.minta = []
        g.on('pageerror', lambda e: g.er.append(str(e))); g.on('request', lambda q: g.minta.append(q.url)); g.route('https://**', lambda r: r.abort())
        g.goto((f / 'index.html').as_uri() + h); g.wait_for_timeout(250); return g
    var = lambda g, n: g.evaluate(f"getComputedStyle(document.documentElement).getPropertyValue('{n}').trim()")
    gaya = lambda g, s, k: g.eval_on_selector(s, f"e=>getComputedStyle(e)['{k}']")
    meta = lambda g, n: g.evaluate("n=>document.querySelector(`meta[name='${n}'],meta[property='${n}']`)?.content??null", n)
    kontras = lambda g, s: g.eval_on_selector(s, "e=>{const c=x=>x.match(/[\\d.]+/g).slice(0,3).map(Number).map(v=>(v/=255)<=.03928?v/12.92:((v+.055)/1.055)**2.4),L=x=>{const[r,g,b]=c(x);return .2126*r+.7152*g+.0722*b};let p=e;while(getComputedStyle(p).backgroundColor==='rgba(0, 0, 0, 0)')p=p.parentElement;const a=L(getComputedStyle(e).color),z=L(getComputedStyle(p).backgroundColor);return(Math.max(a,z)+.05)/(Math.min(a,z)+.05)}")
    PK = ('website_only', 'guest_directory_only', 'complete')
    # ---- identitas
    cek('HTML tidak lagi memuat identitas penginapan contoh', lambda: not re.search(r'Kelapa Miring|Lombok|Gili|Bali', HTML))
    cek('Template netral terbuka tanpa error, tiga paket', lambda: all(not buka(paket(TPL, x)).er for x in PK))
    cek('Nama baru muncul di menu, judul, dan kaki halaman', lambda: (lambda g: g.inner_text('#logo') == 'Hotel Uji' == g.inner_text('footer b') and g.title() == 'Hotel Uji')(buka(klien(ganti(TPL, '"Nama Penginapan"', '"Hotel Uji"')))))
    cek('Nama pendek dipakai di menu', lambda: buka(KM).inner_text('#logo') == 'Kelapa Miring')
    # ---- logo dan ikon
    cek('Logo tampil di tiga paket, dengan nama sebagai teks pengganti', lambda: all((lambda g: g.get_attribute('#logo img', 'alt') == 'Guesthouse Bukit Hijau' and g.eval_on_selector('#logo img', 'e=>e.naturalWidth') > 0)(buka(paket(BH, x))) for x in PK))
    cek('Logo rusak kembali menjadi tulisan nama', lambda: buka(ganti(BH, 'contoh-logo.svg', 'tidak-ada.svg')).inner_text('#logo') == 'Bukit Hijau')
    cek('Favicon dari data', lambda: buka(KM).get_attribute('link[rel=icon]', 'href') == 'assets/icons/contoh-ikon.svg' and buka(TPL).locator('link[rel=icon]').count() == 0)
    # ---- warna
    cek('Tanpa warna, tampilan bawaan dipakai', lambda: var(buka(KM), '--sea') == '#0d4a55')
    cek('Warna baru dipakai di tiga paket', lambda: all(var(buka(paket(BH, x)), '--sea') == '#2f4a2c' for x in PK) and gaya(buka(BH), '#book .b', 'backgroundColor') == 'rgb(184, 79, 38)')
    for n, w in (('terang', dict(utama='#ffe066', sekunder='#fff3bf', aksen='#ffd43b', latar='#ffffff', teks='#222222')), ('gelap', dict(utama='#1a1a2e', sekunder='#533483', aksen='#0f3460', latar='#f5f5f5', teks='#111111')), ('sedang', dict(utama='#808080', sekunder='#909090', aksen='#7a7aff', latar='#eeeeee', teks='#333333'))):
        cek(f'Tulisan tetap terbaca di atas warna {n}', lambda w=w: (lambda g, h: min([kontras(g, s) for s in ('#logo', '#book h2', '#book h2+p', '#book .b', '#rooms h2', '#kmr p')] + [kontras(h, s) for s in ('#hub a:nth-child(1)', '#hub a:nth-child(2)', '#hub a:nth-child(3)', '#hub a:nth-child(4)', '#pj', '#ps', '#pen dd')]) >= 4.5)(buka(warna(KM, **w)), buka(warna(KM, **w), '#guest')))
    cek('Warna salah tulis ditolak, dan diberi tahu', lambda: (lambda g: var(g, '--sea') == '#0d4a55' and 'harus seperti' in g.inner_text('#contoh') and not g.er)(buka(warna(KM, utama='biru'))))
    cek('Teks dan latar yang mirip diberi tahu', lambda: 'terlalu mirip' in buka(warna(KM, latar='#ffffff', teks='#dddddd')).inner_text('#contoh'))
    cek('Peringatan tidak tampil ke tamu di mode klien', lambda: not buka(klien(warna(KM, utama='biru'))).is_visible('#contoh'))
    # ---- huruf dan tombol
    cek('Empat pilihan huruf', lambda: all((lambda g: f in gaya(g, 'h2', 'fontFamily') and not g.er)(buka(ganti(KM, 'huruf: "klasik"', f'huruf: "{h}"'))) for h, f in (('klasik', 'Philosopher'), ('modern', 'Outfit'), ('elegan', 'Cormorant'), ('hangat', 'Fraunces'))))
    cek('Tiga bentuk tombol', lambda: all(gaya(buka(ganti(KM, 'tombol: "bulat"', f'tombol: "{t}"')), '#book .b', 'borderTopLeftRadius') == r for t, r in (('bulat', '999px'), ('lembut', '12px'), ('kotak', '2px'))))
    cek('Pilihan tidak dikenal diberi tahu', lambda: 'tidak dikenal' in buka(ganti(KM, 'huruf: "klasik"', 'huruf: "gotik"')).inner_text('#contoh'))
    # ---- metadata
    M = ganti(KM, 'ogGambar: ""', 'ogGambar: "https://contoh.example/og.jpg"')
    cek('Judul dan deskripsi mengikuti data', lambda: (lambda g: g.title() == 'Villa Kelapa Miring, contoh villa pantai' and meta(g, 'description').startswith('Halaman contoh') and meta(g, 'og:title') == g.title() and meta(g, 'og:image') == 'https://contoh.example/og.jpg' and meta(g, 'og:locale') == 'id_ID')(buka(M)))
    cek('Metadata ikut berganti bahasa', lambda: (lambda g: (g.click('#bhs'), g.title() == 'Villa Kelapa Miring, sample beach villa' and meta(g, 'og:locale') == 'en_US' and g.get_attribute('html', 'lang') == 'en')[1])(buka(M)))
    cek('Metadata kosong memakai nama dan ringkas', lambda: (lambda g: g.title() == 'Nama Penginapan' and meta(g, 'description') == 'Satu kalimat tentang penginapan.' and meta(g, 'og:image') is None)(buka(TPL)))
    cek('Judul Guest Directory memakai nama penginapan', lambda: buka(paket(KM, 'guest_directory_only')).title() == 'Panduan Tamu – Villa Kelapa Miring')
    cek('Bahasa utama dipakai bila bahasa HP lain', lambda: buka(BH, bhs='de-DE').get_attribute('html', 'lang') == 'id' and buka(KM, bhs='de-DE').get_attribute('html', 'lang') == 'en')
    # ---- galeri
    cek('Galeri tampil lengkap dan foto termuat', lambda: (lambda g: (g.eval_on_selector('#photos', 'e=>e.scrollIntoView()'), g.wait_for_timeout(1000), g.locator('#gal img').count() == 4 and g.eval_on_selector_all('#gal img', 'a=>a.every(x=>x.naturalWidth>0)'))[2])(buka(KM)))
    cek('Saringan galeri', lambda: (lambda g: (g.click('[data-gj=sekitar]'), g.locator('#gal li').count() == 1)[1])(buka(KM)))
    def besar():
        g = buka(KM); g.click('[data-gi="0"]'); a = g.inner_text('#lbk'); g.click('#lbn'); c = g.inner_text('#lbk'); g.keyboard.press('ArrowLeft'); d = g.inner_text('#lbk'); g.keyboard.press('Escape'); return a == d == 'Kamar Laut (1/4)' and c == 'Kolam renang (2/4)' and not g.is_visible('#lb')
    cek('Foto besar: keterangan, berikutnya, panah, dan Escape', besar)
    cek('Tanda contoh ada di setiap gambar contoh', lambda: (lambda g: g.locator('#gal .cap').count() == 4 and g.locator('#kmr .cap').count() == 3 and g.is_visible('#hcap'))(buka(KM)))
    cek('Tanda contoh tetap ada di mode klien', lambda: buka(klien(KM)).locator('#gal .cap').count() == 4)
    cek('Foto asli tidak diberi tanda contoh', lambda: buka(klien(KM.replace('contoh: true, ket', 'contoh: false, ket'))).locator('#gal .cap').count() == 0)
    cek('Galeri kosong: penjelasan dan tombol WA', lambda: (lambda g: 'sedang disiapkan' in g.inner_text('#gks') and (g.click('#gkb'), 'foto terbaru' in g.inner_text('#isi'))[1])(buka(BH)))
    cek('Tanpa bagian galeri: tidak ada judul atau menu Foto', lambda: (lambda g: not g.is_visible('#photos') and not g.is_visible('nav [href="#photos"]') and not g.er)(buka(re.sub(r'  galeri: \[.*?\n  \],\n', '', KM, count=1, flags=re.S), w=1100)))
    def rusak():
        g = buka(klien(ganti(ganti(ganti(KM, 'contoh-kolam.svg', 'hilang.svg'), 'foto: "", gambar: "laut"', 'foto: "assets/foto/hilang2.jpg"'), 'fotoUtama: ""', 'fotoUtama: "assets/foto/hilang3.jpg"')))
        g.eval_on_selector('#photos', 'e=>e.scrollIntoView()'); g.wait_for_timeout(300); g.click('[data-gi="1"]'); g.wait_for_timeout(150)
        return g.locator('#gal .tanpafoto').count() == 1 and 'tidak bisa dimuat' in g.inner_text('#kmr') and 'tidak bisa dimuat' in g.inner_text('#lbf') and g.locator('.hero.polos').count() == 1 and not g.er
    cek('Foto gagal dimuat: kamar, galeri, foto besar, dan foto utama', rusak)
    cek('Kamar tanpa foto di mode klien: Foto menyusul', lambda: buka(klien(KM)).inner_text('#kmr').count('Foto menyusul') == 3)
    cek('Foto utama asli tampil', lambda: (lambda g: g.eval_on_selector('.hero.foto img.pic', 'e=>e.naturalWidth') > 0 and not g.is_visible('#hcap'))(buka(klien(ganti(KM, 'fotoUtama: ""', 'fotoUtama: { foto: "assets/foto/contoh-pantai.svg", contoh: false }')))))
    # ---- keadaan kosong dan data baru
    def kosong():
        d = KM
        for k in ('kamar', 'jarak', 'tanya'): d = re.sub(rf'  {k}: \[.*?\n  \],', f'  {k}: [\n  ],', d, count=1, flags=re.S)
        g = buka(d, w=1100); return not any(g.is_visible(x) for x in ('#rooms', '#location', '#faqs', 'nav [href="#rooms"]', 'nav [href="#location"]')) and not g.er
    cek('Bagian kosong tidak meninggalkan judul atau menu', kosong)
    def hub(g): return g.evaluate("()=>{const a=[...document.querySelectorAll('#hub a')].filter(x=>x.checkVisibility()).map(x=>x.getBoundingClientRect()),k=document.querySelector('#hub').getBoundingClientRect(),b={};a.forEach(x=>(b[Math.round(x.top)]??=[]).push(x));return Object.values(b).every(z=>Math.abs(Math.max(...z.map(x=>x.right))-k.right)<2)}")
    buang = lambda d, *k: [d := re.sub(rf'  {x}: \[.*?\n  \],\n', '', d, count=1, flags=re.S) for x in k][-1]
    cek('Tombol Panduan Tamu tidak berlubang saat menu atau wisata kosong', lambda: all(hub(buka(d, '#guest', w)) for d in (KM, buang(KM, 'menu'), buang(KM, 'menu', 'wisata', 'transportasi')) for w in (390, 1280)))
    cek('Profil tampil bila diisi, hilang bila kosong', lambda: buka(KM).is_visible('#about') and not buka(BH).is_visible('#about'))
    cek('Aturan dan fasilitas di Panduan Tamu', lambda: (lambda g: 'Merokok hanya' in g.inner_text('#atr') and g.locator('#fst li').count() == 8)(buka(KM, '#info')))
    cek('Transportasi: harga dan pesan ke resepsionis', lambda: (lambda g: 'Rp80.000' in g.inner_text('#trs') and (g.fill('#nokamar', '5'), g.click('#trs .b >> nth=0'), 'Kamar: 5' in g.inner_text('#isi') and 'Sewa motor' in g.inner_text('#isi'))[2])(buka(KM, '#trips')))
    cek('Harga angka dan harga tulisan sama-sama bisa', lambda: 'Mulai Rp500 ribu' in buka(ganti(KM, 'harga: 850000', 'harga: "Mulai Rp500 ribu"')).inner_text('#kmr') and 'Rp600.000' in buka(KM).inner_text('#kmr'))
    cek('Paket Guest Directory tidak meminta foto galeri', lambda: not any('contoh-k' in u or 'contoh-p' in u or 'contoh-h' in u for u in buka(paket(KM, 'guest_directory_only')).minta))
    cek('Data tema berbahaya tidak berjalan', lambda: (lambda g: g.evaluate('window.X') is None)(buka(ganti(ganti(ganti(KM, 'logo: ""', 'logo: "x\\" onerror=\\"window.X=1"'), 'namaPendek: "Kelapa Miring"', 'namaPendek: "<img src=x onerror=window.X=1>"'), 'en: "The pool"', 'en: "<img src=x onerror=window.X=1>"'), bhs='en-US')))
    def lama():
        import subprocess
        o = subprocess.run(['git', '-C', str(R), 'show', 'v0.2.0:template/villa.js'], capture_output=True, text=True, encoding='utf-8')
        if o.returncode: return 'lewati'
        return all((lambda g: not g.er and g.title().endswith('Villa Kelapa Miring') and g.locator('.tanpafoto').count() == 0)(buka(paket(o.stdout, x))) for x in PK) and 'Rp850.000' in buka(o.stdout).inner_text('#kmr') and not buka(o.stdout).is_visible('#photos')
    cek('villa.js versi 0.2.0 tetap bisa dipakai', lama)
    # ---- layar dan aksesibilitas
    for w in (320, 390, 768, 1280): cek(f'Tidak ada geser ke samping, lebar {w}', lambda w=w: all(buka(d, h, w).evaluate('document.documentElement.scrollWidth') <= w for d in (KM, BH, TPL) for h in ('', '#info', '#trips')))
    cek('Tombol dan link utama minimal 44 piksel', lambda: all(g.eval_on_selector_all('main button,main .b,nav button,#hub a', 'a=>a.filter(x=>x.checkVisibility()&&x.getBoundingClientRect().height<43.5).length') == 0 for g in (buka(KM), buka(KM, '#guest'), buka(KM, '#menu'), buka(KM, '#trips'), buka(BH))))
    def axe():
        f = os.environ.get('AXE')
        if not f: return 'lewati'
        js = Path(f).read_text(encoding='utf-8'); n = 0
        for d in (KM, BH, TPL):
            for t in ('light', 'dark'):
                for h in ('', '#guest', '#info', '#menu', '#trips', '#help', '#emergency'):
                    g = buka(d, h, tema=t); g.evaluate(js); v = g.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21aa']}).then(r=>r.violations.map(x=>x.id+' '+x.nodes.length+' '+x.nodes[0].target+' '+(x.nodes[0].any[0]?.message||'')))"); n += 1
                    if v: print('   axe', t, h, v); return False
        print(f'   axe: {n} tampilan diperiksa'); return True
    cek('Aksesibilitas otomatis, terang dan gelap', axe)
shutil.rmtree(tmp, ignore_errors=True)
print(f"\nJumlah {len(hasil)} | LULUS {hasil.count('LULUS')} | GAGAL {hasil.count('GAGAL')} | DILEWATI {hasil.count('DILEWATI')}"); sys.exit(1 if 'GAGAL' in hasil else 0)
