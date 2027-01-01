# Halaman isian Panduan Tamu

Berjalan di home server (Ubuntu dengan Docker). Dibuka dari WiFi rumah atau Tailscale.
**Jangan dibuka ke internet** (jangan port forwarding atau Tunnel publik): sambungannya HTTP biasa dan pengamannya hanya satu kata sandi.

## Memasang

1. Di PC, dari folder proyek:
   ```
   git archive -o ..\panduan-tamu.tar.gz HEAD aplikasi alat-internal skrip template versi.json .dockerignore
   scp ..\panduan-tamu.tar.gz NAMA@ALAMAT-SERVER:
   ```
2. Di server:
   ```
   mkdir -p ~/panduan-tamu ~/panduan-tamu-data
   tar -xzf ~/panduan-tamu.tar.gz -C ~/panduan-tamu
   cd ~/panduan-tamu
   cp -n aplikasi/contoh.env aplikasi/.env
   nano aplikasi/.env
   docker compose -f aplikasi/compose.yaml up -d --build
   ```
3. Buka `http://ALAMAT-SERVER:8080`.

Bila nomor pengguna di server bukan 1000 (cek dengan `id -u`), tambahkan `UID_SAYA` dan `GID_SAYA` saat menjalankan.

## Kunci Cloudflare (terjemahan dan Online-kan)

Sebelumnya, pastikan akun punya nama `workers.dev`: buka **Workers & Pages**, lihat **Your subdomain**.

1. Buka dashboard Cloudflare, klik gambar orang di kanan atas, **My Profile**, **API Tokens**, **Create Token**, **Create Custom Token**.
2. Beri nama `panduan-tamu`. Di **Permissions** tambahkan dua baris:
   - Account, **Workers Scripts**, Edit
   - Account, **Workers AI**, Read
3. Di **Account Resources** pilih akun Anda saja. Tekan **Continue to summary**, lalu **Create Token**. Token hanya tampil sekali.
4. Di server, tulis ke `aplikasi/.env`: `CF_TOKEN` berisi token itu, `CF_AKUN` berisi Account ID (tertulis di halaman **Workers & Pages**, sisi kanan). Lalu jalankan lagi perintah `up -d`.

Token ini rahasia. Jangan dikirim ke siapa pun. Token Workers Scripts bisa mengubah semua Worker di akun itu.

Untuk terjemahan, hanya teks dua bahasa yang dikirim. Terjemahan mesin bisa keliru, jadi baca dulu.

## Bantu isi dengan contoh

Tombol di tab **Isi**, di atas daftar bagian. Mengisi yang masih kosong dengan contoh, lalu menandainya. Periksa satu per satu: ubah teksnya, atau tekan **Sudah benar**. Kalimat contohnya ada di `aplikasi/publik/bantuan.js`.

## Online-kan

Tombolnya ada di tab **Tayang** tiap penginapan.

- **Online-kan**: menyimpan, menyusun ulang, lalu mengunggah. Alamatnya `nama-penginapan.nama-akun.workers.dev`. Yang diunggah hanya halaman tamu. Kata sandi WiFi tidak ikut.
- **Kembalikan versi sebelumnya**: tamu melihat versi sebelum ini. Isian di layar tidak berubah.
- **Jeda**: tamu yang scan QR melihat tulisan bahwa panduan sedang tidak tersedia. Tekan **Online-kan** untuk menayangkan lagi. Kartu yang sudah dicetak tetap berlaku.
- **Matikan**: tamu tidak bisa membuka panduan. Tekan **Online-kan** untuk menyalakan lagi.

Pastikan nama akun `workers.dev` sudah benar **sebelum** mencetak kartu QR. Mengganti nama akun membuat alamat lama mati.

Halaman tamu bisa dibuka siapa saja yang tahu alamatnya, tetapi diminta tidak muncul di Google.

## Kartu kamar

Isi **Kamar dan WiFi** di tab Isi, lalu di tab **Tayang** tekan **Online-kan**, kemudian **Cetak kartu kamar**. Cetak satu lembar dulu di ukuran A4 tanpa diperkecil, scan dengan HP, baru cetak sisanya. Kalau nama WiFi atau kamar berubah, cetak ulang. Kalau hanya isi panduan yang berubah, cukup Online-kan lagi.

Supaya kartu punya **QR ulasan Google**, isi **Link ulasan Google** di Data dasar, lalu tekan **Online-kan** sebelum mencetak. Kalau link itu nanti berubah, cukup Online-kan lagi. Di bawahnya ada **Pesan WA check-out** untuk disalin. Kirim ke semua tamu, tanpa hadiah atau diskon.

## Memperbarui

Dari PC: ulangi langkah 1 dan 2 (tanpa `nano`). Data di `~/panduan-tamu-data` tidak disentuh.

Tanpa PC, langsung di server (misalnya lewat Termius): `bash ~/panduan-tamu/aplikasi/perbarui.sh`. Aplikasi lama disimpan di `~/panduan-tamu-lama`, dan dipakai lagi sendiri bila yang baru tidak mau jalan.

## Menu Audit

Alamatnya `/audit`. Datanya satu berkas per villa di `~/panduan-tamu-data/_audit`. Yang dihapus dipindahkan ke `_audit/_terhapus`.

- Tiap perubahan ditulis di perangkat dulu, lalu dikirim ke server. Garis cokelat di atas muncul bila masih ada yang menunggu.
- Saat server mati, Audit tetap bisa dibuka **bila alamatnya `https`** dan pernah dibuka sekali saat server hidup. Lewat `http://` biasa, halamannya tidak bisa dibuka saat server mati.
- Setelah server mulai ulang, tekan **Masuk** supaya perubahan terkirim.
- Data audit ikut tersimpan di browser perangkat yang dipakai, tanpa kata sandi. Jangan membukanya di perangkat milik orang lain.
- Menghapus villa di Audit tidak menghapus Panduan Tamu, dan sebaliknya.

## Data

Satu folder per penginapan di `~/panduan-tamu-data`. Cadangan: di daftar penginapan, tekan **Unduh cadangan**, lalu simpan ZIP-nya di perangkat lain. Di dalamnya ada kata sandi WiFi dan nomor telepon.

Memulihkan di server baru (folder data masih kosong), dari folder tempat ZIP berada:

```bash
python3 -m zipfile -e cadangan-panduan-tamu-TANGGAL.zip ~/panduan-tamu-data
```

## Membuka halaman isian

- Di WiFi rumah: `http://192.168.1.191:8080`
- Dari luar rumah, dengan Tailscale menyala di HP atau laptop: `http://100.127.134.45:8080`

Di komputer Windows, klik dua kali `Buka Panduan Tamu.bat`.

## Pasang di HP

Pemasangan sebagai aplikasi hanya bisa lewat alamat `https`. Tailscale menyediakannya gratis, khusus untuk perangkat Anda sendiri.

1. Di https://login.tailscale.com/admin/dns, nyalakan **MagicDNS** dan **HTTPS Certificates**. Nama server dan nama tailnet akan tercatat di daftar sertifikat publik, jadi jangan memakai nama yang bersifat pribadi.
2. Di server: `sudo tailscale serve --bg 8080`. Catat alamat `https://….ts.net` yang tampil.
3. Di HP, nyalakan Tailscale, buka alamat itu, lalu masuk.
4. Android (Chrome): menu titik tiga, **Instal aplikasi** atau **Tambahkan ke layar utama**. iPhone (Safari): tombol Bagikan, **Tambah ke Layar Utama**.

Jangan memakai `tailscale funnel`: itu membuka halaman isian ke internet umum.

Aplikasi di HP tetap butuh home server menyala dan Tailscale di HP menyala. Tidak bisa dipakai tanpa sambungan.

## Warna dan foto

Pasang foto depan di bagian **Data dasar**. Warna utama mengikuti foto. Bisa diganti sendiri; tombol **Pakai warna dari foto** mengembalikannya.

## Menghapus penginapan

Buka penginapannya, tab **Tayang**, gulir ke paling bawah, tekan **Hapus penginapan**, lalu ketik namanya. Halaman tamu di Cloudflare ikut dihapus, jadi QR yang sudah dicetak tidak bisa dibuka lagi. Data di server dipindahkan ke `~/panduan-tamu-data/_terhapus`.
