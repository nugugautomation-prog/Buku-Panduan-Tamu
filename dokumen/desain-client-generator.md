# Desain Client Generator (Tahap 5A)

Tanggal: 29 Desember 2026
Dasar: v0.4.0, commit `6bab0aa`
Status: **DISETUJUI pemilik pada 29 Desember 2026, dengan pilihan A1, B1, dan C1.** Sudah diterapkan di v0.5.0.

Ibarat dapur kue: template adalah cetakannya, bahan dari pemilik villa adalah adonannya, dan generator yang mencetak. Setiap kue keluar terpisah, dan cetakannya tidak berubah.

## 1. Hasil audit awal

Repo bersih, tanpa remote. Semua tes dijalankan ulang: 309 lulus, 0 gagal, 0 dilewati.

| Yang diperiksa | Temuan | Akibat bagi desain |
| --- | --- | --- |
| T23 | Terbukti masih ada. Paket web membawa menu, wisata, dan data darurat. Paket Panduan Tamu membawa kamar, galeri, dan OTA | Data ditulis ulang dari daftar yang diizinkan, bukan disembunyikan |
| T25 | Terbukti masih ada. HTML mentah berisi "Nama Penginapan" | Metadata ditulis langsung ke HTML |
| `cek-klien.mjs` | Daftar T23 kurang lengkap. `menuInfo`, `slogan`, `ringkas`, `fotoUtama`, `maps`, dan `telepon` belum diperingatkan | Dilengkapi, dan memakai daftar yang sama dengan generator |
| Metadata di template | JavaScript menulis ulang semua metadata, dan bisa menghapus favicon statis bila datanya kosong | JavaScript harus berhenti mengubah metadata di hasil generator |
| Panduan Tamu | Bila `waResepsionis` kosong, pesan memakai `whatsapp` | Nomornya dipindah dulu ke `waResepsionis`, baru `whatsapp` dihapus |
| Foto | Foto HP bisa menyimpan titik GPS. Pemeriksa sekarang tidak menyebutnya | Titik lokasi dihapus dari salinan |
| Folder tujuan | Mengganti nama folder bisa menimpa folder kosong tanpa peringatan | Folder tujuan dikunci dulu sebelum diisi |
| Alat internal | Data klien tersimpan per villa, dan aman ditambah bagian baru | Catatan instalasi masuk ke data villa itu sendiri |

## 2. Cara memakai

Dijalankan di PC, perlu Node.js, tanpa paket tambahan.

```
node skrip/buat-klien/buat-klien.mjs
```

Tanpa keterangan tambahan, generator bertanya satu per satu: folder bahan, paket, dan tempat hasil. Bisa juga langsung:

```
node skrip/buat-klien/buat-klien.mjs BAHAN --paket complete --tujuan FOLDER
```

## 3. Input

| Input | Isi |
| --- | --- |
| Folder bahan | `villa.js` dan `assets/` milik satu klien. Disimpan di luar proyek |
| Paket | `website_only`, `guest_directory_only`, atau `complete`. Harus sama dengan isi `villa.js`. Bila berbeda, generator berhenti |
| `metadata.alamat` | Alamat web, misalnya `https://nama-villa.example`. Boleh kosong bila domain belum ada |
| `metadata.ogGambar` | Boleh berupa foto di `assets/foto/`. Alamat lengkapnya disusun dari domain |
| Folder tujuan | Harus di luar proyek ini |

Folder bahan tetap berisi data lengkap. Jadi bila klien menambah paket, tidak perlu mengisi ulang.

## 4. Struktur hasil

```
klien-nama-villa/
├── web/                 hanya folder ini yang diunggah
│   ├── index.html
│   ├── villa.js
│   └── assets/
├── manifest.json
├── laporan-qc.md
└── catatan-alat.json    untuk ditempel ke alat internal
```

Manifest berada di luar `web/`, supaya tidak bisa dibaca umum.

| Paket | Isi `web/assets/foto/` |
| --- | --- |
| `website_only` | Foto utama, kamar, galeri, dan pratinjau link |
| `guest_directory_only` | Kosong, kecuali foto pratinjau link |
| `complete` | Semua foto yang dipakai |

Logo dan favicon ikut di ketiga paket. Foto yang tidak disebut di data tidak disalin.

## 5. Pemisahan data (T23)

`villa.js` **ditulis baru** dari daftar yang diizinkan. Berkas aslinya tidak disalin, jadi catatan dan bagian tidak dikenal tidak ikut.

| Data | Web | Panduan Tamu | Complete |
| --- | --- | --- | --- |
| `nama`, `paket`, `bahasaUtama`, `tema`, `fasilitas` | Ya | Ya | Ya |
| `slogan`, `ringkas`, `profil`, `kamar`, `galeri`, `jarak`, `tanya`, `ota`, `fotoUtama`, `maps`, `telepon`, `whatsapp` | Ya | **Tidak** | Ya |
| `penting`, `caraPakai`, `aturan`, `menuInfo`, `menu`, `wisata`, `transportasi`, `minta`, `darurat`, `waResepsionis`, `telResepsionis`, `ulasanGoogle` | **Tidak** | Ya | Ya |

- Daftar ini disimpan di satu berkas, dipakai generator dan pemeriksa. Tes memastikan setiap bagian di template ada di daftar.
- Bagian yang tidak dikenal dilaporkan, bukan diam-diam dibuang.
- `tema.produk` dan pilihan ilustrasi contoh tidak ikut.

## 6. Metadata statis (T25)

Ditulis langsung ke `<head>`: judul, deskripsi, Open Graph, alamat kanonis, favicon, dan bahasa dokumen.

- Bahasanya mengikuti `bahasaUtama`, karena pratinjau link hanya bisa memakai satu bahasa.
- Tulisan "Nama Penginapan" di badan HTML diganti nama klien.
- Bila domain kosong, alamat kanonis dan gambar pratinjau dilewati dengan WARNING. Alamat tidak dikarang.
- HTML hasil diberi penanda. Dengan penanda itu, JavaScript tidak lagi menyentuh metadata. Yang tetap berganti hanya judul tab dan bahasa dokumen, saat tamu mengganti bahasa atau halaman.
- Semua tulisan diamankan supaya tanda kutip atau kode di nama villa tidak merusak HTML.

## 7. Manifest (T24)

```json
{
  "skema": 1,
  "idInstalasi": "hd-7k2m9q4x1c8v",
  "nama": "…",
  "paket": "complete",
  "fitur": ["web-penginapan", "panduan-tamu"],
  "versiTemplate": "0.5.0",
  "versiGenerator": "1.0.0",
  "dibuat": "2026-12-29T00:00:00.000Z",
  "sidikKonfigurasi": "sha256:…",
  "sidikTemplate": "sha256:…",
  "berkas": [{ "nama": "index.html", "ukuran": 0, "sidik": "sha256:…" }]
}
```

- ID dibuat acak, tidak berisi nama atau nomor.
- Sidik jari berkas berguna di kemudian hari untuk mengetahui berkas mana yang diubah setelah dibuat.
- Tidak memuat nomor telepon, alamat folder di PC, password, atau token.

## 8. Urutan kerja dan pengaman

1. Baca folder bahan. Tidak ada yang ditulis.
2. Jalankan `cek-klien.mjs` dalam mode bahan. **Ada ERROR: berhenti.**
3. Pastikan folder tujuan belum ada, lalu kunci namanya.
4. Susun hasil di folder sementara.
5. Jalankan QC terhadap isi berkas dan tampilan data.
6. Lolos: pindahkan ke folder tujuan. Gagal: folder sementara dihapus dan penyebabnya dijelaskan.

| Keadaan | Yang terjadi |
| --- | --- |
| Folder tujuan sudah ada, walaupun kosong | Berhenti tanpa menyentuhnya, lalu menyarankan nama lain seperti `klien-nama-villa-2` |
| Nama sama dengan huruf besar kecil berbeda | Dianggap sudah ada, karena Windows menganggapnya sama |
| Gagal di tengah jalan | Hanya folder sementara milik proses itu yang dibersihkan |
| PC mati saat proses berjalan | Folder sementara tertinggal dengan nama yang jelas. Folder tujuan yang belum lengkap tidak punya manifest |
| Tujuan berada di dalam proyek | Ditolak |
| Foto menunjuk ke luar folder bahan | Ditolak |

Tidak ada pilihan untuk menimpa folder.

## 9. QC hasil

Kesepuluh pemeriksaan yang Anda minta dijalankan terhadap **isi berkas**, bukan tampilan: struktur, paket, data tidak dibeli, aset, metadata, nama contoh, rahasia, alamat folder PC, alat internal, dan manifest.

- Untuk data tidak dibeli, setiap tulisan khusus produk lain di folder bahan dicari di seluruh berkas hasil.
- T23 dan T25 yang sekarang WARNING menjadi **ERROR** di hasil generator.
- Hasilnya ditulis ke `laporan-qc.md` dengan bahasa biasa, lengkap dengan hal yang tetap harus dicek orang.

## 10. Alat internal

Browser tidak bisa membaca folder di PC sendiri. Jadi alurnya: tempel isi `catatan-alat.json` di halaman klien, lalu tekan **Catat instalasi**.

- Yang tercatat: nama, ID, paket, tanggal, versi, status, lokasi folder, dan hasil QC.
- Paket yang dibeli dipilih saat menyusun rincian. Bila berbeda dengan instalasinya, muncul peringatan.
- Nama yang berbeda ditanyakan dulu, supaya catatan tidak masuk ke klien yang salah.
- ID yang sudah tercatat tidak menjadi ganda.
- Pembuatan yang gagal juga bisa dicatat.
- Pemindahan antara Claude dan PC tetap memakai cadangan. Tidak ada sinkronisasi otomatis.

## 11. Berkas yang direncanakan

| Berkas | Perubahan |
| --- | --- |
| `skrip/buat-klien/buat-klien.mjs` | Baru, generator |
| `skrip/buat-klien/qc-hasil.mjs` | Baru, bisa dijalankan sendiri |
| `skrip/buat-klien/paket.json` | Baru, daftar data tiap paket |
| `versi.json` | Baru, versi template dan generator |
| `skrip/tes/generator.py`, `skrip/tes/instalasi.py` | Baru |
| `dokumen/panduan-client-generator.md`, `dokumen/laporan-tahap-5.md` | Baru |
| `template/index.html` | Penanda metadata statis dan penanda ilustrasi contoh. Tampilan tidak berubah |
| `template/villa.js` | Tambahan `metadata.alamat` |
| `skrip/cek-data/cek-klien.mjs` | Mode bahan dan mode hasil. Perilaku sekarang tetap ada |
| `alat-internal/index.html` | Pilihan paket dan catatan instalasi |
| Dokumen yang Anda sebutkan | Diperbarui |

Tidak ada berkas yang dihapus.

## 12. Rencana pengujian

- Dua klien karangan yang isinya berbeda total, masing-masing dalam tiga paket. Jadi ada enam instalasi.
- Tulisan unik milik klien A dicari di semua berkas klien B, dan sebaliknya.
- Folder template dipindah sementara, lalu instalasi dibuka di browser untuk membuktikan kemandiriannya.
- Template diubah setelah pembuatan, lalu sidik jari instalasi dibandingkan. Arah sebaliknya juga diuji.
- Kegagalan disengaja di setiap langkah: berkas hilang, tempat simpan menolak, dan proses dihentikan paksa.
- Seluruh 309 tes lama tetap dijalankan.

## 13. Urutan pengerjaan

1. Generator, daftar paket, dan metadata.
2. QC dan pengaman.
3. Alat internal.
4. Tes, lalu audit keamanan.
5. Dokumen dan laporan akhir, versi 0.5.0.

Setiap langkah menjadi commit tersendiri di Git lokal.

## 14. Keputusan yang diminta

### A. Kode produk yang tidak dibeli

Data dan fotonya pasti dihapus. Yang perlu diputuskan adalah kode programnya, misalnya label tombol "Kirim pesanan".

| Pilihan | Kelebihan | Kekurangan |
| --- | --- | --- |
| **A1. Kode tetap satu (saran)** | Semua klien memakai HTML yang sama, jadi perbaikan mudah dan sesuai keputusan satu codebase | Orang yang membuka kode sumber bisa melihat label umum produk lain. Tidak ada data klien di sana |
| A2. Kode ikut dipotong | Kode sumber lebih bersih | Ada tiga versi HTML yang harus diuji dan dirawat |

### B. Foto contoh dan foto yang belum jelas

| Pilihan | Akibat |
| --- | --- |
| **B1. Generator berhenti (saran)** | Foto harus dipastikan asli, atau dikosongkan. Bila kosong, tamu melihat "Foto menyusul" |
| B2. Tetap dibuat dengan tanda | Web klien bisa tayang dengan tanda "Gambar contoh" |

### C. Lokasi GPS di foto

**Saran:** titik lokasi dihapus dari salinan foto JPG. Foto asli di folder bahan tidak disentuh. Untuk jenis foto lain, generator memberi WARNING bila menemukannya.

## 15. Batas dan risiko

- Generator tidak bisa memastikan harga, nomor, dan keaslian foto. Pemilik tetap harus mengecek.
- Pratinjau link di WhatsApp sungguhan baru bisa dibuktikan setelah tayang, di Tahap 6. Di tahap ini yang diuji adalah isi HTML-nya.
- Huruf masih diambil dari Google Fonts (T19).
- T04, T27, dan T28 tetap terbuka dan tidak dikerjakan di tahap ini.
- Jalannya di Windows belum bisa diuji dari sini. Kodenya disiapkan untuk Windows, tetapi harus dicoba di PC Anda.
