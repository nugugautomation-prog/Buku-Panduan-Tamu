# Rancangan: isian di HP (0.14.0)

Tanggal: 30 Desember 2026. Status: disetujui pemilik ("yang mengisi saya, bukan orang hotel").

## Tujuan

Pemilik membuat panduan lewat HP, cepat dan rapi, untuk ditawarkan ke penginapan. Perubahan isi sesudahnya juga dikerjakan pemilik (peluang pesanan ulang).

## Bukan tujuan

Akun untuk hotel, dashboard resepsionis, mengisi tanpa server (offline), membuka halaman isian ke internet umum, mengubah susunan halaman tamu.

## Keadaan sekarang

Halaman tamu tayang di Cloudflare (`https`). Halaman isian ada di home server, dibuka lewat alamat IP (`http`), dan di PC lewat `Buka Panduan Tamu.bat`.

## Pilihan

| Pilihan | Untung | Rugi |
| --- | --- | --- |
| A. Hanya mengganti gaya | Cepat | Urutan kerja tetap tidak kelihatan |
| **B. Susun ulang halaman isian untuk HP, tetap tanpa framework** (dipilih) | Alur jelas, server dan data tidak berubah | `isian.js` dan tesnya berubah cukup banyak |
| C. Tulis ulang dengan framework | | Lama, perlu alat bangun, tidak menambah manfaat untuk satu pemakai |

## Rancangan

**Daftar penginapan.** Tiap penginapan berupa kartu besar dengan foto depan, nama, dan keadaan: `Online`, `Dijeda`, `Dimatikan`, atau `N dari M terisi`. Tanpa foto: kotak polos berwarna penginapan itu. Tombol `Penginapan baru`. Cadangan ada di bawah.

**Satu penginapan**, tiga tab di bawah layar:

- **Isi:** daftar bagian dengan tanda terisi atau kosong, ditambah `Bantu isi dengan contoh`. Bagian dibuka satu layar penuh, dengan `Simpan` dan `Simpan & lanjut`. Tombol kembali di HP kembali ke daftar bagian, bukan keluar.
- **Lihat:** membuat contoh lalu membukanya.
- **Tayang:** Online, Jeda, Matikan, Kembalikan, Kartu kamar, Hapus penginapan.

Di layar lebar susunannya sama, lebarnya dibatasi.

**Warna ikut foto.** Saat foto depan dipilih, warna utama diambil dari warna paling menonjol di foto, lalu digelapkan sampai tulisan putih terbaca (kontras minimal 4,5). Foto abu-abu atau hitam putih: warna bawaan. Warna yang sudah dipilih tangan tidak ditimpa; ada tombol `Pakai warna dari foto`. Penginapan lama tidak berubah sampai tombol itu ditekan. Halaman tamu sudah memakai warna utama, jadi ikut berubah.

**PWA.** Manifest, ikon, dan service worker untuk halaman isian saja, bernama "Panduan Tamu". Service worker tidak menyimpan data penginapan; bila server tidak terjangkau, tampil halaman "Server tidak bisa dihubungi".

**HTTPS.** `tailscale serve` di home server, alamat `https://<server>.<tailnet>.ts.net`, hanya untuk perangkat di Tailscale pemilik. Bukan Funnel. Langkah dikerjakan pemilik, satu per satu. HP harus menyalakan Tailscale.

**Gaya.** Mobile first (375 px), sasaran sentuh minimal 44 px, huruf minimal 16 px, warna lewat variabel CSS, ikon SVG (bukan emoji), respons tekan `scale(.97)`, hormati `prefers-reduced-motion`. Halaman tamu hanya dirapikan: jarak, huruf, respons tombol.

## Selesai bila

- Di HP, dari ikon di layar depan: buat penginapan, pasang foto, warna menyesuaikan, isi, lihat, online.
- Tidak ada geser ke samping di 375 px.
- Data penginapan lama terbuka tanpa diubah.
- `skrip/tes/aplikasi.py` dan tes lain tidak ada yang gagal.
