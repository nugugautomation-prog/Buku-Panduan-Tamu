# Catatan versi

## 0.19.1, 1 Januari 2027

- Audit: "Baca panduannya" membuka ringkasan bahasa Indonesia di dalam aplikasi, lengkap dengan cara mengubahnya. Bisa dibaca saat tidak ada internet.
- Link resmi foto, skor halaman, dan skor ulasan diganti ke versi bahasa Indonesia. Yang masih berbahasa Inggris diberi keterangan.
- Waktu "sekitar satu jam" untuk pesan ajakan mengulas dihapus, karena tidak tercantum di panduannya.

## 0.19.0, 1 Januari 2027

- Kartu kamar: QR ketiga untuk ulasan Google, tampil bila Link ulasan Google diisi. Tanpa link, kartunya tetap seperti sebelumnya.
- Halaman tamu: halaman ulasan (`#ulasan`) yang dibuka QR itu. Link Google bisa diganti lewat Online-kan, tanpa mencetak ulang kartu.
- Tab Tayang: Pesan WA check-out dalam bahasa Indonesia dan Inggris, siap disalin atau dibuka di WhatsApp. Aplikasi tidak mengirim sendiri.
- Ulasan di Booking.com, Airbnb, dan Agoda belum ditangani.

## 0.18.0, 1 Januari 2027

- Audit: villa yang tertarik, klien, atau beres punya tombol Buat Panduan Tamu. Nama, daftar kamar, dan nama WiFi langsung terisi. Nomor WA pemilik tidak disalin, karena nomor resepsionis bisa berbeda.
- Nama yang sudah ada di Panduan Tamu ditawari sambungan, jadi tidak dibuat dua kali. Menghapus audit tidak menghapus panduan, dan sebaliknya.
- Halaman tamu: tombol Beri ulasan di Google di halaman depan dan halaman Info. Tampil bila Link ulasan Google di Data dasar diisi. Penginapan yang sudah online perlu ditekan Online-kan lagi.
- Hanya link milik Google yang diterima untuk tombol ulasan.

## 0.17.0, 1 Januari 2027

- Menu Audit bergabung dengan aplikasi Panduan Tamu di alamat `/audit`, dengan kata sandi yang sama. Datanya di `panduan-tamu-data/_audit`, terpisah dari isian tamu, jadi tidak ikut tayang.
- Audit tetap terbuka saat home server mati (perlu alamat `https`, lihat `panduan-aplikasi.md`). Perubahan disimpan di HP, lalu dikirim setelah server hidup. Bila dua perangkat mengubah villa yang sama, muncul pilihan.
- Alat audit baru: 4 langkah (Data, Nilai, Pesaing, Umpan), saringan awal, pilihan umpan, tawaran, dan tabel sebelum dan sesudah.
- Unduh cadangan ikut memuat data audit.
- `aplikasi/perbarui.sh`: memperbarui aplikasi dari server sendiri, misalnya lewat Termius.

## 0.16.0, 30 Desember 2026

- Halaman isian: baris yang dihapus bisa dikembalikan dengan tombol Batalkan. Contoh satu bagian bisa disetujui sekaligus. Di atas daftar ada hitungan bagian siap dan tombol ke bagian berikutnya.
- Halaman tamu: foto depan lebih besar dan cerah, tombol dan ikon mengikuti warna penginapan, Darurat jadi satu baris, daftar cara pakai bergaris.
- Menu makanan: baris lebih pendek, dan pesanan yang dipilih selalu terlihat di bawah layar.

## 0.15.0, 30 Desember 2026

- Halaman tamu: penginapan dengan satu kamar tidak menanyakan nomor kamar. Tekan Online-kan lagi supaya berlaku.
- Halaman info tamu: aturan di atas, daftar cara pakai berjudul, tulisan kotak menu lebih pendek.
- Halaman isian lebih cepat di HP: daftar memakai foto kecil, foto disimpan di HP, berkas teks dipadatkan.

## 0.14.3, 30 Desember 2026

- Halaman isian lebih ringkas: tombol bawah satu baris, aturan dan permintaan satu baris per isian, versi Inggris disembunyikan sampai diminta, foto depan di atas.

## 0.14.2, 30 Desember 2026

- Halaman isian: tiap baris jadi kartu tertutup berjudul isinya. Ketuk untuk membuka.

## 0.14.1, 30 Desember 2026

- Halaman isian: daftar contoh yang belum diperiksa. Ketuk satu baris untuk langsung ke tempatnya.

## 0.14.0, 30 Desember 2026

- Halaman isian disusun untuk HP: tiga tombol bawah (Isi, Lihat, Tayang), tiap bagian satu layar, ada Simpan & lanjut.
- Daftar penginapan bergambar foto depan, dengan keadaan online atau jumlah bagian terisi.
- Warna utama mengikuti foto depan. Warna yang dipilih sendiri tidak ditimpa. Penginapan lama yang sudah berwarna tidak berubah.
- Halaman isian bisa dipasang di HP (perlu alamat `https`, lihat `panduan-aplikasi.md`).
- Halaman tamu: tombol memberi respons saat ditekan.

## 0.13.0, 30 Desember 2026

- Halaman isian: tombol Bantu isi dengan contoh. Yang kosong terisi contoh dua bahasa dan ditandai sampai diubah atau dinyatakan benar.

## 0.12.0, 30 Desember 2026

- Halaman depan tamu: info penting jadi kotak kecil, menu 2 kolom, tombol bahasa `ID | EN`.

## 0.11.0, 30 Desember 2026

- Halaman depan Panduan Tamu dirombak: foto depan lebih menyatu, info penting di atas, tombol WhatsApp resepsionis, dan satu baris keterangan di tiap menu.
- Di layar pertama HP sekarang: nama, info penting, dan tombol WhatsApp. Menu lengkapnya sedikit digulir.

## 0.10.0, 30 Desember 2026

- Tombol Jeda: tamu yang scan QR melihat pemberitahuan dua bahasa. Online-kan menayangkan panduan lagi di alamat yang sama.
- Unduh cadangan: satu ZIP berisi isian, foto, dan catatan online semua penginapan.

## 0.9.0, 30 Desember 2026

- Tombol Hapus penginapan: nama diketik ulang, halaman di Cloudflare ikut dihapus, data di server dipindah ke folder `_terhapus`.

Belum ada: unduh cadangan.

## 0.8.0, 30 Desember 2026 (Panduan Tamu Tahap 1, Bagian 3)

- Tombol Cetak kartu kamar: lembar A4 berisi 4 kartu, QR Panduan Tamu (dengan nomor kamar) dan QR WiFi.
- Kartu hanya dibuat bila panduan sedang online.

Belum ada: unduh cadangan dan hapus penginapan.

## 0.7.0, 30 Desember 2026 (Panduan Tamu Tahap 1, Bagian 2)

Versi generator 1.1.0.

- Tombol Online-kan: panduan bisa dibuka tamu dari mana saja lewat alamat `workers.dev`.
- Kembalikan versi sebelumnya dan Matikan.
- Halaman tamu memakai pengaman browser dan tidak muncul di Google.
- Token Cloudflare sekarang perlu izin Workers Scripts: Edit.

Belum ada: cetak kartu kamar, unduh cadangan, dan hapus penginapan.

## 0.6.0, 29 Desember 2026 (Panduan Tamu Tahap 1, Bagian 1)

Versi generator 1.1.0.

- Halaman isian di home server: data dan foto tiap penginapan, lalu lihat contoh. Lihat `panduan-aplikasi.md`.
- Panduan Tamu bisa memakai foto depan, menu, cara pakai, dan wisata. Semuanya boleh kosong.
- Versi Inggris dibuat otomatis lewat Workers AI dan bisa diperbaiki.
- Beberapa kalimat untuk tamu dibuat lebih mudah dipahami.

Belum ada: tombol online, cetak kartu kamar, dan unduh cadangan.

## 0.5.1, 29 Desember 2026 (perbaikan setelah uji Windows)

Versi generator 1.0.1. Halaman untuk tamu tidak berubah.

- Pemindahan folder dicoba ulang sekitar 3 detik bila Windows menguncinya (T34), dan pesan gagalnya memberi saran (T41).
- Bila gagal, hanya berkas buatan generator yang dihapus dari folder tujuan (T35).
- Nama gambar yang bermasalah di Windows ditolak (T40).
- `villa.js` berformat UTF-16 disebut formatnya (T42).
- Pemeriksa rahasia berjalan di Windows tanpa setelan `PYTHONUTF8` (T37).
- Tes diperbaiki: T36, T38, T39.

**Yang berubah bagi bahan lama:** gambar bernama seperti `con.jpg` atau `depan .jpg` sekarang ditolak. Ganti namanya.

**Panduan uji Windows ditulis untuk 0.5.0.** Di 0.5.1, langkah 10a memakai alat yang hanya menolak sekali, jadi hasilnya justru "BERHASIL" karena dicoba ulang.

## 0.5.0, 29 Desember 2026 (Tahap 5)

- Client Generator membuat folder klien untuk tiga paket. Versi generator 1.0.0.
- Data dan foto yang tidak dibeli tidak ikut ke klien (T23).
- Setiap instalasi punya ID, manifest, dan catatan di alat internal (T24).
- Judul, deskripsi, dan pratinjau link ditulis langsung di HTML (T25).
- Foto contoh atau belum jelas menghentikan pembuatan. Titik GPS dihapus dari salinan JPG.
- QC mandiri dengan 16 pemeriksaan.
- `villa.js` mendapat `metadata.alamat`, dan `metadata.ogGambar` boleh berupa foto di folder bahan.

**Berkas `villa.js` versi 0.4.0 tetap bisa dipakai** sebagai bahan, asalkan setiap foto sudah memakai `contoh: false`.

## 0.4.0, 29 Desember 2026 (Tahap 4)

- Data yang salah tulis menampilkan pesan jelas, bukan halaman kosong (T01).
- Nomor WhatsApp diperiksa dan dirapikan otomatis. Nomor kosong atau salah mematikan tombol dan memberi penjelasan (T02, T03).
- Alat internal di PC tidak lagi saling menimpa di dua tab. Bila bentrok, Anda yang memilih (T04).
- Cadangan diperiksa seluruhnya sebelum dimasukkan (T05).
- Bagian yang tidak wajib boleh dihapus dari `villa.js` (T06).
- Setiap foto punya status, termasuk foto utama (T07, T26).
- Kontak resepsionis dan darurat diperiksa (T11).
- Pemeriksa baru `cek-klien.mjs` dengan ERROR, WARNING, dan INFO.

**Yang berubah bagi berkas `villa.js` versi 0.3.0:** tetap bisa dibaca, tetapi foto tanpa `contoh: false` sekarang diberi tanda "Belum dipastikan foto asli". Nomor yang terlalu pendek atau salah bentuk ditolak.

**Data alat internal versi lama** terbaca tanpa langkah tambahan. Setelah dipakai di versi ini, jangan membuka data yang sama dengan alat versi lama, karena versi lama masih bisa menimpa.

## 0.3.0, 29 Desember 2026 (Tahap 3)

- Nama, logo, ikon, warna, huruf, dan bentuk tombol diatur dari `tema` di `villa.js` (T08).
- Judul dan keterangan halaman diatur dari `metadata` (T09, sebagian. Lihat T25).
- Galeri foto dengan saringan dan foto besar.
- Bagian baru yang boleh dikosongkan: `profil`, `galeri`, `aturan`, dan `transportasi`.
- Ilustrasi tidak lagi tampil di web klien (T07, bagian tampilan).
- Bagian yang kosong tidak meninggalkan judul.
- `template/villa.js` menjadi placeholder. Data Villa Kelapa Miring pindah ke `dokumen/contoh-konfigurasi/`.

**Berkas `villa.js` versi 0.2.0 tetap bisa dipakai** tanpa diubah. Bagian yang belum ada memakai bawaan.

## 0.2.0, 29 Desember 2026 (Tahap 2)

- Folder ditata menjadi `template`, `alat-internal`, `skrip`, dan `dokumen`.
- Pengaturan `paket` menggantikan `hanyaPanduan`, dengan tiga pilihan.
- Lisensi MIT untuk pembuat QR dilengkapi (T20).
- Nomor telepon contoh diganti penanda kosong (T21).
- Pemeriksa isi berkas ditambahkan (T22).
- Tes tiga paket dan QR ditambahkan.

**Yang berubah bagi pengguna versi lama:** `hanyaPanduan` tidak lagi dibaca. Ganti `hanyaPanduan: true` menjadi `paket: "guest_directory_only"`, dan `hanyaPanduan: false` menjadi `paket: "complete"`.

## 0.1.0, 28 Desember 2026

Kondisi awal: web dua bahasa, Guest Directory, dan alat audit.
