# Laporan Tahap 2 — Reorganisasi Arsitektur dan Pemisahan Produk

Tanggal: 29 Desember 2026
Versi: 0.2.0
Status: **SELESAI DENGAN CATATAN** (repositori GitHub belum dibuat, baru repositori lokal)

## 1. Ringkasan

- Template klien dan alat internal sudah terpisah folder.
- Tiga paket berjalan dan diatur dari `villa.js`, tanpa mengubah HTML.
- 41 fitur lama tetap lulus. 38 pengujian baru juga lulus.
- Produk 3 terbukti tidak ada di folder yang tayang. Isinya tidak diubah sama sekali.

## 2. Kondisi sebelum perubahan

Berkas berada di folder `web` dan `alat`, belum memakai Git, dan hanya ada pilihan `hanyaPanduan`. Web tidak bisa dipasang tanpa Guest Directory.

## 3. Pekerjaan yang dilakukan

### Repositori

| Hal | Keterangan |
| --- | --- |
| Status | Repositori **lokal**, belum ada di GitHub, jadi belum bisa dilihat siapa pun |
| Kendala | Sesi ini tidak diizinkan membuat repositori GitHub baru (HTTP 403) |
| Commit baseline | `0bd26ac`, tag `v0.1.0`, isinya sama persis dengan 5 berkas awal |
| Commit Tahap 1 | `c0ad69c` |
| Commit pemindahan folder | `b203ff1`, tanpa mengubah isi berkas |
| Commit paket dan dokumen | `25d3d81` |
| Laporan ini | Commit yang bertag `v0.2.0` |
| Cadangan baseline | `cadangan-baseline-v0.1.0.zip`, disimpan pemilik di luar repositori. SHA-256 diawali `392651f1decc7eb4` |
| Deployment otomatis | Tidak ada yang dihubungkan |

### Tiga paket

| Paket | Tampil | Alamat bagian lain |
| --- | --- | --- |
| `website_only` | Web penginapan | `#guest`, `#kamar-3`, dan lainnya tetap di web |
| `guest_directory_only` | Guest Directory | `#rooms`, `#book`, dan lainnya tetap di Guest Directory |
| `complete` | Keduanya | Semua terbuka |

Bagian yang tidak dibeli tidak digambar, jadi datanya boleh dihapus. Isi paket yang salah menampilkan pesan yang jelas, bukan memilih paket lain diam-diam.

### Temuan tambahan

| ID | Status | Keterangan |
| --- | --- | --- |
| T20 | SELESAI | Teks lengkap lisensi MIT ada di `alat-internal/LICENSE` |
| T21 | SELESAI | Nomor contoh di `villa.js` diganti `62xxxxxxxxxxx` |
| T22 | SELESAI DENGAN CATATAN | `cek-isi.py` mengenali 11 pola. Tidak bisa membaca gambar dan tidak menjamin semua rahasia ditemukan |

## 4. File yang dibuat

- `README.md` dan `.gitattributes`
- `alat-internal/LICENSE`
- `skrip/cek-data/cek-isi.py`, `skrip/tes/paket.py`, dan `skrip/buat-klien/README.md`
- `dokumen/`: `arsitektur.md`, `ceklis-qc.md`, `serah-terima.md`, `catatan-versi.md`, `panduan-backup-restore.md`, dan laporan ini
- `.gitkeep` di folder aset, supaya folder kosong ikut tersimpan

## 5. File yang diubah dan dipindahkan

| Dari | Ke | Isi |
| --- | --- | --- |
| `web/index.html` | `template/index.html` | Diubah untuk tiga paket |
| `web/villa.js` | `template/villa.js` | Diubah: `paket`, nomor contoh, dan alamat foto contoh |
| `alat/index.html` | `alat-internal/index.html` | Tidak berubah |
| `alat/qrcode.js` | `alat-internal/qrcode.js` | Tidak berubah |
| `BACA-DULU.md` | `dokumen/panduan-klien-baru.md` | Ditulis ulang. Ceklisnya dipindah ke `ceklis-qc.md` dan `serah-terima.md` |
| `skrip/tes/baseline.py` | Tetap | Alamat folder dan satu pengaturan disesuaikan |

Struktur akhir sama dengan target. Tambahannya hanya `.gitkeep`, `.gitattributes`, dan laporan tahap.

## 6. File yang dihapus

Tidak ada. Pengaturan `hanyaPanduan` diganti `paket`, dan cara mengubahnya ada di `catatan-versi.md`.

## 7. Hasil pengujian

Dijalankan pada salinan Git yang bersih. Lingkungan: Chrome 159, Python 3.13, Linux.

| Pengujian | Jumlah | Lulus | Gagal |
| --- | --- | --- | --- |
| Fitur baseline | 41 | 41 | 0 |
| Website Only | 8 | 8 | 0 |
| Guest Directory Only | 12 | 12 | 0 |
| Complete | 2 | 2 | 0 |
| Paket salah atau kosong | 2 | 2 | 0 |
| Tampilan, rujukan berkas, dan alat internal | 4 | 4 | 0 |
| QR kamar, dibaca dari gambar lalu dibuka | 1 | 1 | 0 |
| Isi folder tayang | 3 | 3 | 0 |
| Pemeriksa isi dan lisensi | 6 | 6 | 0 |

- **Pembanding audit:** 8 dari 8 masalah (T01 sampai T07, dan T11) masih ada, sesuai rencana.
- **Aksesibilitas:** 6 tampilan, 0 pelanggaran menurut axe-core.
- **Pemulihan:** versi `v0.1.0` diambil lagi dari Git, 5 dari 5 berkas cocok.

**Perubahan pada tes lama:** alamat folder, dan P2-07 memakai `guest_directory_only` sebagai pengganti `hanyaPanduan: true`. Yang diperiksa tetap sama.

**Tes yang sempat gagal:** satu tes baru memeriksa halaman sebelum selesai berpindah. Aplikasinya benar, jadi tesnya diberi jeda 0,1 detik.

**Dilewati:** WhatsApp sungguhan, scan dengan HP, foto asli, iPhone, Safari, Firefox, dan Windows.

### Bukti Produk 3 tidak masuk instalasi klien

1. Folder tayang ketiga paket hanya berisi `index.html`, `villa.js`, dan `assets`.
2. `cek-isi.py --tayang template` tidak menemukan bagian alat internal.
3. Saat alat internal sengaja dimasukkan ke folder tayang, pemeriksa menolaknya.

## 8. Temuan baru

| ID | Prioritas | Temuan | Saran |
| --- | --- | --- | --- |
| T23 | P2 | Data bagian yang tidak dibeli tetap terbaca di `villa.js` bila tidak dihapus | Client Generator di Tahap 5 hanya menulis data yang dibeli |
| T24 | P3 | Alat internal belum mencatat paket yang dipilih klien | Tambahkan bersama Client Generator |

## 9. Risiko yang belum terselesaikan

- T01 sampai T04 masih ada. Jangan pasang untuk klien sebelum Tahap 4 selesai.
- Repositori belum ada di GitHub, jadi belum ada salinan daring.
- Judul dan deskripsi halaman masih diganti manual sampai Tahap 3.
- Demo web di Claude masih versi 0.1.0. Alat internal di Claude sama persis dengan versi ini.

## 10. Status acceptance criteria

| Syarat | Status |
| --- | --- |
| Produk 1 dan 2 memakai satu kode | SELESAI |
| Ketiga paket berfungsi sesuai konfigurasi | SELESAI |
| Produk 3 terpisah sepenuhnya | SELESAI |
| Tidak ada fitur lama yang hilang | SELESAI |
| Repositori privat | SELESAI DENGAN CATATAN, baru lokal |

## 11. Rekomendasi tahap berikutnya

Tahap 3, konfigurasi tema, logo, warna, metadata, dan galeri. Belum dimulai dan menunggu persetujuan pemilik.
