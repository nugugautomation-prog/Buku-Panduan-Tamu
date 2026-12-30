# Laporan Tahap 5 — Client Generator dan Pemisahan Paket

Tanggal: 29 Desember 2026
Versi: 0.5.0, generator 1.0.0
Status: **SELESAI DENGAN CATATAN.** Semua acceptance criteria terpenuhi dan terbukti di Linux. Catatannya: generator belum pernah dijalankan di Windows sungguhan (bagian 19).

## 1. Ringkasan

- Client Generator membuat folder klien untuk tiga paket, dengan pertanyaan satu per satu atau satu baris perintah.
- T23, T24, dan T25 terbukti lewat pemeriksaan isi berkas.
- 564 tes dari salinan bersih: 564 lulus, 0 gagal, 0 dilewati. Terdiri dari 309 tes lama tanpa perubahan dan 255 tes baru.
- Tidak ada deployment, repo daring, backend, atau paket tambahan.

## 2. Kondisi sebelum perubahan

- Commit dasar yang disebut: `6bab0aa`. Commit aktual: `4fa3e61`. Bedanya hanya dokumen desain Tahap 5A dan satu baris tautan di README, jadi tidak memengaruhi desain.
- Repo bersih dan tanpa remote.
- 309 tes lama lulus sebelum pekerjaan dimulai.

## 3. Desain yang diterapkan

Mengikuti `desain-client-generator.md` dengan keputusan A1, B1, dan C1. Penyesuaian kecil selama pengerjaan:

| Desain | Yang diterapkan | Alasan |
| --- | --- | --- |
| `--tujuan` berisi folder klien | `--tujuan` berisi tempatnya, `--folder` berisi namanya | Nama folder bisa dibuat otomatis dan disarankan ulang |
| Paket dipilih di alat internal | Paket mengikuti pekerjaan yang dicentang | Tidak ada dua isian yang bisa berbeda |
| 10 pemeriksaan QC | 16 pemeriksaan | Sesuai permintaan 15, ditambah isi data klien |
| Belum disebut | `pisah.mjs` dan `foto.mjs` | Satu aturan dipakai generator dan pemeriksa |

## 4. Implementasi Client Generator

`skrip/buat-klien/buat-klien.mjs`. Urutannya: periksa bahan, pilah data, susun di folder sementara, QC, tulis laporan, QC ulang, lalu pindahkan.

- Paket di bahan harus sama dengan yang dipilih.
- Belum ada yang ditulis sebelum bahan lolos.
- Bahan dan tempat hasil harus di luar proyek.
- Kegagalan menghasilkan teks yang bisa dicatat di alat internal.

## 5. Penyelesaian T23

**SELESAI untuk folder buatan generator.** `villa.js` ditulis baru dari daftar yang diizinkan. Bukti jumlah tulisan penanda di seluruh isi `web/`:

| Instalasi | Tulisan milik web | Tulisan milik Panduan Tamu | Milik keduanya | Foto |
| --- | --- | --- | --- | --- |
| A, website_only | 31 | **0** | 13 | 6 |
| A, guest_directory_only | **0** | 34 | 13 | 1 |
| A, complete | 31 | 34 | 13 | 6 |
| B, website_only | 31 | **0** | 13 | 6 |
| B, guest_directory_only | **0** | 34 | 13 | 1 |
| B, complete | 31 | 34 | 13 | 6 |

Menyalin folder `template` dengan tangan tetap membawa data yang tidak dibeli, jadi panduan melarangnya.

## 6. Penyelesaian T24

**SELESAI.** Setiap instalasi punya manifest dengan ID acak dan paketnya. Catatannya masuk ke alat internal, dan perbedaan paket ditandai.

## 7. Penyelesaian T25

**SELESAI DENGAN CATATAN.** Metadata tertulis di HTML mentah dan terbaca tanpa JavaScript. Pratinjau di WhatsApp sungguhan baru bisa dibuktikan setelah tayang, di Tahap 6.

## 8. Implementasi pemisahan paket

- Satu daftar di `paket.json`, dipakai generator, `cek-klien.mjs`, dan `qc-hasil.mjs`.
- Bagian tidak dikenal, misalnya karena salah ketik, dilaporkan dan tidak ikut.
- Kode JavaScript terbukti sama persis di keenam instalasi (A1).
- Halaman yang tidak dibeli sudah tertutup sebelum JavaScript berjalan, dan menunya tidak punya alamat.
- Label umum produk lain masih terlihat di kode sumber, sesuai keputusan A1.

## 9. Implementasi metadata

Judul, deskripsi, Open Graph, alamat kanonis, favicon, dan bahasa. Bila domain kosong, alamat tidak dikarang dan muncul WARNING.

Nama yang berisi tanda kutip dan kode HTML diuji: tampil utuh dan tidak berjalan sebagai kode. JavaScript terbukti tidak mengubah metadata saat halaman dibuka dan saat bahasa diganti.

## 10. Implementasi manifest

Berisi semua bagian yang diminta. Berada di luar `web/`. Tidak memuat nomor telepon, alamat folder, password, atau token.

## 11. Implementasi pengamanan foto

- Foto contoh, tanpa status, dan gambar contoh proyek yang mengaku asli ditolak.
- JPG dibersihkan di salinannya. GPS, merek HP, XMP, komentar, dan foto kedua di belakang berkas terbukti hilang.
- Gambarnya dibandingkan titik demi titik dan sama persis. Arah fotonya tetap.
- Foto asli tidak berubah.
- PNG dan WEBP tidak dibersihkan. Bila ada GPS, muncul WARNING.

## 12. Implementasi QC

`skrip/buat-klien/qc-hasil.mjs`, dengan 16 pemeriksaan serta hasil ERROR, WARNING, dan INFO. Hasil keenam instalasi uji: 0 ERROR.

Setiap pemeriksaan dari nomor 1 sampai 15 punya tes yang sengaja merusak folder, dan QC menemukannya.

## 13. Integrasi alat internal

Bagian **Instalasi klien** di halaman klien. Catatan ditempel atau dipilih dari berkas.

- Nama atau paket berbeda: ditanya dulu.
- ID yang sudah ada di villa mana pun: ditolak.
- Isi yang mirip password atau token: ditolak.
- Data lama dan cadangan lama tetap terbaca.
- Keterangan bahwa folder PC tidak terbaca otomatis tertulis di layar.

## 14. Struktur folder setiap paket

```
klien-nama-villa/
├── web/                  hanya ini yang diunggah
│   ├── index.html
│   ├── villa.js
│   └── assets/
├── manifest.json
├── laporan-qc.md
└── catatan-alat.json
```

| Paket | Isi `assets/foto/` |
| --- | --- |
| `website_only` | Foto utama, kamar, galeri, pratinjau link |
| `guest_directory_only` | Pratinjau link saja, bila ada |
| `complete` | Semua foto yang disebut di data |

## 15. Hasil pengujian

Dari `git clone` bersih pada commit `d03733f`:

| Tes | Jumlah | Lulus | Gagal | Dilewati |
| --- | --- | --- | --- | --- |
| Baseline | 49 | 49 | 0 | 0 |
| Paket | 38 | 38 | 0 | 0 |
| Tema | 49 | 49 | 0 | 0 |
| Data | 105 | 105 | 0 | 0 |
| Simpan | 68 | 68 | 0 | 0 |
| Generator (baru) | 213 | 213 | 0 | 0 |
| Instalasi (baru) | 42 | 42 | 0 | 0 |
| **Total** | **564** | **564** | **0** | **0** |

Tidak ada tes lama yang diubah atau dihapus.

Isi tes generator: enam instalasi 19, T23 35, T25 13, manifest 6, foto 14, bahan salah 17, tidak menimpa 6, pertanyaan 3, kegagalan 17, QC mandiri 25, keamanan alamat 21, kemandirian 37.

Aksesibilitas: 0 pelanggaran di tiga paket hasil dan bagian baru alat internal, terang dan gelap.

## 16. Hasil audit keamanan

| Yang diperiksa | Hasil |
| --- | --- |
| Alamat `../` dan alamat penuh | Ditolak |
| Pintasan (symlink) foto, folder, `villa.js`, dan tempat hasil | Ditolak |
| Foto ditukar pintasan setelah diperiksa | Ditolak, karena dicek lagi tepat sebelum dibaca |
| Kebocoran antar klien dan antar produk | 0 di keenam instalasi |
| Keterangan foto JPG | Bersih, dibaca ulang setelah disalin |
| Rahasia | Pola yang dikenal ditolak, isinya tidak dicetak |
| Berkas alat internal | Tidak ada |
| Nama dengan karakter khusus | Aman di HTML dan nama folder |
| `villa.js` yang mencoba membaca komputer | Tidak berhasil di lima percobaan |
| Integritas | Perubahan satu angka pun ditemukan dari sidik jari |

**Batasannya:** sidik jari menemukan perubahan yang tidak disengaja. Orang yang sengaja mengubah berkas dan manifest sekaligus tidak terdeteksi, karena manifest tidak ditandatangani. Pemeriksa rahasia hanya mengenali pola yang dikenal.

`cek-isi.py` menandai 16 baris di proyek. Semuanya sudah dibaca: nomor dan WiFi karangan di berkas tes, satu contoh di laporan Tahap 1, dan label "Password" di alat internal.

## 17. Bukti pengujian dua klien

Klien A dan B memakai nama, nomor, harga, warna, foto, dan domain yang berbeda.

- Penanda klien B di semua berkas klien A: **0**. Sebaliknya juga **0**.
- Pesan klien B di browser menuju nomor klien B, untuk pemesanan dan untuk kamar.
- Mengubah hasil klien A tidak mengubah template dan klien B.

## 18. Bukti independensi instalasi

- Seluruh folder proyek dipindah, lalu keenam instalasi dibuka lewat server lokal dan langsung dari berkas. Semuanya tampil tanpa error dan tanpa berkas hilang.
- Mengubah template tidak mengubah sidik jari instalasi yang sudah dibuat.
- Satu-satunya sumber luar adalah Google Fonts (T19).

## 19. Batas pengujian Windows

**Belum diuji di Windows, jadi tidak dinyatakan lulus.** Yang sudah disiapkan:

- Alamat folder disusun dengan cara yang mengikuti sistem operasi.
- Nama yang hanya beda huruf besar kecil dianggap sama.
- Nama terlarang Windows seperti `CON` ditolak.
- Folder tujuan dibuat dulu, lalu isinya dipindah. Cara ini tidak bergantung pada perbedaan Linux dan Windows saat mengganti nama folder.
- Kegagalan `EPERM`, yang sering muncul di Windows, ditiru di empat langkah pemindahan.

Sepuluh langkah percobaannya ada di `panduan-client-generator.md`.

## 20. File baru

| File | Isi |
| --- | --- |
| `versi.json` | Versi template dan generator |
| `skrip/buat-klien/buat-klien.mjs` | Generator |
| `skrip/buat-klien/qc-hasil.mjs` | QC mandiri |
| `skrip/buat-klien/paket.json` | Daftar data tiap paket |
| `skrip/buat-klien/pisah.mjs` | Pemisah data |
| `skrip/cek-data/foto.mjs` | Pembaca dan pembersih keterangan foto |
| `skrip/tes/generator.py`, `instalasi.py`, `bahan_uji.py` | Tes dan dua klien karangan |
| `dokumen/desain-client-generator.md` | Desain Tahap 5A |
| `dokumen/panduan-client-generator.md` | Panduan |
| `dokumen/laporan-tahap-5.md` | Laporan ini |

## 21. File yang diubah

- `template/index.html`: tanda metadata statis, tanda ilustrasi contoh, dan satu komentar. Tampilan tidak berubah.
- `template/villa.js`: `metadata.alamat` dan bentuk `ogGambar`.
- `alat-internal/index.html`: catatan instalasi.
- `skrip/cek-data/cek-klien.mjs`: mode bahan dan mode hasil, serta daftar T23 yang lengkap.
- `skrip/buat-klien/README.md`, `README.md`, dan sembilan dokumen di `dokumen/`: arsitektur, catatan versi, ceklis QC, daftar temuan, backup, klien baru, konfigurasi, validasi, dan penyimpanan alat.

## 22. File yang dihapus

Tidak ada.

## 23. Commit Git

| Commit | Isi |
| --- | --- |
| `4fa3e61` | 5A, desain |
| `c071973` | 5B, generator |
| `96001f6` | 5C, alat internal |
| `ac59c67` | 5D, tes dan keamanan |
| `d03733f` | Dokumentasi dan versi 0.5.0 |
| Tag `v0.5.0` | Laporan ini |

Semuanya lokal, tanpa remote.

## 24. Temuan baru

| Kode | Tingkat | Temuan | Status |
| --- | --- | --- | --- |
| T29 | P2 | Daftar T23 di pemeriksa lama kurang enam bagian | SELESAI |
| T30 | P2 | Foto HP bisa membawa titik GPS | SELESAI DENGAN CATATAN, PNG dan WEBP hanya diperingatkan |
| T31 | P3 | Komentar template yang menyebut folder proyek ikut ke klien | SELESAI, ditemukan oleh QC |
| T32 | P2 | Belum pernah dijalankan di Windows | BELUM |
| T33 | P3 | Ilustrasi contoh bisa terlihat sebentar sebelum JavaScript berjalan | SELESAI |

Selama pengujian, QC versi pertama juga terlalu galak. Tulisan wajar seperti "dokumen/paspor" dianggap alamat folder proyek. Itu sudah diperbaiki dan diberi tes.

## 25. Risiko tersisa

- **T32:** Windows belum dibuktikan.
- **T04:** balapan penyimpanan dua tab. Tetap terbuka.
- **T27:** villa yang sama diubah di dua perangkat lewat Claude, simpanan terakhir yang menang. Tetap terbuka.
- **T28:** nomor baris kurang informatif saat halaman dibuka langsung dari berkas. Tetap terbuka.
- **T19:** huruf dari Google Fonts. Tetap terbuka.
- Belum pernah diuji: WhatsApp sungguhan, pratinjau link sungguhan, HP asli, Safari, Firefox, foto dari HP asli, dan penyimpanan di akun Claude sungguhan. Foto uji dibuat oleh program.
- Status `contoh: false` adalah pernyataan Anda. Generator tidak bisa mengenali foto asli.

## 26. Status acceptance criteria

| Kriteria | Status |
| --- | --- |
| Membuat tiga paket | SELESAI |
| T23 terbukti lewat isi berkas | SELESAI |
| T24 dan catatan bisa diimpor | SELESAI |
| T25, metadata statis benar | SELESAI |
| Foto contoh atau belum jelas ditolak | SELESAI |
| GPS JPG dibersihkan dan diverifikasi | SELESAI |
| Folder tujuan tidak pernah ditimpa | SELESAI |
| Instalasi mandiri | SELESAI |
| Data antar klien tidak bocor | SELESAI |
| QC mandiri berjalan | SELESAI |
| Tidak ada ERROR di instalasi uji | SELESAI |
| Semua tes lama dan baru lulus | SELESAI |
| Dokumentasi | SELESAI |
| Risiko dilaporkan | SELESAI |

Tidak ada temuan P0 atau P1 yang terbuka di lingkup Tahap 5, jadi tag `v0.5.0` dibuat.

## 27. Rekomendasi Tahap 6

1. Buka proyek di PC Anda, lalu jalankan sepuluh langkah percobaan Windows.
2. Buat satu instalasi dari data karangan dan unggah ke alamat percobaan di Cloudflare Pages.
3. Atur header keamanan (T15) dan simpan huruf di folder klien (T19).
4. Coba di HP Android dan iPhone sungguhan: WhatsApp, telepon, QR, dan pratinjau link.
5. Tulis langkah pemasangan domain dan cara kembali ke versi sebelumnya.

**Tahap 6 belum dimulai dan menunggu persetujuan pemilik proyek.**
