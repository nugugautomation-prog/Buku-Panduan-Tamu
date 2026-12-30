# Laporan Tahap 4 — Validasi Data dan Perbaikan P0/P1

Tanggal: 29 Desember 2026
Versi: 0.4.0
Status: **SELESAI DENGAN CATATAN** (sisa risiko T04 dan percobaan di HP asli, lihat bagian 13)

## 1. Ringkasan

- Kesembilan temuan tahap ini (T01 sampai T07, T11, T26) sudah diperbaiki dan punya tes.
- Pemeriksa data klien selesai, dengan hasil ERROR, WARNING, dan INFO.
- 309 tes dijalankan dari salinan bersih: 309 lulus, 0 gagal, 0 dilewati.
- Tidak ada repo daring, deployment, backend, database baru, atau pembuat klien yang dikerjakan.

## 2. Kondisi sebelum perubahan

Diperiksa pada commit `54d0d05`, tag `v0.3.0`, tanpa perubahan yang belum disimpan.

| Tes | Hasil |
| --- | --- |
| Baseline | 42 lulus, 7 masalah diketahui (T01 sampai T06, T11) |
| Paket | 38 lulus |
| Tema | 49 lulus |

Belum ada data calon klien di akun Claude, jadi tidak ada data nyata yang terpengaruh.

## 3. Perbaikan T01 sampai T04

| Kode | Sebelum | Sekarang | Status |
| --- | --- | --- | --- |
| T01 | Satu koma hilang mengosongkan web | "Halaman ini belum siap" dan penyebabnya. Tidak ada data contoh yang tampil | SELESAI |
| T02 | Nomor kosong menampilkan pesan contoh | Tombol mati dengan penjelasan, dan pemeriksa menolak | SELESAI |
| T03 | `08…` menghasilkan link salah | `08`, `628`, `+628`, spasi, dan tanda hubung dirapikan. Nomor tidak jelas ditolak, tidak ditebak | SELESAI |
| T04 | Tab terakhir menimpa semua villa | Digabung per villa. Bila bentrok, pengguna memilih | SELESAI DENGAN CATATAN |

Nomor resepsionis yang salah tulis tidak dialihkan diam-diam ke nomor pemesanan. Tombolnya mati supaya kesalahannya ketahuan.

## 4. Perbaikan T05 sampai T07

| Kode | Sekarang | Status |
| --- | --- | --- |
| T05 | Semua tanggal dan bentuk data diperiksa dulu. Satu bagian salah, seluruh cadangan ditolak, bagiannya disebut, dan daftar tidak berubah. Cadangan lama tetap diterima | SELESAI |
| T06 | 19 bagian tidak wajib diuji dengan dihapus satu per satu. Halaman tetap jalan dan tidak diisi data karangan | SELESAI |
| T07 | `contoh: false` asli, `true` contoh, tidak ditulis berarti "Belum dipastikan foto asli" | SELESAI |

## 5. Perbaikan T11 dan T26

- **T11, SELESAI.** Telepon resepsionis dan minimal satu nomor darurat wajib untuk paket yang memuat Panduan Tamu. Klinik yang belum ada selalu diingatkan. Tombol telepon hanya muncul bila nomornya bisa ditekan.
- **T26, SELESAI.** Foto utama punya status, keterangan, dan tanda yang sama dengan foto lain. Bila kosong, hilang, atau rusak, yang tampil latar polos.

## 6. Pemeriksa konfigurasi

`node skrip/cek-data/cek-klien.mjs ALAMAT-FOLDER`

- Memeriksa semua hal yang diminta, mengikuti paket yang dibeli.
- Salah tulis disebut lengkap dengan nomor barisnya.
- Template kosong dan kedua contoh konfigurasi terbukti ditolak untuk produksi.
- Isi rahasia yang ditemukan tidak ikut dicetak.
- T23 dan T25 diperingatkan sebagai WARNING, belum diselesaikan.

Pemeriksa tidak tahu apakah nomor, harga, dan foto benar. Rinciannya di `panduan-validasi.md`.

## 7. File yang dibuat

| File | Isi |
| --- | --- |
| `skrip/cek-data/cek-klien.mjs` | Pemeriksa data klien |
| `skrip/cek-data/pola.json` | Pola rahasia, dipakai dua pemeriksa |
| `skrip/tes/data.py` | 105 tes template dan pemeriksa |
| `skrip/tes/simpan.py` | 68 tes dua tab, cadangan, dan simpanan |
| `dokumen/panduan-validasi.md` | Panduan pemeriksaan |
| `dokumen/penyimpanan-alat.md` | Cara Produk 3 menyimpan data |
| `dokumen/daftar-temuan.md` | Status semua temuan |
| `dokumen/laporan-tahap-4.md` | Laporan ini |

## 8. File yang diubah

- `template/index.html` dan `template/villa.js`
- `alat-internal/index.html`
- `skrip/cek-data/cek-isi.py`: membaca pola dari `pola.json`, polanya sama
- `skrip/tes/baseline.py` dan `skrip/tes/tema.py`
- `dokumen/contoh-konfigurasi/villa-kelapa-miring.js`: catatan bentuk nomor
- `README.md`, `arsitektur.md`, `catatan-versi.md`, `ceklis-qc.md`, `panduan-klien-baru.md`, `panduan-konfigurasi.md`, `panduan-backup-restore.md`

**Tes lama yang diubah, dan alasannya:**

| Tes | Perubahan | Alasan |
| --- | --- | --- |
| Baseline, nomor karangan | `628111` menjadi 12 angka | Nomor terlalu pendek sekarang ditolak |
| Baseline T01 sampai T06, T11 | Dari membuktikan masalahnya ada menjadi membuktikan perbaikannya | Masalahnya sudah diperbaiki |
| Tema, dua tes foto asli | Menulis `contoh: false` | Foto tanpa status tidak lagi dianggap asli |

Tidak ada tes yang dihapus.

## 9. File yang dihapus

Tidak ada.

## 10. Hasil seluruh pengujian

Dari `git clone` bersih:

| Tes | Jumlah | Lulus | Gagal | Dilewati |
| --- | --- | --- | --- | --- |
| Baseline | 49 | 49 | 0 | 0 |
| Paket | 38 | 38 | 0 | 0 |
| Tema | 49 | 49 | 0 | 0 |
| Data | 105 | 105 | 0 | 0 |
| Simpan | 68 | 68 | 0 | 0 |
| **Total** | **309** | **309** | **0** | **0** |

- Aksesibilitas: 0 pelanggaran di 42 tampilan lama dan 11 tampilan baru, terang dan gelap.
- Error JavaScript pada pemakaian normal: 0.
- `cek-isi.py` menandai 12 baris di seluruh proyek. Semuanya sudah dibaca: nomor dan WiFi karangan di berkas tes, satu contoh di laporan Tahap 1, dan label "Password" di alat internal. Folder `template` bersih.

Yang diminta dan tempat ujinya:

| Skenario | Tes |
| --- | --- |
| Salah tulis, `VILLA` tidak ada | Data, bagian T01 |
| WA kosong, 08, 628, +628, tidak benar | Data, bagian T02 dan T03 |
| Dua tab dan bentrok | Simpan, lihat bagian 11 |
| Cadangan bertanggal benar dan salah | Simpan, bagian Cadangan |
| Bagian tidak wajib dihapus | Data, bagian T06 |
| Foto contoh, asli, hilang, foto utama gagal | Data, bagian T07 dan T26 |
| Kontak darurat kosong | Data, bagian T11 |
| Pemeriksaan rahasia | Data dan Paket |

## 11. Bukti pengujian dua tab

Dua tab sungguhan di satu Chrome, memakai satu `localStorage`. Semua skenario dijalankan dua kali: dibuka dari berkas dan lewat server lokal.

| Skenario | Hasil |
| --- | --- |
| Tab 1 mengubah Vila Aster, tab 2 mengubah Vila Bakung | Keduanya tersimpan |
| Mengetik bergantian 25 kali | Tidak ada yang hilang |
| Dua tab menulis bersamaan, masing-masing 200 kali | Tidak ada yang hilang |
| Vila Aster diubah di dua tab, kabar perubahan ditahan | Simpanan tidak ditimpa, peringatan muncul |
| Simpan keduanya | Dua versi ada |
| Pakai salah satu | Dijelaskan dulu, baru diganti |
| Batal, muat ulang, atau tutup tab sebelum memilih | Tidak ada yang hilang |
| Tab lain berubah lagi saat memilih | Ditanya ulang |
| Dihapus di satu tab, diubah di tab lain | Ditanya dulu |
| Isi usang tertulis kembali | Dikenali dari nomor versi, lalu dipulihkan |

**Tes ini terbukti menangkap masalahnya.** Saat dijalankan pada kode v0.3.0, 52 dari 63 tes gagal, termasuk tes menyimpan villa berbeda di dua tab. Sebagian gagal karena tombolnya memang belum ada di versi lama.

Tes menulis bersamaan juga menemukan satu kesalahan di perbaikan pertama saya: peringatan bentrok palsu. Itu sudah diperbaiki, lalu seluruh tes diulang tiga kali.

"Kabar ditahan" adalah tiruan untuk tab yang tertidur. Tab yang benar-benar ditidurkan Chrome belum diuji.

## 12. Temuan baru

| Kode | Tingkat | Temuan | Rencana |
| --- | --- | --- | --- |
| T27 | P2 | Di Claude, villa yang sama diubah di dua perangkat bersamaan masih memakai simpanan terakhir | Tahap 7 |
| T28 | P3 | Browser menyembunyikan nomor baris yang salah bila halaman dibuka langsung dari berkas | Halaman mengarahkan ke pemeriksa |

Satu masalah lain ditemukan dan langsung diperbaiki: saat data browser dipindah ke akun Claude, villa yang rusak bisa ikut terhapus dari browser. Sekarang simpanan browser hanya dibersihkan bila semua isinya sudah sama di akun.

## 13. Risiko tersisa

- **T04:** bila dua tab menulis di saat yang persis sama lalu salah satunya langsung ditutup, ketikan terakhirnya masih mungkin hilang.
- Versi lama alat internal masih bisa menimpa data bila dibuka di browser yang sama.
- T23 dan T25 belum selesai. Baru diperingatkan.
- Penyimpanan di Claude diuji dengan database tiruan, belum di akun sungguhan.
- Belum pernah diuji: pengiriman WA sungguhan, HP asli, Safari, Firefox, Windows, dan foto asli.
- Bentuk nomor yang benar belum berarti nomornya aktif.

## 14. Status acceptance criteria

| Kriteria | Status |
| --- | --- |
| Salah tulis terdeteksi sebelum halaman dipakai | SELESAI |
| Data contoh tidak tampil sebagai data produksi | SELESAI |
| Nomor WA wajib, diperiksa, dan dirapikan | SELESAI |
| Perubahan tab lain tidak ditimpa diam-diam | SELESAI DENGAN CATATAN |
| Cadangan rusak tidak merusak data | SELESAI |
| Bagian tidak wajib boleh kosong | SELESAI |
| Status setiap foto jelas | SELESAI |
| Kontak darurat diperiksa tanpa mengarang nomor | SELESAI |
| Pemeriksa dengan ERROR, WARNING, INFO | SELESAI |
| Semua tes lama tetap lulus | SELESAI, dengan penyesuaian di bagian 8 |
| Dokumentasi diperbarui | SELESAI |
| Client Generator | Belum dikerjakan, sesuai batas tahap |

## 15. Rekomendasi Tahap 5

1. Client Generator membuat folder klien baru dari template.
2. Hanya menulis data dan foto paket yang dibeli (T23).
3. Menulis judul, keterangan, dan pratinjau link langsung ke HTML (T25).
4. Mencatat paket dan versi template tiap klien (T24).
5. Menjalankan `cek-klien.mjs` otomatis dan berhenti bila ada ERROR.

**Tahap 5 belum dimulai dan menunggu persetujuan pemilik proyek.**
