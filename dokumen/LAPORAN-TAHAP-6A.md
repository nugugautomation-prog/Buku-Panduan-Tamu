# Laporan Tahap 6A — Audit Kesiapan dan Pengujian Windows

Tanggal: 29 Desember 2026
Versi yang diaudit: `v0.5.0`, commit `74ce50e`
Status audit: **SELESAI**
Status pengujian Windows: **BELUM SELESAI**, menunggu dijalankan di PC pemilik

## 1. Ringkasan eksekutif

- Generator berjalan benar di Node.js versi Windows yang dijalankan lewat Wine, peniru Windows di Linux. **Ini simulasi, bukan bukti Windows.**
- Tidak ditemukan cara yang membuat generator menimpa template atau instalasi klien yang sudah ada.
- Ada sepuluh temuan baru, tidak ada yang P0 atau P1. Dua yang terpenting: pemindahan folder tidak dicoba ulang (T34), dan satu celah sempit yang bisa menghapus berkas asing (T35).
- Empat tes generator pasti gagal di Windows. Penyebabnya tes, bukan generator (T36).
- Tidak ada kode yang diubah. Tag `v0.5.0` tetap.

## 2. Kondisi baseline

| Yang diperiksa | Hasil | Status |
| --- | --- | --- |
| Git | Bersih, tanpa remote, tanpa kerusakan | SELESAI |
| Commit aktif dan tag | Keduanya `74ce50e` | SELESAI |
| Versi | Template 0.5.0, generator 1.0.0 | SELESAI |
| Struktur dan dokumen Tahap 5 | Lengkap | SELESAI |
| Tes dari salinan bersih | 564 lulus, 0 gagal, 0 dilewati | SELESAI DENGAN CATATAN, lihat T38 dan T39 |

Setelah audit, yang bertambah hanya dokumen.

## 3. Hasil audit kompatibilitas Windows

| Bagian | Cara memeriksa | Hasil | Status |
| --- | --- | --- | --- |
| Pemisah `/` dan `\` | Simulasi | Keduanya diterima. Nama di manifest selalu memakai `/` | SELESAI DENGAN CATATAN |
| Alamat penuh dan relatif | Simulasi | Benar, termasuk drive lain dan huruf drive kecil | SELESAI DENGAN CATATAN |
| Nama folder terlarang | Simulasi | CON, NUL, COM1, dan LPT1 ditolak | SELESAI DENGAN CATATAN |
| Nama gambar terlarang | Dijalankan di Linux | **Masih diterima** (T40) | BELUM SELESAI |
| Huruf besar kecil | Simulasi | Dianggap sama untuk folder tujuan. Nama foto yang berbeda ditolak | SELESAI DENGAN CATATAN |
| Alamat panjang | Simulasi, sampai 306 huruf | Berhasil. Explorer sendiri mungkin menolak membukanya | SELESAI DENGAN CATATAN |
| Folder terkunci sesaat | Simulasi | **Langsung gagal**, tetapi bersih (T34) | BELUM SELESAI |
| Izin ditolak | Simulasi | Gagal dengan aman, pesannya kurang jelas (T41) | SELESAI DENGAN CATATAN |
| EPERM, EACCES, EBUSY | Simulasi di empat langkah | Tidak ada sisa | SELESAI DENGAN CATATAN |
| Penghapusan juga ditolak | Simulasi | Sisa disebut lengkap, dan QC menolaknya | SELESAI DENGAN CATATAN |
| Berkas dari Notepad | Simulasi | UTF-8 dan akhir baris Windows diterima. UTF-16 ditolak dengan pesan menyesatkan (T42) | SELESAI DENGAN CATATAN |
| Node.js 18, 20, 22, 24 | Simulasi | 33 dari 33 pemeriksaan sama di keempatnya | SELESAI DENGAN CATATAN |
| Pintasan folder Windows (junction) | Tidak didukung Wine | | TIDAK DAPAT DIVERIFIKASI |
| Antivirus, OneDrive, Explorer | Tidak ada di sini | | TIDAK DAPAT DIVERIFIKASI |
| Ctrl+C di PowerShell | Tidak ada di sini | | TIDAK DAPAT DIVERIFIKASI |

**SELESAI DENGAN CATATAN** di tabel ini berarti lulus di simulasi, tetapi belum dibuktikan di Windows.

### Apakah tes yang ada benar-benar menguji Windows?

Tidak. Dari 213 tes generator:

- Tes EPERM dan tempat simpan penuh memalsukan penolakan dari luar. Itu membuktikan cara generator menanggapi, bukan perilaku Windows.
- Tes beda huruf besar kecil berjalan di Linux, dengan aturan yang ditulis di generator.
- Sembilan tes pintasan dan penghentian proses dilewati di Windows.

## 4. Hasil audit Client Generator

| Yang diperiksa | Hasil | Status |
| --- | --- | --- |
| Validasi input | Bahan diperiksa sebelum ada yang ditulis | SELESAI |
| Folder sementara | Dibuat di samping tujuan, dengan nama acak | SELESAI |
| Pemeriksaan tujuan | Dua kali: di awal, dan saat folder dibuat | SELESAI |
| Pencegahan menimpa | Tidak ada pilihan menimpa. Enam proses berebut nama, hanya satu berhasil | SELESAI |
| Berkas dan pintasan | Yang menunjuk ke luar bahan ditolak | SELESAI DENGAN CATATAN, junction belum diuji |
| Manifest dan sidik jari | Dihitung dari berkas yang sudah ditulis | SELESAI |
| Laporan QC | QC dijalankan dua kali sebelum dipindah | SELESAI |
| Kegagalan sebagian | Manifest dipindah terakhir, jadi folder setengah jadi bisa dikenali | SELESAI |
| Kebersihan setelah gagal | Hanya menghapus yang dibuat proses itu | SELESAI DENGAN CATATAN, lihat T35 |

**Bisakah generator merusak template atau klien lain?** Tidak ditemukan caranya. Proyek hanya dibaca, dan tempat hasil di dalam proyek atau di dalam folder klien lain ditolak. Sidik jari template dan hasil lama tetap sama setelah semua percobaan.

## 5. Pengujian yang benar-benar dijalankan

| Pengujian | Hasil |
| --- | --- |
| 564 tes dari salinan bersih, di Linux | 564 lulus |
| Tes simpanan diulang untuk mencari yang goyah | Satu tes gagal di satu dari delapan putaran (T38) |
| 150 pembuatan berturut-turut untuk mencari penyebab T39 | Tidak terulang |
| Nama gambar bermasalah, di Linux | Empat nama diterima (T40) |
| Semua perintah di panduan, dengan PowerShell 7 di Linux, kecuali langkah 3 | Hasilnya sesuai panduan |
| Tata tulis semua perintah PowerShell | 0 kesalahan |

## 6. Pengujian yang hanya disimulasikan

| Simulasi | Yang ditiru | Yang tidak bisa dibuktikan |
| --- | --- | --- |
| Node.js Windows lewat Wine 9, versi 18, 20, 22, dan 24 | Alamat `C:\`, pemisah `\`, nama yang tidak membedakan huruf besar kecil, tiga paket, QC | Penguncian berkas, antivirus, izin NTFS, dan junction |
| Tes dengan huruf bawaan Windows | Python tanpa UTF-8 | Pengaruh setelan bahasa PC Anda |
| Tes dengan tanda `\` dan akhir baris Windows | Kebiasaan Python di Windows | Tes itu sendiri di Windows |
| EPERM, EACCES, EBUSY | Penolakan saat dipindah, dihapus, dan ditulis | Seberapa sering terjadi di PC Anda |

## 7. Temuan baru

**P2** berarti sebaiknya diperbaiki sebelum dipakai untuk klien. **P3** berarti boleh menyusul.

| Kode | Tingkat | Temuan | Bukti | Usulan |
| --- | --- | --- | --- | --- |
| T34 | P2 | Bila Windows mengunci folder sesaat, generator langsung gagal. Aman, tetapi mengganggu | Terbukti di simulasi. Seberapa sering di Windows belum diketahui | Coba ulang beberapa kali selama beberapa detik |
| T35 | P2 | Bila pemindahan gagal, folder tujuan dihapus utuh. Berkas yang Anda taruh di sana dalam sepersekian detik itu ikut terhapus | Terbukti di simulasi | Hapus hanya yang dipindah generator |
| T36 | P2 | Empat tes generator gagal di Windows karena mencari `web/villa.js`, padahal tertulis `web\villa.js` | Terbukti di simulasi | Perbaiki tesnya |
| T37 | P3 | Lima tes paket gagal bila Python tidak memakai UTF-8 | Terbukti di simulasi | Perbaiki pemeriksa. Sementara memakai `PYTHONUTF8=1` |
| T38 | P3 | Satu tes simpanan kadang gagal, karena database tiruannya kosong lagi saat halaman dimuat ulang. Datanya sendiri terbukti berpindah | Terbukti | Perbaiki tesnya |
| T39 | P3 | Tes nomor telepon mencari angka `628`, yang juga bisa muncul di waktu pembuatan | Gagal sekali, lalu tidak terulang. Penyebabnya dugaan | Lewati bagian waktu |
| T40 | P3 | Gambar bernama `con.jpg`, berspasi sebelum titik, atau kembar yang hanya beda huruf besar kecil masih diterima. Folder yang dibuat di Linux bisa tidak terbuka di Windows | Terbukti di Linux | Tolak di pemeriksa |
| T41 | P3 | Pesan EPERM tidak menjelaskan yang harus dilakukan | Terbukti di simulasi | Tambah penjelasan |
| T42 | P3 | `villa.js` berformat UTF-16 disebut salah koma | Terbukti di simulasi | Sebutkan format yang benar |
| T43 | P2 | QC menolak berkas `_headers`, padahal diperlukan untuk header keamanan di Tahap 6 | Terbukti dari kode | Generator yang membuatnya, dan QC memeriksanya |

T38 berarti angka "564 lulus" di laporan Tahap 5 bergantung sedikit pada keberuntungan waktu. Perilaku aplikasinya benar, tetapi tesnya perlu diperkuat.

**Tidak ada yang saya perbaiki**, karena Tahap 6A hanya audit.

## 8. Risiko yang masih terbuka

| Risiko | Status |
| --- | --- |
| T32, Windows sungguhan | BELUM SELESAI |
| T04, dua tab menulis persis bersamaan | Terbuka |
| T27, dua perangkat lewat Claude | Terbuka |
| T28, nomor baris saat dibuka dari berkas | Terbuka, dialihkan ke pemeriksa |
| T19, Google Fonts | Terbuka |
| Manifest tanpa tanda tangan digital | Terbuka. Perubahan yang disengaja tidak terdeteksi |
| PNG dan WEBP | Hanya diperingatkan |
| Keaslian foto | Bergantung pada pernyataan Anda |

## 9. Panduan pengujian Windows

`TAHAP-6A-PANDUAN-TEST-WINDOWS.md`, dengan 12 langkah. Setiap langkah punya perintah, hasil yang diharapkan, bukti, PASS atau FAIL, dan cara menangani kegagalan.

Bahan ujinya ada di `bahan-uji-windows.zip`, di luar repo. Isinya enam bahan karangan, jadi Python hanya diperlukan untuk langkah 3.

## 10. Persyaratan sebelum Tahap 6B

| No | Persyaratan | Status |
| --- | --- | --- |
| 1 | Pengujian Windows selesai dan hasilnya diperiksa | BELUM SELESAI |
| 2 | T34 dan T35 diperbaiki, atau diterima sebagai risiko | BELUM SELESAI |
| 3 | Pilih layanan: Pages atau Workers | Perlu keputusan |
| 4 | T43 selesai, supaya header keamanan bisa ikut | BELUM SELESAI |
| 5 | Akun Cloudflare siap, dengan verifikasi dua langkah | Perlu dicek pemilik |
| 6 | Data percobaan karangan, dengan nomor WA milik Anda sendiri | BELUM SELESAI |
| 7 | Alamat percobaan diisi di `metadata.alamat`, lalu instalasi dibuat ulang | BELUM SELESAI |
| 8 | Halaman percobaan tidak masuk Google | BELUM SELESAI |
| 9 | Satu proyek untuk satu klien, dan hanya isi folder `web` yang diunggah | Aturannya sudah ada |
| 10 | Cara kembali ke versi sebelumnya dicoba | BELUM SELESAI |

Hasil membaca dokumentasi Cloudflare, 29 Desember 2026:

- **Untuk situs statis baru, Cloudflare sekarang menyarankan Workers, bukan Pages.** Pages masih tersedia. Rencana awal menyebut Pages, jadi ini perlu Anda putuskan di awal Tahap 6B.
- Di Pages, tanda "jangan masuk Google" otomatis hanya ada di alamat pratinjau. Alamat utama `.pages.dev` perlu diatur sendiri.
- Berkas `_headers` didukung oleh keduanya.
- Pages paket gratis: paling banyak 20.000 berkas, 25 MB per berkas. Folder klien jauh di bawah itu.
- Pages bisa kembali ke versi lama. Versi yang lebih tua dari 30 hari dihapus, kecuali 100 yang terbaru dan yang sedang dipakai.

Sumber: `developers.cloudflare.com/pages/`, `/pages/platform/limits/`, `/pages/configuration/preview-deployments/`, `/pages/configuration/rollbacks/`, dan `/workers/static-assets/migration-guides/migrate-from-pages/`.

## 11. Kesimpulan dan rekomendasi

- Audit: **SELESAI**.
- Kompatibilitas Windows: **TIDAK DAPAT DIVERIFIKASI** dari sini. Simulasinya menjanjikan.
- Kesiapan ke Tahap 6B: **BELUM SELESAI**.

Rekomendasi urutan:

1. Perbaiki temuan T34 sampai T42 dulu, sebagai versi `v0.5.1`. Dengan begitu Anda cukup menguji Windows satu kali, dan tidak ada kegagalan tes yang harus dimaklumi.
2. Jalankan panduan Windows, lalu kirim buktinya.
3. Putuskan Pages atau Workers, lalu mulai Tahap 6B. T43 dikerjakan di sana.

Menguji `v0.5.0` sekarang juga bisa, karena panduannya sudah mencantumkan kegagalan yang diperkirakan.

**Tahap 6B belum dimulai dan menunggu persetujuan pemilik proyek.**
