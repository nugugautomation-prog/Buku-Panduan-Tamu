# Daftar temuan audit

SELESAI hanya ditulis bila ada tes atau pemeriksaan yang membuktikannya.

| Kode | Temuan | Status | Bukti atau rencana |
| --- | --- | --- | --- |
| T01 | Salah tulis mengosongkan web | SELESAI | `data.py` bagian T01, `baseline.py` T01 |
| T02 | Nomor WA kosong menampilkan pesan contoh | SELESAI | `data.py` bagian T02, `baseline.py` T02 |
| T03 | Nomor 08 tidak diubah ke 62 | SELESAI | `data.py` bagian T03, `baseline.py` T03 |
| T04 | Dua tab saling menimpa di PC | SELESAI DENGAN CATATAN | `simpan.py`. Sisa risikonya di `penyimpanan-alat.md` |
| T05 | Cadangan rusak mengunci daftar | SELESAI | `simpan.py` bagian Cadangan |
| T06 | Bagian yang hilang menimbulkan error | SELESAI | `data.py` bagian T06 |
| T07 | Ilustrasi atau foto contoh tampil seolah asli | SELESAI | `data.py` bagian T07, `tema.py` |
| T08 | Identitas dan tema tertulis di HTML | SELESAI | `tema.py` |
| T09 | Judul dan pratinjau link | SELESAI DENGAN CATATAN | Lihat T25 |
| T10 | Belum ada Git | SELESAI DENGAN CATATAN | Git lokal ada. Repo daring ditunda sampai di PC pemilik |
| T11 | Nomor darurat dan resepsionis tidak diperiksa | SELESAI | `data.py` bagian T11 dan pemeriksa |
| T12 | WA sungguhan, foto asli, link OTA, dan QR di HP belum dicoba | BELUM | Tahap 6 |
| T13 | Ceklis QC, serah terima, riwayat, dan pengingat rawat belum ada di alat | BELUM | Tahap 7 |
| T14 | Tidak ada pilihan web tanpa Guest Directory | SELESAI | `paket.py` |
| T15 | Header keamanan belum ada, folder alat bisa ikut terunggah | BELUM | Tahap 6 |
| T16 | Baris kode terlalu panjang | BELUM | Tidak memengaruhi pengguna |
| T17 | Tes belum ada di proyek | SELESAI | `skrip/tes/` |
| T18 | Isi web muncul setelah JavaScript, dua bahasa memakai satu alamat | BELUM | Dipertimbangkan bersama T25 |
| T19 | Huruf diambil dari Google Fonts | BELUM | Tahap 6 |
| T20 | Lisensi pembuat QR | SELESAI | `paket.py` |
| T21 | Nomor contoh di kode | SELESAI | `cek-isi.py` |
| T22 | Belum ada pemeriksa rahasia | SELESAI | `paket.py` |
| T23 | Data yang tidak dibeli tetap terkirim | SELESAI | `generator.py` bagian T23, isi berkas enam instalasi. Hanya berlaku untuk folder buatan generator |
| T24 | Alat internal tidak mencatat paket | SELESAI | `instalasi.py` dan `generator.py` bagian Manifest |
| T25 | Pratinjau link memakai "Nama Penginapan" | SELESAI DENGAN CATATAN | `generator.py` bagian T25. Pratinjau di WhatsApp sungguhan diuji di Tahap 6 |
| T26 | Status foto utama tidak jelas | SELESAI | `data.py` bagian T26 dan pemeriksa |
| T27 | Villa yang sama diubah di dua perangkat lewat Claude, yang terakhir menang | BARU | Tahap 7 |
| T28 | Browser menyembunyikan nomor baris bila halaman dibuka dari berkas | SELESAI DENGAN CATATAN | Diarahkan ke pemeriksa, yang selalu menyebut barisnya |
| T29 | Daftar T23 di pemeriksa kurang lengkap (`menuInfo`, `slogan`, `ringkas`, `fotoUtama`, `maps`, `telepon`) | SELESAI | Pemeriksa dan generator memakai `paket.json` yang sama |
| T30 | Foto HP bisa membawa titik GPS | SELESAI DENGAN CATATAN | JPG dibersihkan. PNG dan WEBP hanya diperingatkan |
| T31 | Komentar di template menyebut folder proyek induk, dan ikut terkirim ke klien | SELESAI | Ditemukan QC, komentarnya diganti |
| T32 | Generator belum pernah dijalankan di Windows | SELESAI DENGAN CATATAN | `LAPORAN-UJI-WINDOWS.md`, v0.5.0 di Windows 11. v0.5.1: tes otomatis saja. Seret folder belum diuji |
| T33 | Ilustrasi contoh bisa terlihat sebentar sebelum JavaScript berjalan | SELESAI | Ilustrasi dibuang dari folder klien |
| T34 | Pemindahan folder tidak dicoba ulang bila Windows mengunci sesaat | SELESAI DENGAN CATATAN | `generator.py` bagian T34, lewat tiruan. Penguncian sungguhan belum pernah terlihat |
| T35 | Berkas milik orang lain yang masuk ke folder tujuan saat dipindah ikut terhapus bila gagal | SELESAI | `generator.py` bagian T35. Sisa: berkas bernama persis sama dengan milik generator masih bisa tertimpa dalam sepersekian detik itu |
| T36 | Empat tes generator gagal di Windows karena tanda `\` | SELESAI | `generator.py` lulus di Windows |
| T37 | Lima tes paket gagal di Windows tanpa `PYTHONUTF8=1` | SELESAI | `paket.py` lulus tanpa `PYTHONUTF8` |
| T38 | Tes "Data browser dipindah ke akun" kadang gagal | SELESAI | `simpan.py` lulus 68 dari 68. Penyebabnya `reload` di tes |
| T39 | Tes nomor telepon di manifest bisa tertukar dengan angka waktu | SELESAI | Waktu pembuatan dilewati di `generator.py` |
| T40 | Nama gambar yang bermasalah di Windows masih diterima | SELESAI DENGAN CATATAN | `data.py` bagian T40. Berkas kembar diuji lewat tiruan |
| T41 | Pesan EPERM belum memberi tahu yang harus dilakukan | SELESAI | `generator.py`, pesan memuat saran |
| T42 | `villa.js` yang disimpan sebagai UTF-16 mendapat pesan yang menyesatkan | SELESAI | `data.py` bagian T42 |
| T43 | QC menolak berkas `_headers` yang diperlukan di Tahap 6 | BARU | Terbukti dari kode |
