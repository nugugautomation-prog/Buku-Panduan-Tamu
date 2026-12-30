# Laporan Tahap 1 — Pengamanan Proyek dan Baseline

Tanggal: 29 Desember 2026
Versi awal: 0.1.0
Status: **SELESAI DENGAN CATATAN** (repositori Git menunggu persetujuan pemilik)

## 1. Ringkasan

Kondisi awal sudah diamankan dan terbukti bisa dipulihkan. Kode ketiga produk tidak diubah.

- 5 berkas asli dicadangkan bersama sidik jarinya.
- 41 pengujian fitur lulus, 0 gagal.
- 8 masalah dari audit terbukti masih ada dan dicatat sebagai pembanding.
- Tidak ditemukan data pengguna, password, atau kunci rahasia di dalam proyek.

## 2. Kondisi sebelum perubahan

| Berkas | Produk | Ukuran | SHA-256 (16 huruf pertama) |
| --- | --- | --- | --- |
| `web/index.html` | 1 dan 2 | 35.006 byte | `db3a49d4a4c08e81` |
| `web/villa.js` | 1 dan 2 | 11.004 byte | `884ee5c043ea4258` |
| `alat/index.html` | 3 | 57.525 byte | `2b0f41d4ef9fb87a` |
| `alat/qrcode.js` | 3 | 56.694 byte | `79ec86f82856005b` |
| `BACA-DULU.md` | Panduan | 2.530 byte | `d7523d01ded1c160` |

- Folder kerja sama persis dengan zip terakhir yang dikirim ke pemilik.
- Versi yang dibuka di Claude juga sama persis dengan berkas ini.
- Belum ada Git, sehingga tidak ada perubahan yang belum disimpan.
- Penyimpanan alat audit di Claude masih kosong. Belum ada calon klien yang tercatat.
- Data yang mungkin tersimpan di browser PC pemilik tidak bisa diperiksa dari sini.

## 3. Pekerjaan yang dilakukan

1. Memeriksa struktur, isi, dan kesamaan semua salinan proyek.
2. Mendata fitur yang berfungsi.
3. Membuat cadangan baseline, lalu memulihkannya di folder lain dan mengujinya lagi.
4. Membuat aturan `.gitignore` dan mengujinya di folder sementara.
5. Mencari nomor telepon, email, dan kunci rahasia di semua berkas.
6. Membuat tes baseline yang bisa dijalankan ulang setelah setiap tahap.

## 4. File yang dibuat

| File | Kegunaan |
| --- | --- |
| `.gitignore` | Mencegah data prospek, cadangan, kartu QR, dan folder klien masuk ke Git |
| `skrip/tes/baseline.py` | Tes ulang seluruh fitur |
| `dokumen/laporan-tahap-1.md` | Laporan ini |
| `cadangan-baseline-v0.1.0.zip` | Cadangan 5 berkas asli, disimpan di luar proyek |

## 5. File yang diubah

Tidak ada.

## 6. File yang dihapus

Tidak ada.

## 7. Hasil pengujian

Lingkungan: Chrome 159, Python 3.13, Playwright 1.63, di komputer Linux.

| Kelompok | Jumlah | Lulus | Gagal |
| --- | --- | --- | --- |
| Produk 1, Accommodation Website | 8 | 8 | 0 |
| Produk 2, Digital Guest Directory | 11 | 11 | 0 |
| Produk 3, Internal Toolkit | 15 | 15 | 0 |
| Tampilan di lebar 320, 390, 768, dan 1280 | 4 | 4 | 0 |
| Keamanan dan error JavaScript | 3 | 3 | 0 |
| **Jumlah fitur** | **41** | **41** | **0** |

Delapan pengujian lain memastikan masalah T01, T02, T03, T04, T05, T06, T07, dan T11 masih ada. Setelah diperbaiki, hasilnya akan berubah menjadi "SUDAH BERUBAH", dan tes itu perlu diperbarui.

Uji pemulihan: 5 dari 5 sidik jari cocok, dan 49 pengujian memberi hasil yang sama pada salinan yang dipulihkan.

Uji `.gitignore`: 9 contoh berkas terlarang tidak ada yang ikut. Contohnya kartu QR, cadangan, data prospek, dan folder klien.

**Dilewati, karena tidak bisa dilakukan dari sini:**

- Mengirim WhatsApp sungguhan.
- Scan QR dengan HP.
- Foto asli.
- Menyimpan data di alat audit lewat aplikasi Claude yang sebenarnya.
- iPhone, Safari, dan Firefox.

### Daftar fitur yang harus dipertahankan

**Produk 1**

- Tampilan kamar, harga, fasilitas, jarak, dan tanya jawab.
- Dua bahasa, dan isian tidak hilang saat bahasa diganti.
- Pemeriksaan tanggal dan jumlah tamu.
- Pesan pemesanan otomatis ke nomor pemesanan.
- Link OTA yang hanya tampil bila diisi.

**Produk 2**

- Halaman depan dengan 5 tombol.
- Nomor kamar terisi dari QR dan wajib ada sebelum mengirim.
- Menu dengan jumlah, total, dan catatan alergi.
- Wisata dengan saringan, link Maps, dan permintaan sopir atau guide.
- Permintaan bantuan dan pertanyaan bebas ke resepsionis.
- Halaman darurat.
- Bisa dipasang tanpa web.

**Produk 3**

- Daftar calon klien, status, dan penolakan nama ganda.
- Cek singkat, pesan umpan, pengingat 4 hari, dan pesan susulan.
- Rekomendasi tawaran, cek lengkap, dan laporan pemilik.
- Rincian pekerjaan, daftar bahan, dan langkah kerja.
- Lima pesan siap kirim.
- Kartu QR per kamar dan lembar cetak A4.
- Cadangan dan pemulihan.

## 8. Temuan baru

| ID | Prioritas | Temuan | Saran |
| --- | --- | --- | --- |
| T20 | P2 | `alat/qrcode.js` hanya mencantumkan link ke lisensi MIT, belum teks lengkapnya | Tambahkan berkas lisensi di Tahap 2 |
| T21 | P3 | Nomor contoh `6281234567890` ada di catatan `web/villa.js` baris 10 dan 13. Nomor itu tidak dipakai aplikasi | Ganti dengan contoh yang jelas bukan nomor asli, misalnya `62xxxxxxxxxxx` |
| T22 | P2 | Nama berkas "password" atau "token" diabaikan Git, tetapi isi berkas tetap harus diperiksa sendiri | Tambahkan pemeriksaan isi di skrip cek data |

## 9. Risiko yang belum terselesaikan

| Risiko | Penjelasan | Sementara ini |
| --- | --- | --- |
| Masalah P0 T01 sampai T04 masih ada | Sesuai rencana, diperbaiki di Tahap 4 | Jangan pasang untuk klien |
| Belum ada riwayat versi | Git menunggu persetujuan | Gunakan cadangan baseline |
| Cadangan hanya aman bila disimpan pemilik | Ruang kerja ini sementara | Simpan zip di PC dan satu tempat lain |
| Alat di PC bisa kehilangan data antar-tab | T04 | Pakai alat dari Claude, dengan satu tab saja |

## 10. Status acceptance criteria

| Syarat | Status | Bukti |
| --- | --- | --- |
| Kondisi awal dapat dipulihkan | SELESAI | Uji pemulihan, 5 dari 5 cocok |
| Tidak ada data pengguna yang hilang | SELESAI | Tidak ada berkas yang diubah atau dihapus |
| Fitur awal terdokumentasi | SELESAI | Bagian 7 |
| Tidak ada data sensitif masuk repository | SELESAI DENGAN CATATAN | Repositori belum dibuat. Aturannya sudah diuji |

## 11. Rekomendasi tahap berikutnya

Tahap 2, reorganisasi folder dan tiga pilihan paket. Berkas yang akan terdampak: `web/index.html`, `web/villa.js`, `alat/`, `BACA-DULU.md`, dan alamat berkas di `skrip/tes/baseline.py`.

Tahap 2 belum dimulai dan menunggu persetujuan pemilik.
