# Laporan Uji Windows — v0.5.0

Tanggal: 29 Desember 2026
Panduan: `TAHAP-6A-PANDUAN-TEST-WINDOWS.md`, langkah 1 sampai 12
Kode yang diuji: tag `v0.5.0` (`74ce50e`). Commit aktif `0d5e752` hanya berbeda pada dokumen.

## Ringkasan

- **11 langkah PASS, 1 langkah FAIL (langkah 3).**
- Generator berjalan benar di Windows sungguhan: tiga paket jadi, QC lolos 16 dari 16, folder lama tidak disentuh, dan template tidak berubah.
- Langkah 3 gagal karena tes `simpan` "Data browser dipindah ke akun" gagal **dua dari dua kali**.
- Satu bagian TIDAK DIUJI: menyeret folder di langkah 7.
- Tidak ada kode yang diubah, tidak ada deployment, dan tag tidak disentuh.

## Lingkungan

| Hal | Nilai |
| --- | --- |
| Windows | 11 Home, 10.0.26300 |
| PowerShell | 5.1 |
| Node.js | v26.14.0. Simulasi Tahap 6A hanya mencakup 18 sampai 24 |
| Python | 3.14.10 |
| Drive D | **NTFS**, drive tetap |
| OneDrive | Aktif di PC ini, tetapi folder uji **tidak disinkronkan**: berada di `D:`, di luar folder OneDrive |
| Antivirus | Windows Defender, tetap menyala |
| Folder uji | `D:\Project Nugug\Tools Villa dan Penginapan Management\HD-Uji` (alamat berspasi) |

## Hasil per langkah

Semua bukti ada di `HD-Uji\bukti`. Keluaran perintah ada di `catatan-uji.txt`.

| Langkah | Hasil | Bukti dan catatan |
| --- | --- | --- |
| 1. Node.js | **PASS** | `v26.14.0` |
| 2. Persiapan | **PASS** | Versi 0.5.0 dan 1.0.0, 26 berkas. `sidik-awal.csv` |
| 3. Tes otomatis | **FAIL** | Lihat tabel di bawah. `tes-*.txt` |
| 4. Pemeriksa data | **PASS** | Kode 0, lalu `villa.js baris 5` kode 1, lalu "BELUM BOLEH TAYANG" kode 1 |
| 5. website_only | **PASS** | BERHASIL, kode 0, 13 berkas |
| 6. guest_directory_only | **PASS** | BERHASIL, kode 0, data web yang ikut: 0 |
| 7. complete | **PASS**, seret TIDAK DIUJI | Berhasil pada percobaan kedua. `langkah-7-percobaan-1.txt` dan `-2.txt` |
| 8. Nama dan Ctrl+C | **PASS** | 1 berhasil, 9 ditolak (kode 2), 4 folder. Ctrl+C: "Dibatalkan. Tidak ada yang dibuat." `langkah-8-ctrl-c.txt` |
| 9. Folder sudah ada | **PASS** | Dua kali "sudah ada dan tidak disentuh" kode 1, `Tidak berubah: True` |
| 10a. Gagal tiruan | **PASS** | Empat kali TIDAK JADI, kode 1, tersisa 0 |
| 10b. Dua puluh kali | **PASS** | **20 dari 20 berhasil**, tanpa EPERM, EACCES, atau EBUSY, sisa 0, semua punya `manifest.json`. `ulang.txt` |
| 11. Hasil dan QC | **PASS** | Kode 0 tiga kali, lolos 16 tiga kali. `qc-*.txt`, `langkah-11-*.png`, `pernyataan-pemilik.txt` |
| 12. Template | **PASS** | `Berbeda: 0`. `sidik-akhir.csv` |

### Langkah 3 dalam angka

| Tes | Jumlah | Lulus | Gagal | Dilewati | Dibanding panduan |
| --- | --- | --- | --- | --- | --- |
| baseline | 49 | 49 | 0 | 0 | Sama |
| paket | 38 | 38 | 0 | 0 | Sama |
| tema | 49 | 48 | 0 | 1 | Sama |
| data | 105 | 105 | 0 | 0 | Sama |
| simpan, pertama | 68 | 67 | **1** | 0 | **Berbeda** |
| simpan, sekali lagi | 68 | 67 | **1** | 0 | **Berbeda** |
| generator | 213 | 200 | 4 | 9 | Sama, 4 gagal sudah diperkirakan |
| instalasi | 42 | 41 | 0 | 1 | Sama |

- Empat kegagalan `generator` semuanya "nomor produk lain tidak ada", `KeyError 'web/villa.js'`.
- `simpan` dijalankan sekali lagi karena panduan memintanya untuk T38. Hasil pertama tetap yang dicatat.
- **Dugaan penyebab, dari membaca kode saja:** tes memuat halaman lalu memuatnya ulang, dan database tiruan dibuat kosong lagi setiap kali dimuat. Ini sejalan dengan T38 (tesnya yang salah). Saya tidak membuktikannya dengan percobaan, dan perpindahan data di aplikasi tidak diperiksa terpisah.

### Langkah 11 yang diperiksa dengan mata

| Hal | Hasil | Bukti |
| --- | --- | --- |
| Tiga halaman: tampil, menu, ganti bahasa | Sesuai | Pernyataan pemilik dan tiga foto layar |
| `klien-web` tanpa menu Panduan Tamu | Sesuai | `langkah-11-web.png` |
| GPS di `a-depan.jpg` | Asli ada, hasil tidak ada | `langkah-11-gps-asli.png`, `-hasil.png` |
| Salinan di `D:\HD-Coba-Salin` | Terbuka dan foto tampil. 13 berkas sama persis | `langkah-11-salin.png` |

Menu dan ganti bahasa **di salinan** tidak dilaporkan terpisah. Yang terbukti hanya halamannya tampil.

## Yang tidak sama dengan panduan

| Penyimpangan | Alasan |
| --- | --- |
| Catatan dibuat per perintah dengan `Start-Transcript -Append` | Setiap perintah Claude berjalan di sesi terpisah |
| Keluaran galat tes disimpan ke `tes-*-stderr.txt` (semuanya kosong) | Supaya `Traceback` tidak hilang |
| Tidak ada foto layar untuk langkah 1 dan 7 | Yang disimpan teksnya |
| Salinan langkah 11 di `D:\HD-Coba-Salin`, di luar folder uji | Tidak memakai flashdisk. Isinya data karangan |

**Langkah 7, percobaan pertama:** folder yang dimasukkan `bahan`, bukan `bahan\3-lengkap`. Generator menolak dengan "`villa.js`: Berkas tidak ada" dan tidak membuat apa pun. Ini salah pilih folder, bukan kerusakan generator.

## Kaitan dengan temuan T34 sampai T42

| Kode | Yang terlihat di Windows ini |
| --- | --- |
| T34 | Tiruan: langsung gagal tetapi bersih. Kegagalan sungguhan tidak muncul dalam 20 kali. Ke-20 itu selesai sekitar 4 detik, jadi belum membuktikan tidak akan terjadi |
| T35 | Tidak diuji |
| T36 | **Terbukti di Windows** |
| T37 | Tidak diuji, karena `PYTHONUTF8=1` dipakai sesuai panduan |
| T38 | **Gagal 2 dari 2 kali.** Lebih sering daripada di audit (1 dari 8) |
| T39 | Tidak muncul |
| T40 | Tidak diuji oleh panduan |
| T41 | Baris pesan EPERM tiruan tidak memuat saran. Keluaran lengkapnya tidak disimpan |
| T42 | Tidak diuji |

## Catatan baru

- **Tombol bahasa membingungkan pemilik.** Tombol menampilkan bahasa tujuan (`EN` saat halaman berbahasa Indonesia). Ini sesuai rancangan kode, tetapi tamu bisa salah paham. Belum diberi nomor temuan, keputusan ada di pemilik.

## Masih belum diuji

- Menyeret folder ke PowerShell.
- Pintasan folder Windows (junction). Sembilan tes generator dilewati karena butuh Linux atau macOS.
- Folder di dalam OneDrive.
- HP sungguhan dan hosting asli.

## Yang tertinggal di PC

Tidak ada berkas yang dihapus.

- `HD-Uji\hasil`: 24 folder klien karangan dan satu folder kosong `KLIEN-KOSONG`.
- `D:\HD-Coba-Salin`: salinan `klien-web`.
- Paket Python baru: `playwright` 1.66.1, `opencv-python` 5.1.0.95, `numpy` 2.6.0, `greenlet` 3.5.6.
- `HD-Uji\bukti` memuat nama pengguna, nama PC, dan nama folder pribadi (di foto layar Explorer). Periksa sebelum dibagikan.

## Sesudahnya: perbaikan v0.5.1

Isi di atas adalah hasil `v0.5.0` dan tidak diubah. Setelah pemilik menyetujui, T34 sampai T42 diperbaiki pada 29 Desember 2026.

Tes otomatis di PC yang sama, **tanpa** `PYTHONUTF8`:

| Tes | Jumlah | Lulus | Gagal | Dilewati |
| --- | --- | --- | --- | --- |
| baseline | 49 | 49 | 0 | 0 |
| paket | 38 | 38 | 0 | 0 |
| tema | 49 | 48 | 0 | 1 |
| data | 120 | 120 | 0 | 0 |
| simpan | 68 | 68 | 0 | 0 |
| generator | 219 | 210 | 0 | 9 |
| instalasi | 42 | 41 | 0 | 1 |

- T38: `simpan` lulus tiga putaran setelah `reload` dibuang dari tes, lalu lulus lagi di putaran lengkap. Perpindahan data di aplikasinya benar.
- Langkah 10a dengan `gagal-pindah.mjs` sekarang berakhir BERHASIL empat kali, karena alat itu hanya menolak sekali.
- Langkah 7 sampai 11 (seret, Ctrl+C, melihat halaman) **tidak diulang** di `v0.5.1`.
- `template` dan `alat-internal` tidak berubah dari `v0.5.0`.
