# Pemeriksaan data sebelum tayang

Ibarat pemeriksaan di bandara: penumpang tidak naik pesawat sebelum lolos.

## Cara menjalankan

Perlu Node.js, tanpa paket tambahan.

```
node skrip/cek-data/cek-klien.mjs ALAMAT-FOLDER
node skrip/cek-data/cek-klien.mjs ALAMAT-FOLDER --laporan hasil.md
```

## Tiga cara memeriksa

| Yang diperiksa | Perintah | Bedanya |
| --- | --- | --- |
| Folder bahan | `cek-klien.mjs FOLDER --bahan` | Tidak perlu `index.html`. Foto contoh atau belum jelas menjadi ERROR. Dijalankan otomatis oleh generator |
| Folder hasil generator | `skrip/buat-klien/qc-hasil.mjs FOLDER-KLIEN` | 16 pemeriksaan terhadap isi berkas, termasuk manifest dan sidik jari |
| Folder yang disusun sendiri | `cek-klien.mjs FOLDER` | Cara lama. T23 dan T25 hanya WARNING |

`ALAMAT-FOLDER` berisi `index.html`, `villa.js`, dan `assets`. Pemeriksa hanya membaca, tidak mengubah apa pun.

**Simpan hasil laporan di luar folder tayang.**

## Tiga tingkat

| Tingkat | Artinya | Yang dilakukan |
| --- | --- | --- |
| ERROR | Tidak boleh dipakai untuk tamu | Perbaiki sampai tidak ada |
| WARNING | Perlu dilihat pemilik | Baca satu per satu bersama pemilik |
| INFO | Keterangan tambahan | Cukup dibaca |

Bila ada ERROR, skrip selesai dengan kode 1, jadi bisa menghentikan langkah otomatis berikutnya.

## Yang diperiksa

| Bagian | ERROR | WARNING |
| --- | --- | --- |
| Berkas | Salah tulis (dengan nomor baris), `VILLA` tidak ada, bentuk daftar salah | |
| Mode | `contoh: true`, masih ada tulisan bawaan template | `contoh` tidak ditulis |
| Paket | Kosong atau tidak dikenal | Ada data di luar paket (T23) |
| WhatsApp | Kosong atau salah untuk paket yang dipakai | Bukan nomor HP Indonesia, atau mirip nomor contoh |
| Darurat | `telResepsionis` kosong atau salah, tidak ada satu pun nomor darurat | Klinik terdekat belum ada, nomor tidak bisa ditelepon |
| Kamar | Tidak ada kamar, harga bukan angka, kapasitas salah | Harga kosong atau terlalu kecil, belum ada foto |
| Foto | Berkas hilang, rusak, atau beda huruf besar kecil | Gambar contoh, status belum jelas, terlalu besar, dari web lain |
| Foto utama | Berkas hilang atau rusak | Kosong, contoh, atau status belum jelas |
| Link | Maps dan OTA tidak diawali https | Maps kosong, OTA hanya ke halaman depan |
| Metadata | Alamat gambar pratinjau salah | Judul atau keterangan kosong, `<title>` belum diganti (T25) |
| Rahasia | Password, token, atau kunci yang dikenali polanya | Baris yang mirip password atau kode pintu |

Hal yang diperiksa mengikuti paket. Paket web saja tidak diminta nomor darurat.

## Yang tidak bisa diperiksa

- Nomor aktif atau tidak, dan milik siapa.
- Harga, jam, dan waktu tempuh benar atau tidak.
- Foto benar-benar milik penginapan itu.
- Bahan pemicu alergi.
- Semua bentuk rahasia. Hanya pola yang dikenal yang tertangkap.

Jadi **lolos pemeriksa belum berarti siap tayang**. `ceklis-qc.md` tetap dikerjakan orang.

## Lapisan kedua di halaman

Bila data bermasalah tetap terpasang, halaman tamu bersikap aman:

| Masalah | Yang terjadi |
| --- | --- |
| Berkas rusak, `VILLA` atau nama kosong, paket salah | "Halaman ini belum siap", tanpa data contoh |
| Nomor WhatsApp kosong atau salah | Tombol mati dan ada penjelasan |
| Bagian tidak wajib hilang | Bagian itu tidak tampil |
| Foto gagal dimuat | Penjelasan atau latar polos |

Bila halaman dibuka langsung dari berkas di PC, browser sering menyembunyikan nomor baris yang salah. Pakai pemeriksa untuk melihatnya.

## Yang diperiksa QC hasil

1. Susunan folder
2. Paket sesuai pilihan
3. Data yang tidak dibeli tidak ada
4. Gambar sesuai paket
5. Metadata ditulis di HTML
6. Tidak ada nama atau gambar contoh
7. Tidak ada rahasia yang dikenali polanya
8. Tidak ada alamat folder PC
9. Tidak ada alat internal
10. Manifest sesuai isi sebenarnya
11. Sidik jari berkas cocok
12. Semua gambar yang disebut tersedia
13. Status dan keterangan foto
14. Tidak ada menu ke produk yang tidak dibeli
15. Tidak bergantung pada proyek induk
16. Isi data klien

Satu ERROR membuat folder klien tidak jadi.

## Memeriksa rahasia di seluruh proyek

`python skrip/cek-data/cek-isi.py`. Daftar polanya ada di `skrip/cek-data/pola.json` dan dipakai oleh kedua pemeriksa.
