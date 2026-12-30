# Panduan Client Generator

Generator membuat folder klien yang siap diunggah. Ibarat cetakan kue: bahannya dari klien, cetakannya template, dan tiap kue keluar terpisah.

## Yang diperlukan

- PC dengan Node.js versi 22 atau lebih baru, dari `https://nodejs.org`. Generator tidak bisa dijalankan dari HP.
- Folder proyek ini.
- Satu folder untuk data klien, **di luar folder proyek**.

Contoh susunan di PC:

```
Hospitality/
├── hospitality-digital/     proyek ini
├── bahan/
│   └── villa-mawar/         bahan dari klien
└── klien/                   tempat hasil
```

## Enam hal yang perlu dibedakan

| Nama | Isinya | Diberikan ke siapa |
| --- | --- | --- |
| Folder bahan | `villa.js` lengkap dan foto asli dari klien. Satu-satunya tempat mengubah isi | Disimpan sendiri |
| Folder hasil | `klien-nama-villa/`, buatan generator | Disimpan sendiri |
| Folder `web` | Bagian yang tayang, berada di dalam folder hasil | Diunggah ke hosting klien |
| `manifest.json` | Kartu identitas: ID, paket, versi, dan sidik jari berkas | Disimpan sendiri |
| `laporan-qc.md` | Hasil pemeriksaan dan daftar yang harus dicek orang | Dibaca bersama pemilik |
| `catatan-alat.json` | Ringkasan untuk ditempel ke alat internal | Disimpan sendiri |

## Langkah 1. Siapkan bahan

1. Buat folder, misalnya `bahan/villa-mawar`.
2. Salin `template/villa.js` ke folder itu.
3. Buat `assets/foto` dan `assets/icons` di dalamnya, lalu isi fotonya.
4. Isi `villa.js` mengikuti `panduan-konfigurasi.md`. Yang sering terlupa:
   - `paket` sesuai yang dibeli
   - `contoh: false` di bagian atas
   - `contoh: false` pada setiap foto yang sudah dipastikan asli
   - `metadata.alamat` bila domain sudah ada
5. Cek dulu bila mau: `node skrip/cek-data/cek-klien.mjs ../bahan/villa-mawar --bahan`

Isi semua data yang Anda punya, termasuk bagian yang belum dibeli. Generator yang memilahnya. Tulisan bawaan di bagian yang tidak dibeli juga tidak menghalangi.

## Langkah 2. Jalankan generator

Buka terminal di folder proyek, lalu ketik:

```
node skrip/buat-klien/buat-klien.mjs
```

Jawab tiga pertanyaan: folder bahan, paket (1, 2, atau 3), dan tempat hasil. Di Windows, folder bisa diseret ke jendela terminal supaya alamatnya tertulis sendiri.

Bisa juga langsung satu baris:

```
node skrip/buat-klien/buat-klien.mjs ../bahan/villa-mawar --paket complete --tujuan ../klien
```

Nama folder dibuat dari nama penginapan. Untuk menentukan sendiri, tambahkan `--folder klien-nama-lain`.

## Langkah 3. Baca hasilnya

- **BERHASIL:** buka `laporan-qc.md`, lalu bahas semua WARNING dengan pemilik.
- **TIDAK JADI:** penyebabnya tertulis. Perbaiki di folder bahan, lalu jalankan lagi. Tidak ada folder klien yang dibuat.

## Langkah 4. Catat di alat internal

1. Buka alat internal, lalu buka villa yang benar. Statusnya harus sudah klien.
2. Di bagian **Instalasi klien**, tempel isi `catatan-alat.json` atau pilih berkasnya. Bila `manifest.json` ikut dipilih, keduanya dicocokkan.
3. Tekan **Catat instalasi**.

Alat internal tidak bisa membaca folder di PC sendiri, dan tidak tersinkron otomatis antara PC dan Claude. Pindahkan dengan cadangan.

## Langkah 5. Kerjakan ceklis

Kerjakan `ceklis-qc.md`. Penayangan ke hosting dibahas di Tahap 6.

## Contoh hasil

### website_only

```
klien-villa-mawar/
├── web/
│   ├── index.html
│   ├── villa.js              tanpa menu, wisata, dan darurat
│   └── assets/
│       ├── foto/             foto utama, kamar, galeri, pratinjau link
│       └── icons/            logo dan favicon
├── manifest.json
├── laporan-qc.md
└── catatan-alat.json
```

### guest_directory_only

```
klien-villa-mawar/
├── web/
│   ├── index.html
│   ├── villa.js              tanpa kamar, harga, galeri, dan OTA
│   └── assets/
│       ├── foto/             hanya foto pratinjau link, bila ada
│       └── icons/
├── manifest.json
├── laporan-qc.md
└── catatan-alat.json
```

### complete

```
klien-villa-mawar/
├── web/
│   ├── index.html
│   ├── villa.js              data kedua produk
│   └── assets/
│       ├── foto/             semua foto yang disebut di data
│       └── icons/
├── manifest.json
├── laporan-qc.md
└── catatan-alat.json
```

Foto yang tidak disebut di `villa.js` tidak pernah disalin.

## Bila klien ingin mengubah isi

Ubah di **folder bahan**, lalu buat instalasi baru dengan nama lain. Jangan mengubah isi folder `web` langsung, karena QC akan melaporkannya sebagai "berubah setelah dibuat".

Hal yang sama berlaku bila template diperbarui. Klien lama tidak ikut berubah sampai Anda membuatkan yang baru.

## Folder sudah ada

Generator tidak punya pilihan menimpa. Folder kosong dan nama yang hanya beda huruf besar kecil juga dianggap sudah ada. Pakai nama yang disarankan, misalnya `klien-villa-mawar-2`.

## Proses terhenti di tengah jalan

| Yang terlihat | Artinya | Yang dilakukan |
| --- | --- | --- |
| Folder berawalan `.sementara-`, berisi `BELUM-JADI.txt` | Sisa proses yang mati, misalnya karena listrik padam | Boleh dihapus bila tidak ada generator yang sedang berjalan |
| Folder `klien-…` tanpa `manifest.json` | Mati tepat saat dipindahkan. **Belum jadi** | Jangan dipakai. Hapus sendiri, lalu buat lagi |

Generator memberi tahu bila ada sisa, tetapi tidak menghapusnya sendiri. Folder bahan tidak pernah diubah.

## Bila muncul EPERM, EACCES, atau EBUSY

Artinya Windows sedang memegang atau melarang foldernya. Generator mencoba ulang pemindahan sekitar 3 detik sebelum menyerah. Bila tetap gagal:

1. Tutup Explorer atau program yang membuka folder itu, lalu ulangi.
2. Pastikan tempat hasil tidak di dalam OneDrive.
3. Buka Windows Security, lalu Protection history. **Jangan mematikan antivirus.**

Bila ada berkas lain yang masuk ke folder tujuan saat proses berjalan, folder itu tidak dihapus. Hanya berkas buatan generator yang dibersihkan.

## Memeriksa ulang folder klien

```
node skrip/buat-klien/qc-hasil.mjs ../klien/klien-villa-mawar --bahan ../bahan/villa-mawar
```

Dengan `--bahan`, setiap tulisan milik produk yang tidak dibeli dicari di semua berkas hasil. Tanpa itu, yang diperiksa hanya nama bagiannya.

## Foto

- Foto contoh dan foto yang belum dipastikan asli menghentikan generator. Generator tidak pernah mengubah statusnya.
- Foto JPG dibersihkan di salinannya: titik GPS, merek HP, waktu, dan keterangan lain dihapus. Yang disisakan hanya arah foto dan profil warna.
- PNG dan WEBP tidak dibersihkan. Bila ada titik GPS, muncul WARNING. Simpan ulang sebagai JPG.
- Foto kosong boleh. Tamu melihat "Foto menyusul".

## Mencoba di Windows

Versi 0.5.0 sudah diuji di Windows 11 (`LAPORAN-UJI-WINDOWS.md`). Untuk PC lain, kerjakan `TAHAP-6A-PANDUAN-TEST-WINDOWS.md`.
