"""Cari kemungkinan rahasia dan data pribadi di dalam berkas.

  python skrip/cek-data/cek-isi.py                     periksa seluruh proyek sebelum commit
  python skrip/cek-data/cek-isi.py --tayang FOLDER     periksa folder yang akan tayang untuk klien

PENTING: "BERSIH" bukan jaminan. Skrip ini hanya mengenali pola umum, dan tidak bisa
membaca isi gambar. Tetap baca sendiri daftar berkas dan isinya sebelum commit."""
import json, re, subprocess, sys
from pathlib import Path
# Daftar pola dipakai bersama oleh cek-isi.py dan cek-klien.mjs
POLA = [(x['jenis'], ('(?i)' if x['abaikanHurufBesar'] else '') + x['pola']) for x in json.loads((Path(__file__).parent / 'pola.json').read_text(encoding='utf-8'))]
BOLEH_TAYANG = {'.html', '.js', '.css', '.jpg', '.jpeg', '.png', '.webp', '.svg', '.ico', '.woff2', '.txt', '.xml'}
TANDA_INTERNAL = ['audit-villa', 'v-daftar', 'qrcode(', 'pesan umpan', 'calon klien', 'HASIL CEK']
def berkas(akar):
    if (akar / '.git').exists():
        o = subprocess.run(['git', '-C', str(akar), 'ls-files', '-co', '--exclude-standard'], capture_output=True, text=True, encoding='utf-8', check=True).stdout
        return [akar / x for x in o.splitlines() if (akar / x).is_file()]
    return [x for x in akar.rglob('*') if x.is_file()]
def main():
    for x in (sys.stdout, sys.stderr): x.reconfigure(encoding='utf-8')  # Windows memakai cp1252 bila tidak diatur
    a = sys.argv[1:]; tayang = '--tayang' in a; a = [x for x in a if x != '--tayang']
    if tayang and not a: sys.exit('Tulis folder yang mau diperiksa. Contoh: --tayang template')
    akar = Path(a[0] if a else Path(__file__).resolve().parents[2]).resolve()
    if not akar.is_dir(): sys.exit(f'Folder tidak ditemukan: {akar}')
    semua = berkas(akar); temuan = []
    if not semua: sys.exit(f'Folder kosong, tidak ada yang diperiksa: {akar}')
    for f in semua:
        nama = f.relative_to(akar).as_posix()
        try: teks = f.read_text(encoding='utf-8')
        except UnicodeDecodeError: teks = ''
        for no, baris in enumerate(teks.splitlines(), 1):
            for jenis, pola in POLA:
                if tayang and jenis in ('nomor telepon', 'alamat email') and nama == 'villa.js': continue  # kontak penginapan memang untuk umum
                m = re.search(pola, baris)
                if m: temuan.append(f'{nama}:{no}  {jenis}  {m[0][:4]}…')  # isi tidak ditampilkan utuh
        if tayang:
            if f.name != '.gitkeep' and f.suffix.lower() not in BOLEH_TAYANG: temuan.append(f'{nama}  jenis berkas ini tidak perlu tayang')
            if re.search(r'(?i)(kartu-|lembar-cetak|cadangan|prospek|audit|laporan)', nama): temuan.append(f'{nama}  nama berkas internal')
            for t in TANDA_INTERNAL:
                if t in teks: temuan.append(f'{nama}  berisi bagian alat internal ({t})')
    print(f'Diperiksa: {len(semua)} berkas di {akar.name}')
    if temuan: print('\n'.join(temuan)); print(f'\nPERLU DILIHAT: {len(temuan)}. Pastikan satu per satu.'); return 1
    print('BERSIH menurut pola umum. Tetap baca sendiri sebelum commit atau tayang.'); return 0
if __name__ == '__main__': sys.exit(main())
