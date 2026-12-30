# Rencana Tahap 1, Bagian 1 — halaman isian dan lihat contoh

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (or superpowers:subagent-driven-development) to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Di home server, pemilik mengisi data dan foto satu penginapan, lalu melihat contoh Panduan Tamu dua bahasa.

**Architecture:** Server Node kecil menyimpan data per penginapan, menyusun folder bahan, lalu menjalankan generator yang sudah ada sebagai proses terpisah. Hasil `web/` ditampilkan sebagai contoh.

**Tech Stack:** Node.js bawaan (tanpa paket npm), HTML/JS tanpa pustaka, Docker, tes Python + Playwright.

**Spec:** `dokumen/desain-panduan-tamu-tahap-1.md`

## Global Constraints

- Generator, QC, dan `cek-klien.mjs` tetap satu-satunya pemeriksa. Aplikasi tidak membuat HTML panduan sendiri.
- Paket selalu `guest_directory_only`.
- Data penginapan dan rahasia di folder data di luar proyek, tidak masuk Git.
- Tidak ada unggahan di Bagian 1. Satu-satunya kiriman keluar: teks yang diterjemahkan, ke Workers AI.
- Kata sandi WiFi tidak masuk `villa.js`.
- Semua tulisan di layar bahasa Indonesia sederhana.
- Versi akhir: template `0.6.0`, generator `1.1.0`. Commit lokal per tugas, tanpa push.

## Review Focus

1. Kunci Cloudflare belum ada, salah, atau internet mati: simpan dan lihat contoh tetap jalan, ada pemberitahuan. Tugas 4.
2. Teks Inggris yang sudah diperbaiki tangan tidak tertimpa. Tugas 4.
3. Dua penginapan bernama sama: folder berbeda, tidak saling menimpa. Tugas 2.
4. Foto besar dari HP, miring, berisi GPS, atau bukan gambar. Tugas 3.
5. Server mati di tengah menyimpan: data lama tetap utuh (tulis ke berkas sementara lalu ganti nama). Tugas 2.

---

### Task 1: foto di Panduan Tamu

**Files:** Modify `skrip/buat-klien/paket.json`, `template/index.html`, `template/villa.js`, `skrip/cek-data/cek-klien.mjs` bila perlu · Test `skrip/tes/paket.py`

**Interfaces:** data baru `sampul: {foto, contoh}`, dan `foto`, `contoh` pada tiap isi `menu`, `wisata`, `caraPakai`. Semuanya boleh kosong dan memakai bentuk `foto` yang sudah ada.

- [ ] Tes gagal: keempat foto tampil di instalasi; tanpa foto tidak ada `<img>` kosong; instalasi `website_only` tidak membawa `sampul`.
- [ ] Jalankan `py -3 skrip/tes/paket.py`, harapan GAGAL. Tulis kodenya, jalankan semua tes, harapan GAGAL 0. Commit.

### Task 2: server, kata sandi, dan penyimpanan

**Files:** Create `aplikasi/server.mjs`, `aplikasi/data.mjs`, `aplikasi/masuk.mjs` · Test `skrip/tes/aplikasi.py`

**Interfaces:**
- Lingkungan: `SANDI` (wajib, minimal 10 huruf), `DATA` (folder), `PORT` (bawaan 8080).
- `data.mjs`: `daftar() -> [{slug,nama}]`, `buat(nama) -> slug`, `baca(slug) -> isian`, `simpan(slug, isian)`. Berkas: `DATA/<slug>/isian.json` dan `DATA/<slug>/assets/`.
- `masuk.mjs`: cookie `HttpOnly; SameSite=Strict`; setelah 5 sandi salah, tunggu 1 menit.

- [ ] Tes gagal: tanpa masuk semua alamat menolak; `SANDI` pendek membuat server tidak mau jalan; sandi salah 5 kali ditahan; `buat` dua nama sama menghasilkan `villa-mawar` dan `villa-mawar-2`; `slug` berisi `..` ditolak; `POST` dari asal lain ditolak; sisa berkas sementara tidak merusak `baca`.
- [ ] Jalankan, harapan GAGAL. Tulis kodenya, harapan GAGAL 0. Commit.

### Task 3: halaman isian dan foto

**Files:** Create `aplikasi/publik/index.html`, `aplikasi/publik/isian.js` · Modify `aplikasi/server.mjs`

**Interfaces:** `PUT /api/<slug>` menyimpan isian; `POST /api/<slug>/foto` menerima JPG, mengembalikan `assets/foto/<acak>.jpg`. Browser memperkecil foto ke sisi terpanjang 1600 px lewat canvas sebelum dikirim; server menjalankan `bersihkanJpg` dan menolak di atas 3 MB.

- [ ] Tes gagal (browser): tambah penginapan, isi, muat ulang, isian tetap ada; unggah foto 4000 px ber-GPS menghasilkan berkas ≤1600 px tanpa GPS; berkas bukan gambar ditolak dengan pesan; layar 375 px tidak bergeser ke samping.
- [ ] Isian sesuai daftar di rancangan. Permintaan umum (handuk, bersih kamar, air minum) terisi dua bahasa untuk penginapan baru.
- [ ] Jalankan, harapan GAGAL 0. Commit.

### Task 4: terjemahan otomatis

**Files:** Create `aplikasi/terjemah.mjs` · Modify `aplikasi/server.mjs`, `publik/isian.js`

**Interfaces:** `terjemahkan(teks: string[]) -> Promise<string[]>`. Lingkungan `CF_AKUN`, `CF_TOKEN` (boleh kosong), `CF_URL` untuk tes. Tiap teks dua bahasa disimpan `{id, en, otomatis}`; yang diterjemahkan hanya `en` kosong, atau `otomatis` dan `id` berubah.

- [ ] Periksa dokumentasi Cloudflare: model terjemahan yang mendukung Indonesia ke Inggris, bentuk permintaannya, dan izin token.
- [ ] Tes gagal dengan server tiruan di `CF_URL`: `en` terisi; `en` yang diubah tangan tetap; teks tak berubah tidak dikirim lagi; tanpa token, token ditolak, atau server tiruan mati: tersimpan, `en` kosong, ada pemberitahuan. Nomor telepon, harga, dan nama penginapan tidak dikirim.
- [ ] Jalankan, harapan GAGAL lalu GAGAL 0. Commit.

### Task 5: lihat contoh

**Files:** Create `aplikasi/contoh.mjs` · Modify `aplikasi/server.mjs`

**Interfaces:** `buatContoh(slug) -> {berhasil, pesan: string[], folder}`. Menulis `villa.js` dan foto ke folder sementara, menjalankan `buat-klien.mjs <bahan> --paket guest_directory_only --tujuan <baru> --folder contoh`, menyajikan `web/` di `/contoh/<slug>/`. Contoh sebelumnya dihapus hanya setelah yang baru berhasil.

- [ ] Tes gagal: contoh berisi nama, menu, foto, dan dua bahasa; `#kamar-3` memberi pesan WA berisi kamar 3; isian belum lengkap menampilkan pesan ERROR generator dan contoh lama tetap ada; daftar kamar dan kata sandi WiFi (disimpan di `isian.json` untuk Bagian 3) tidak muncul di `web/`.
- [ ] Jalankan, harapan GAGAL lalu GAGAL 0. Commit.

### Task 6: jalankan di home server

**Files:** Create `aplikasi/Dockerfile` (dasar `node:24-alpine`), `aplikasi/compose.yaml`, `aplikasi/contoh.env`, `dokumen/panduan-aplikasi.md` · Modify `versi.json`, `dokumen/catatan-versi.md`

- [ ] Jalankan semua tes, harapan GAGAL 0. Tulis panduan: menyalin proyek lewat Tailscale, pemilik mengisi `.env` sendiri, `docker compose up -d`.
- [ ] Pandu pemilik satu langkah per pesan sampai satu penginapan karangan punya contoh, dibuka dari HP.
- [ ] Commit.

## Sesudahnya

Bagian 2 (online-kan, termasuk header `_headers` dari rencana 6B) dan Bagian 3 (cetak kartu) direncanakan setelah Bagian 1 dicoba.
