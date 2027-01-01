"""Tes baseline dari v0.1.0. Hanya membaca aplikasi, tidak mengubahnya.
Penyesuaian Tahap 2: alamat folder, dan P2-07 memakai paket "guest_directory_only"
sebagai pengganti hanyaPanduan. Yang diperiksa tetap sama.
Penyesuaian Tahap 3: data tes memakai dokumen/contoh-konfigurasi/villa-kelapa-miring.js, karena
template/villa.js sekarang placeholder. T07 pindah dari DIKETAHUI ke LULUS (P1-09), karena
ilustrasi tidak lagi tampil di web klien.
Jalankan dari folder proyek:  python skrip/tes/baseline.py
Perlu: Python, paket playwright, dan Google Chrome.
Penyesuaian Tahap 4: nomor tes dipanjangkan (628111 menjadi 628111111111), karena nomor yang
terlalu pendek sekarang ditolak. T01 sampai T06 dan T11 dulu membuktikan masalahnya ADA (DIKETAHUI).
Sekarang skenarionya sama, tetapi yang harus terbukti adalah perbaikannya (LULUS).
LULUS = fitur berjalan. GAGAL = fitur rusak. DIKETAHUI = masalah dari audit, belum diperbaiki."""
import json, re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parents[2]
W = (R / 'template/index.html').as_uri(); A = (R / 'alat-internal/index.html').as_uri(); S = (R / 'dokumen/contoh-konfigurasi/villa-kelapa-miring.js').read_text(encoding='utf-8')
hasil = []
def cek(id, nama, fn, masalah=None):
    """masalah=None: fn harus benar. masalah='T01': fn benar berarti masalah itu MASIH ada."""
    try: ok, ket = bool(fn()), ''
    except Exception as e: ok, ket = False, str(e).splitlines()[0][:90]
    st = ('DIKETAHUI' if ok else 'SUDAH BERUBAH') if masalah else ('LULUS' if ok else 'GAGAL')
    hasil.append((id, nama, st)); print(f'{st:13} {id} {nama} {masalah or ""} {ket}')
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); err = []
    def web(data=S, h='', w=390):
        g = b.new_page(viewport={'width': w, 'height': 844}, locale='id-ID'); g.set_default_timeout(4000); g.er = []; g.wa = []
        g.on('pageerror', lambda e: (g.er.append(str(e)), err.append(str(e)) if data == S else 0))
        def isi(r): r.fulfill(body=data, content_type='text/javascript')
        g.route('**/villa.js', isi); g.route('https://wa.me/**', lambda r: r.abort()); g.route('https://fonts.*/**', lambda r: r.abort())
        g.on('request', lambda q: g.wa.append(q.url) if 'wa.me' in q.url else None)
        g.goto(W + h); g.wait_for_timeout(150); return g
    klien = S.replace('contoh: true', 'contoh: false').replace('  whatsapp: ""', '  whatsapp: "628111111111"').replace('waResepsionis: ""', 'waResepsionis: "628222222222"')
    def tanggal(g, a='2027-02-01', z='2027-02-03'): g.fill('#masuk', a); g.fill('#keluar', z); g.click('#f .b')
    # ---- Produk 1
    g = web()
    cek('P1-01', 'Web, 3 kamar, dan harga tampil', lambda: g.locator('#kmr article').count() == 3 and 'Rp850.000' in g.inner_text('#kmr'))
    cek('P1-02', 'Fasilitas, jarak, dan tanya jawab tampil', lambda: g.locator('#fas li').count() == 8 and g.locator('#jrk div').count() == 4 and g.locator('#faq details').count() == 4)
    cek('P1-03', 'Tanggal terbalik ditolak', lambda: (tanggal(g, '2027-02-03', '2027-02-01'), 'setelah check-in' in g.inner_text('#err'))[1])
    cek('P1-04', 'Tamu melebihi kapasitas kamar ditolak', lambda: (g.select_option('#kamar', '0'), g.select_option('#orang', '4'), tanggal(g), 'maksimal' in g.inner_text('#err'))[3])
    cek('P1-05', 'Pesan pemesanan berisi tanggal dan malam', lambda: (g.select_option('#orang', '2'), tanggal(g), '2 malam' in g.inner_text('#isi'), g.click('#ttp'))[2])
    cek('P1-06', 'Ganti bahasa, isian tetap ada', lambda: (g.click('#bhs'), 'Rooms' in g.inner_text('#rooms h2') and g.input_value('#masuk') == '2027-02-01')[1])
    k = web(klien); tanggal(k); k.wait_for_timeout(150)
    cek('P1-07', 'Pemesanan menuju nomor pemesanan', lambda: k.wa and 'wa.me/628111' in k.wa[0])
    o = web(klien.replace('{ nama: "Agoda", link: "" }', '{ nama: "Agoda", link: "https://www.agoda.com/x" }'))
    cek('P1-08', 'Hanya link OTA yang terisi yang tampil', lambda: o.locator('#ota a').count() == 1 and o.get_attribute('#ota a', 'href') == 'https://www.agoda.com/x')
    # ---- Produk 2
    g = web(h='#kamar-12')
    cek('P2-01', 'QR kamar mengisi nomor kamar', lambda: g.input_value('#nokamar') == '12' and g.is_visible('#hub'))
    for h in ('info', 'menu', 'trips', 'help', 'emergency'):
        cek('P2-02', f'Halaman {h} terbuka dan bisa kembali', lambda h=h: (g.click(f'#hub a[href="#{h}"]'), g.wait_for_timeout(80), g.locator('[data-p]:visible').count() == 1, g.click('#kb'), g.wait_for_timeout(80))[2])
    def pesan():
        g.click('#hub a[href="#menu"]'); g.click('[data-q="0"][data-d="1"]'); g.click('[data-q="0"][data-d="1"]'); g.fill('#alergi', 'kacang'); g.click('#kps'); t = g.inner_text('#isi'); g.click('#ttp')
        return 'Kamar: 12' in t and '2 x Ayam Taliwang' in t and 'Rp130.000' in t and 'kacang' in t
    cek('P2-03', 'Pesanan berisi kamar, total, dan alergi', pesan)
    cek('P2-04', 'Kamar kosong diminta diisi dulu', lambda: (g.fill('#nokamar', ''), g.click('#kps'), g.is_visible('#ek'))[2])
    k = web(klien, '#kamar-3'); k.click('#hub a[href="#help"]'); k.click('#mnt button >> nth=0'); k.wait_for_timeout(150)
    cek('P2-05', 'Permintaan tamu menuju resepsionis', lambda: k.wa and 'wa.me/628222' in k.wa[0] and 'Kamar%3A%203' in k.wa[0])
    k = web(h='#trips'); k.click('[data-w=budaya]')
    cek('P2-06', 'Saringan wisata', lambda: k.locator('#jln article').count() == 2)
    k = web(klien.replace('paket: "complete"', 'paket: "guest_directory_only"'))
    cek('P2-07', 'Guest Directory mandiri tanpa web', lambda: k.is_visible('#hub') and not k.is_visible('#web'))
    for w in (320, 390, 768, 1280):
        cek('UI-01', f'Tidak ada geser ke samping, lebar {w}', lambda w=w: all(web(h=h, w=w).evaluate('document.documentElement.scrollWidth') <= w for h in ('', '#guest', '#menu', '#help')))
    jahat = S.replace('nama: "Villa Kelapa Miring"', 'nama: "<img src=x onerror=window.X=1>"').replace('maps: ""', 'maps: "javascript:window.X=1"')
    k = web(jahat); k.wait_for_timeout(150)
    cek('AM-01', 'Kode berbahaya di data tidak berjalan', lambda: k.evaluate('window.X') is None and k.locator('a[href^=javascript]').count() == 0)
    # ---- Produk 3
    c = b.new_context(viewport={'width': 390, 'height': 844}, accept_downloads=True, permissions=['clipboard-read', 'clipboard-write']); c.route('https://fonts.*/**', lambda r: r.abort())
    g = c.new_page(); g.set_default_timeout(4000); g.on('pageerror', lambda e: err.append(str(e))); g.goto(A); g.wait_for_timeout(200)
    def tambah(n): g.fill('#namabaru', n); g.click('#tambah label:has([value=cek])'); g.click('#tambah .b'); g.wait_for_timeout(100)
    tambah('Villa Tes')
    cek('P3-01', 'Tambah calon klien', lambda: g.inner_text('#cnama') == 'Villa Tes')
    for q, j in (('maps', 'ya'), ('web', 'tidak'), ('telp', 'tidak'), ('ota', 'ya'), ('ulas', 'tidak')): g.click(f'label:has(#u-{q}-{j})')
    g.fill('#sy', 'Penguji')
    cek('P3-02', 'Pesan umpan maksimal dua temuan', lambda: '2. ' in g.inner_text('#psn') and '3. ' not in g.inner_text('#psn'))
    cek('P3-03', 'Rekomendasi mendahulukan web', lambda: g.inner_text('#rkm li b >> nth=0') == 'Buat web villa')
    g.click('[data-a=kirim]')
    cek('P3-04', 'Setelah dikirim, menunggu 4 hari', lambda: 'Tunggu balasan' in g.inner_text('#lanjut h2'))
    g.goto(A + '#daftar'); g.wait_for_timeout(150); tambah('villa-tes')
    cek('P3-05', 'Nama ganda ditolak', lambda: 'sudah ada' in g.inner_text('#pring'))
    g.evaluate("()=>{const o=JSON.parse(localStorage['audit-villa']);Object.values(o.v)[0].kirim1='2026-01-01';localStorage['audit-villa']=JSON.stringify(o)}"); g.reload(); g.wait_for_timeout(200)
    cek('P3-06', 'Pengingat muncul setelah jatuh tempo', lambda: '1 villa' in g.inner_text('#hari'))
    g.click('#dft button'); g.wait_for_timeout(100); g.select_option('#dalam', 'maps'); g.click('label:has(#d-maps0-kurang)')
    cek('P3-07', 'Pesan susulan berisi satu temuan', lambda: 'satu hal lagi' in g.inner_text('#psn'))
    g.click('[data-a=tertarik]'); g.wait_for_timeout(100)
    cek('P3-08', 'Laporan cek lengkap untuk pemilik', lambda: 'HASIL CEK VILLA TES' in g.inner_text('#psn') and 'Saran:' in g.inner_text('#psn'))
    g.click('[data-a=klien]'); g.wait_for_timeout(100)
    cek('P3-09', 'Persetujuan ditahan bila biaya kosong', lambda: (g.click('[data-a=setuju]'), 'belum lengkap' in g.inner_text('#dj'), g.click('#dy'))[1])
    for f, v in (('biaya', 'Rp1'), ('dp', '50%'), ('lama', '7 hari')): g.fill('#h-' + f, v)
    cek('P3-10', 'Rincian pekerjaan dan daftar bahan', lambda: 'RINCIAN PEKERJAAN' in g.inner_text('#psn') and 'masih perlu' in g.inner_text('#psn2'))
    g.click('[data-a=setuju]'); g.wait_for_timeout(100)
    cek('P3-11', 'Langkah kerja terhitung', lambda: (g.locator('[data-c^="k."] >> nth=0').check(), g.inner_text('#lanjut h2').startswith('1 dari'))[1])
    g.click('a[href="#teks"]'); g.wait_for_timeout(100)
    cek('P3-12', 'Lima pesan siap kirim', lambda: g.locator('#tks article').count() == 5)
    g.click('#v-teks .kv'); g.click('a[href="#kartu"]'); g.fill('#web', 'contoh.com'); g.fill('#kmr', '1, 2, Laut'); g.fill('#ssid', 'WiFi'); g.fill('#sandi', 'rahasia-tes'); g.wait_for_timeout(400)
    def unduh(s):
        with g.expect_download() as d: g.click(s)
        return d.value.suggested_filename
    cek('P3-13', 'Unduh kartu QR per kamar', lambda: unduh('#undh') == 'kartu-villa-tes-kamar-1.png')
    cek('P3-14', 'Unduh lembar cetak A4', lambda: unduh('[data-lb="0"]') == 'lembar-cetak-villa-tes-1.png')
    cek('AM-02', 'Password WiFi tidak tersimpan', lambda: 'rahasia-tes' not in g.evaluate('JSON.stringify(localStorage)'))
    g.goto(A + '#daftar'); g.wait_for_timeout(150); g.click('summary:has-text("Cadangan")'); g.click('#cad'); g.wait_for_timeout(100); cad = g.evaluate('navigator.clipboard.readText()')
    g.click('#dft button'); g.click('#dtl summary'); g.click('#hapus'); g.click('#dy'); g.wait_for_timeout(150); kosong = g.locator('#dft [data-id]').count()
    g.fill('#tempel', cad); g.click('#pulih'); g.wait_for_timeout(150)
    cek('P3-15', 'Hapus lalu pulihkan dari cadangan', lambda: kosong == 0 and g.locator('#dft [data-id]').count() == 1)
    cek('UM-01', 'Tidak ada error JavaScript pada pemakaian normal', lambda: not err)
    # ---- Masalah yang sudah diketahui dari audit
    kosongi = S.replace('contoh: true', 'contoh: false')
    cek('T01', 'Satu koma hilang: halaman kosong diganti pesan jelas', lambda: (lambda k: 'belum siap' in k.inner_text('h1') and 'tidak bisa dibaca' in k.inner_text('#salahpaket') and k.locator('form').count() == 0)(web(S.replace('Miring",\n  whatsapp', 'Miring"\n  whatsapp', 1))))
    def t2(): k = web(kosongi); return k.is_disabled('#f .b') and 'belum tersedia' in k.inner_text('#nwa1') and not k.is_visible('#dlg') and not k.wa
    cek('T02', 'Nomor WA kosong: tombol mati dan ada penjelasan, tanpa pesan contoh', t2)
    def t3(): k = web(kosongi.replace('  whatsapp: ""', '  whatsapp: "0811 1111-1111"')); tanggal(k); k.wait_for_timeout(150); return 'wa.me/6281111111111' in k.wa[0]
    cek('T03', 'Nomor 08 diubah ke 62', t3)
    def t4():
        x = b.new_context(); m = x.new_page(); m.goto(A); m.wait_for_timeout(150); m.click('#contoh'); m.wait_for_timeout(100); n = x.new_page(); n.goto(A); n.wait_for_timeout(150); n.click('#dft button')
        m.goto(A + '#daftar'); m.wait_for_timeout(150); m.fill('#namabaru', 'Tab Satu'); m.click('#tambah .b'); m.wait_for_timeout(100); n.click('#dtl summary'); n.fill('#e-catatan', 'x'); n.wait_for_timeout(100)
        s = n.evaluate("localStorage['audit-villa']"); return 'Tab Satu' in s and '"catatan":"x"' in s
    cek('T04', 'Dua tab di PC tidak saling menimpa', t4)
    def t5():
        x = b.new_page(); x.goto(A); x.wait_for_timeout(150); x.click('summary:has-text("Cadangan")'); x.fill('#tempel', json.dumps({'v': {'vabcdef1': {'nama': 'Rusak', 'status': 'kirim', 'kirim1': 1}}})); x.click('#pulih'); x.reload(); x.wait_for_timeout(200); return x.is_visible('#ksg') and '"Rusak"' not in x.evaluate("localStorage['audit-villa']||''")
    cek('T05', 'Cadangan bertanggal rusak ditolak, daftar tetap berjalan', t5)
    cek('T06', 'Blok data yang hilang tidak menimbulkan error', lambda: (lambda k: not k.er and k.locator('#kmr article').count() == 3)(web(re.sub(r'  minta: \[.*?\n  \],\n', '', S, count=1, flags=re.S))))
    cek('P1-09', 'Ilustrasi tidak tampil di web klien (dulu T07)', lambda: web(kosongi).locator('#gbr, #kmr svg').count() == 0 and 'Foto menyusul' in web(kosongi).inner_text('#kmr'))
    cek('T11', 'Tanpa telepon resepsionis tidak ada tombol telepon mati', lambda: not web(kosongi, '#emergency').is_visible('#tr'))
n = lambda s: sum(h[2] == s for h in hasil)
print(f"\nJumlah {len(hasil)} | LULUS {n('LULUS')} | GAGAL {n('GAGAL')} | DIKETAHUI {n('DIKETAHUI')} | SUDAH BERUBAH {n('SUDAH BERUBAH')}")
sys.exit(1 if n('GAGAL') or n('SUDAH BERUBAH') else 0)
