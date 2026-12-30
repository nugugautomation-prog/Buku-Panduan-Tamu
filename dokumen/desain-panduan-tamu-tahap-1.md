# Rancangan — Panduan Tamu Tahap 1

Status: disetujui pemilik, 29 Desember 2026.

## Tujuan

Pemilik alat ini dapat membuat Panduan Tamu dan kartu QR kamar untuk 5 penginapan tanpa mengetik perintah, sehingga tamu terbantu dan pemilik penginapan senang.

Berhasil bila: 5 penginapan online, dan perubahan isi tampil di HP tamu tanpa mencetak ulang kartu.

## Bukan bagian Tahap 1

Dashboard resepsionis dan pencatatan permintaan (Tahap 2, dirancang setelah satu QR kamar berfungsi). Akun untuk pemilik penginapan, offline/PWA, domain sendiri, website penginapan.

## Pilihan yang dipertimbangkan

1. **Aplikasi di home server, terbit ke Cloudflare (dipilih).** Bisa dipakai dari HP atau laptop, data di server sendiri, panduan tetap hidup saat server mati.
2. SaaS multi-penginapan di Cloudflare (PRD v0.1). Tujuan jangka panjang, terlalu besar untuk 5 penginapan pertama.
3. Formulir teks lalu dikerjakan agen. Tidak perlu dibuat, tetapi setiap perubahan butuh agen.

## Alur pemakaian

```
Daftar penginapan → Isi data dan foto → Lihat contoh → Online-kan → Cetak kartu kamar
```

## Bagian-bagian

**Halaman isian**, di home server Ubuntu, berjalan dalam Docker.
- Dibuka dari WiFi rumah atau Tailscale. Tidak dibuka ke internet. Satu kata sandi.
- Isian: identitas, nomor WA dan telepon resepsionis, daftar kamar, info menginap, cara pakai, aturan, permintaan tamu, menu dan harga, wisata, transportasi, nomor darurat, warna.
- Hal yang umum (handuk, bersih kamar, air minum) sudah terisi dua bahasa dan bisa diubah.
- Cukup diisi bahasa Indonesia. Versi Inggris dibuat otomatis lewat Workers AI, bisa dibaca dan diperbaiki sebelum online. Hasil perbaikan tidak ditimpa. Bila terjemahan gagal, yang tampil bahasa Indonesia.

**Foto**: sampul penginapan, menu, cara pakai, dan wisata. Semuanya boleh kosong. Diperkecil otomatis dan data lokasi di dalamnya dibuang.

**Panduan Tamu**: memakai halaman dan pemeriksa yang sudah ada (paket `guest_directory_only`), ditambah tampilan foto. Header keamanan dari rencana 6B ikut dipasang.

**Online-kan**: satu alamat `nama.akun.workers.dev` per penginapan. Sebelum diunggah diperiksa dulu; bila ada ERROR, tidak diunggah dan alasannya tampil dalam bahasa biasa. Unggah hanya saat tombol ditekan. Versi sebelumnya bisa dikembalikan.

**Kartu kamar**: semua kamar sekaligus, A4 berisi 4 kartu. Tiap kartu berisi QR Panduan Tamu (dengan nomor kamar) dan QR WiFi. Kata sandi WiFi hanya disimpan di server dan tercetak di kartu, tidak ikut online.

**Data dan cadangan**: satu folder per penginapan di server. Tombol "Unduh cadangan" menyimpan salinan ke perangkat lain.

## Batasan

- Kunci akses Cloudflare dibuat dan dimasukkan sendiri oleh pemilik alat, disimpan hanya di server.
- Alamat penginapan tidak bisa diubah setelah online pertama, karena kartu QR bergantung padanya. Nama akun `workers.dev` dipastikan sebelum cetak pertama.
- Paket gratis Cloudflare. Cloudflare menyarankan domain sendiri untuk layanan penting; pemilik memilih mulai tanpa domain. Kartu lama tetap berlaku selama alamat `workers.dev` dipertahankan.
- Nomor kamar di alamat bisa diganti tamu; resepsionis memastikan sebelum mengantar.

## Urutan pengerjaan

1. Halaman isian dan lihat contoh.
2. Online-kan.
3. Cetak kartu kamar.

Setiap bagian dicoba sebelum lanjut.

## Diserahkan ke pelaksana

Susunan kode, bentuk penyimpanan, pustaka web, dan cara menjalankan `wrangler` di dalam Docker.
