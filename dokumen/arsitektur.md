# Arsitektur

Satu proyek induk, lalu tiap klien mendapat salinan sendiri. Ibarat cetakan kue: cetakannya satu, kuenya terpisah.

## Aturan

- Bukan SaaS dan bukan multi-tenant. Tidak ada backend atau database.
- Produk 1 dan 2 memakai satu kode, `template/`.
- Produk 3 terpisah di `alat-internal/` dan tidak pernah disalin ke klien. Aplikasi menampilkannya di `/audit`.
- Tiap klien punya folder, repo, hosting, dan domain sendiri.
- Perbaikan dibuat di induk, diuji, lalu dipasang ke klien satu per satu.

## Folder

| Folder | Isi | Tayang untuk klien |
| --- | --- | --- |
| `template/index.html` | Tampilan dan logika Produk 1 dan 2 | Ya |
| `template/villa.js` | Data penginapan dan pilihan paket | Ya |
| `template/assets/` | `foto/` dan `icons/` diisi per klien. `font/` disiapkan untuk T19 | Ya |
| `alat-internal/` | Alat audit, pembuat QR, dan lisensinya | **Tidak** |
| `skrip/tes/` | Tes otomatis | Tidak |
| `skrip/cek-data/` | Pemeriksa rahasia (`cek-isi.py`) dan pemeriksa data klien (`cek-klien.mjs`) | Tidak |
| `skrip/buat-klien/` | Client Generator, QC hasil, dan daftar data tiap paket | Tidak |
| `versi.json` | Versi template dan versi generator | Tidak |
| `dokumen/` | Panduan, contoh konfigurasi, dan laporan | Tidak |

## Tiga paket

Diatur di baris pertama `villa.js`, tanpa mengubah HTML.

| Isi `paket` | Web penginapan | Guest Directory |
| --- | --- | --- |
| `"website_only"` | Tampil | Tidak ada menu, dan alamatnya kembali ke web |
| `"guest_directory_only"` | Tidak ada menu, dan alamatnya kembali ke Guest Directory | Tampil |
| `"complete"` | Tampil | Tampil |

- Bagian yang tidak dibeli tidak digambar, jadi datanya boleh dihapus dari `villa.js`.
- Isi `paket` yang salah atau kosong menampilkan pesan yang jelas. Aplikasi tidak menebak paketnya.

Daftar data tiap paket hanya ada di `skrip/buat-klien/paket.json`. Generator dan kedua pemeriksa membaca berkas yang sama.

## Client Generator

```
folder bahan ─► periksa ─► pilah data ─► susun di folder sementara ─► QC ─► pindah ke folder klien
                  │                                                    │
                  └── ERROR: berhenti, tidak ada yang ditulis          └── ERROR: folder sementara dihapus
```

- `villa.js` klien ditulis baru dari daftar yang diizinkan. Bahan tidak pernah disalin utuh (T23).
- Kode HTML dan JavaScript sama untuk semua paket. Yang berbeda hanya data, gambar, metadata, dan halaman mana yang terbuka. Label umum produk lain masih terlihat di kode sumber, tetapi tidak memuat data klien.
- Folder klien tidak membaca apa pun dari proyek ini. Satu-satunya sumber luar adalah Google Fonts (T19).
- Mengubah template tidak mengubah klien yang sudah dibuat.
- Generator tidak punya pilihan menimpa folder.
- Manifest disimpan di luar folder `web`, dan dipindah paling akhir sebagai tanda selesai.

## Tema

Warna, huruf, dan tombol diubah menjadi variabel CSS saat halaman dibuka. Ketiga paket memakai tema yang sama. Tanpa isi tema, tampilannya sama seperti versi 0.2.0.

## Metadata

Di folder klien, judul, deskripsi, Open Graph, alamat kanonis, favicon, dan bahasa ditulis langsung di HTML (T25). Tanda `data-statis` membuat JavaScript tidak mengubahnya. Yang tetap berganti hanya judul tab dan bahasa dokumen.

Di folder `template`, metadata masih dipasang JavaScript, karena folder itu hanya untuk mencoba.

Batasannya:

- Pratinjau link memakai satu bahasa, sesuai `bahasaUtama`.
- Isi halaman, seperti kamar dan harga, tetap ditulis JavaScript. Mesin pencari biasanya bisa membacanya, tetapi bisa lebih lambat.
- Dua bahasa memakai satu alamat, jadi mesin pencari tidak melihat dua halaman terpisah (T18).
- Belum ada peta situs dan data terstruktur.

## Alamat halaman

| Alamat | Halaman |
| --- | --- |
| `/` | Halaman pertama sesuai paket |
| `/#guest` | Depan Guest Directory |
| `/#kamar-2` | Guest Directory dengan kamar 2 sudah terisi. Dipakai QR |
