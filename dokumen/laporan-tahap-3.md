# Laporan Tahap 3 — Standardisasi Konfigurasi dan Tampilan

Tanggal: 29 Desember 2026
Versi: 0.3.0
Status: **SELESAI DENGAN CATATAN** (pratinjau link di WhatsApp belum bisa berbeda per klien, lihat T25)

## 1. Ringkasan

- Nama, logo, ikon, warna, huruf, tombol, metadata, dan foto sekarang diatur dari `villa.js`. HTML tidak perlu diubah.
- Dua penginapan contoh dengan tampilan berbeda dibuat dari satu template yang sama.
- Galeri foto berfungsi, termasuk saat foto kosong atau gagal dimuat.
- Semua 41 fitur awal dan 38 tes Tahap 2 tetap lulus. 49 tes baru juga lulus.
- Produk 3 tidak diubah.

## 2. Kondisi sebelum perubahan

Diperiksa pada commit `a5d72f3`, tag `v0.2.0`, tanpa perubahan yang belum disimpan. Baseline 41 lulus dan 8 masalah diketahui. Tes paket 38 lulus.

- Nama atau ciri Villa Kelapa Miring tertulis di 6 tempat di `index.html`: judul, deskripsi, menu, keterangan ilustrasi, bagian atas, dan kaki halaman.
- Warna, huruf, dan bentuk tombol tertulis langsung di HTML.
- Belum ada galeri. Kamar tanpa foto menampilkan ilustrasi, juga di web klien.

## 3. Struktur konfigurasi tema

Satu bagian `tema` dipakai oleh ketiga paket: `namaPendek`, `logo`, `favicon`, `warna` (utama, sekunder, aksen, latar, teks), `huruf`, `tombol`, `ilustrasi`, dan `produk`.

- Tanpa isi tema, tampilannya sama seperti v0.2.0.
- Warna tulisan dipilih otomatis supaya terbaca, dan mode gelap dihitung sendiri.
- Isian yang salah tidak merusak halaman. Penyebabnya tertulis di pita atas selama mode contoh, dan tidak tampil ke tamu di mode klien.
- Nama sementara "Hospitality Digital" berada di `tema.produk` dan `README.md`.

## 4. Perubahan metadata

- Judul, deskripsi, Open Graph, favicon, dan bahasa mengikuti data serta ikut berganti saat bahasa diganti.
- HTML mentah hanya berisi "Nama Penginapan". Tidak ada lagi identitas villa contoh.
- **Batasan:** metadata dipasang oleh JavaScript. Pratinjau link di WhatsApp dan media sosial umumnya tidak membacanya. SEO belum bisa disebut selesai. Rinciannya di `arsitektur.md`.

## 5. Perubahan galeri

- Empat jenis foto: kamar, area penginapan, fasilitas, dan sekitar, dengan keterangan dua bahasa.
- Saringan jenis, foto besar, tombol berikutnya dan sebelumnya, panah keyboard, dan Escape.
- Gambar contoh diberi tanda "Gambar contoh", termasuk di mode klien bila ditandai `contoh: true`.
- Ilustrasi tidak lagi tampil di web klien. Kamar tanpa foto menampilkan "Foto menyusul".
- Galeri kosong menawarkan tombol minta foto lewat WhatsApp.
- Foto yang gagal dimuat diganti penjelasan, bukan gambar rusak.

Tidak ada foto asli yang dipakai atau diubah.

## 6. Perubahan UI/UX

Tidak ada redesign. Halaman depan, Makanan, dan Minta bantuan di Panduan Tamu sama persis dengan v0.2.0 menurut perbandingan gambar. Halaman Darurat berbeda di tebal satu tulisan.

- Bagian yang kosong tidak lagi meninggalkan judul atau menu.
- Panduan Tamu mendapat aturan penginapan, fasilitas, dan transportasi.
- Tombol di halaman depan Panduan Tamu tidak berlubang saat menu makanan kosong.
- Waktu tempuh wisata tidak lagi melebihi layar 1 piksel di lebar 320.

**Data yang distandarkan:** harga kamar kini berupa angka, dan fasilitas menjadi daftar seperti bagian lain. Bentuk lama tetap terbaca.

## 7. File yang dibuat

- `dokumen/panduan-konfigurasi.md`
- `dokumen/contoh-konfigurasi/villa-kelapa-miring.js` dan `guesthouse-bukit-hijau.js`
- `dokumen/contoh-konfigurasi/foto-contoh/`, 6 gambar contoh
- `skrip/tes/tema.py`
- `dokumen/laporan-tahap-3.md`

## 8. File yang diubah

| File | Perubahan |
| --- | --- |
| `template/index.html` | Tema, metadata, galeri, dan keadaan kosong |
| `template/villa.js` | Menjadi placeholder netral |
| `skrip/tes/baseline.py`, `skrip/tes/paket.py` | Lihat bagian 10 |
| `README.md`, `arsitektur.md`, `catatan-versi.md`, `panduan-klien-baru.md`, `ceklis-qc.md` | Mengikuti versi baru |

## 9. File yang dihapus

Tidak ada. Isi Villa Kelapa Miring dipindah dari template ke folder contoh.

## 10. Hasil pengujian

Dijalankan pada salinan Git yang bersih, commit `e3e7c07`. Lingkungan: Chrome 159, Python 3.13, Linux.

| Pengujian | Jumlah | Lulus | Gagal | Dilewati |
| --- | --- | --- | --- | --- |
| Fitur baseline | 42 | 42 | 0 | 0 |
| Paket, QR, dan isi folder tayang | 38 | 38 | 0 | 0 |
| Tema, metadata, galeri, dan tampilan | 49 | 49 | 0 | 0 |
| **Jumlah** | **129** | **129** | **0** | **0** |

- **Pembanding audit:** 7 masalah masih ada sesuai rencana, yaitu T01 sampai T06 dan T11.
- **Aksesibilitas:** 42 tampilan, terang dan gelap, 0 pelanggaran menurut axe-core 4.10.2. Tombol utama minimal 44 piksel. Pembaca layar belum diuji.
- **Layar:** lebar 320, 390, 768, dan 1280 piksel.

**Perubahan pada tes lama**

| Tes | Perubahan | Alasan |
| --- | --- | --- |
| Baseline dan paket | Data dibaca dari contoh Villa Kelapa Miring | `template/villa.js` sekarang placeholder |
| T07 | Pindah dari "masalah diketahui" menjadi tes fitur P1-09 | Ilustrasi memang tidak lagi tampil di web klien. Baseline menjadi 42 fitur dan 7 masalah |
| Paket ringkas | Bagian data baru ikut dihapus | Membuktikan bagian itu tidak wajib |

**Ditemukan oleh tes dan sudah diperbaiki:** kontras tulisan tombol 4,42 pada satu warna (syaratnya 4,5), kelebihan lebar 1 piksel, dan lubang di tombol Panduan Tamu. Satu tes galeri sempat gagal karena memeriksa sebelum foto selesai dimuat, jadi jedanya diperpanjang.

**Dilewati:** huruf Google Fonts yang sebenarnya (diblokir di lingkungan ini, yang diuji hanya pengaturannya), foto asli, WhatsApp sungguhan, pratinjau link, HP asli, Safari, Firefox, dan Windows.

## 11. Temuan baru

| ID | Prioritas | Temuan | Saran |
| --- | --- | --- | --- |
| T25 | P1 | Pratinjau link di WhatsApp masih menampilkan "Nama Penginapan" | Client Generator menulis metadata ke HTML di Tahap 5. Sementara itu, ganti `<title>` sendiri |
| T26 | P2 | `fotoUtama` tidak punya tanda contoh sendiri di web klien | Validator di Tahap 4 meminta kepastian bahwa fotonya asli |

**Temuan lama**

| ID | Status |
| --- | --- |
| T07 | Tampilan SELESAI. Pemeriksaan data foto tetap di Tahap 4 |
| T08 | SELESAI |
| T09 | SELESAI DENGAN CATATAN, sisanya menjadi T25 |
| T23 | **Masih ada, wajib selesai di Tahap 5** |

**Pemeriksaan T23:** data `villa.js` tetap terkirim utuh, termasuk galeri dan bagian baru lainnya. Paket Guest Directory terbukti tidak memuat foto galeri, tetapi berkasnya tetap bisa dibuka bila ikut diunggah. Sampai Tahap 5, data dan foto yang tidak dibeli harus dihapus sendiri.

## 12. Risiko tersisa

- T01 sampai T04 masih ada. Belum boleh dipasang untuk klien.
- Salah menandai gambar contoh sebagai foto asli masih mungkin terjadi, karena bergantung pada orang yang mengisi.
- Repositori masih lokal. Pembuatan di GitHub ditunda sesuai keputusan pemilik.

## 13. Status acceptance criteria

| Syarat | Status |
| --- | --- |
| Identitas penginapan diganti lewat konfigurasi | SELESAI |
| Logo dan warna diganti tanpa mengubah HTML | SELESAI |
| Metadata berbeda untuk setiap klien | SELESAI DENGAN CATATAN (T25) |
| Tidak ada ilustrasi yang disamarkan sebagai foto asli | SELESAI |
| Tidak ada fitur lama yang rusak | SELESAI |
| Produk 3 tetap terpisah dan tidak berubah | SELESAI |

## 14. Rekomendasi Tahap 4

Validasi data dan perbaikan P0, dengan urutan: T01 koma hilang, T02 dan T03 nomor WhatsApp, T04 dua tab di alat internal, lalu T05, T06, T07, T11, dan T26.

Tahap 4 belum dimulai dan menunggu persetujuan pemilik.
