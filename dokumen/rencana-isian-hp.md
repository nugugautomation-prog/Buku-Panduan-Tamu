# Isian di HP (0.14.0) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Pemilik membuat panduan dari HP lewat aplikasi terpasang, tiap penginapan dikenali dari fotonya, dan warnanya mengikuti foto.

**Architecture:** Server Node dan bentuk `isian.json` tetap. Halaman isian (`aplikasi/publik`) disusun ulang dengan menyembunyikan dan menampilkan `details.bagian` yang sudah ada. PWA berupa manifest, ikon, dan service worker tanpa simpanan data.

**Tech Stack:** Node.js tanpa paket tambahan, JavaScript browser tanpa framework, tes Python + Playwright (Chrome).

**Spec:** `dokumen/desain-isian-hp.md`

## Global Constraints

- Mobile first 375 px, tanpa geser ke samping; sasaran sentuh minimal 44 px; huruf minimal 16 px.
- Warna lewat variabel CSS; ikon SVG, bukan emoji; `:focus-visible` tetap ada.
- Respons tekan `scale(.97)`, transisi menyebut propertinya, hormati `prefers-reduced-motion`.
- Warna dari foto: kontras dengan putih minimal 4,5.
- Data penginapan lama terbuka tanpa diubah. Tidak ada akun hotel, offline, atau Funnel.
- Service worker tidak menyimpan `/api/`, `/foto/`, `/contoh/`, atau halaman `/`.
- Versi akhir `0.14.0`. Teks untuk pemakai: bahasa Indonesia sederhana.
- `id` dan `data-k`/`data-tambah`/`data-foto` yang sudah ada dipertahankan.
- Commit per tugas di cabang `panduan-tamu-bagian-1`; tidak ada push; kirim ke server hanya atas persetujuan pemilik.

## Review Focus

1. Tombol kembali HP saat ada isian belum disimpan: kembali ke daftar bagian, isian tetap ada (tes Tugas 3).
2. Warna yang sudah dipilih tangan, lalu foto depan diganti: warna tidak berubah (tes Tugas 1).
3. Foto abu-abu, putih polos, atau sangat terang: warna bawaan atau digelapkan sampai terbaca (tes Tugas 1).
4. Satu `isian.json` atau `online.json` rusak: daftar tetap tampil, penginapan lain tetap bisa dibuka (tes Tugas 2).
5. Sesi habis di aplikasi terpasang: muncul halaman sandi, bukan halaman "tidak bisa dihubungi" (tes Tugas 4).

---

## Task 1: Warna dari foto

**Files:** Create `aplikasi/publik/warna.js`; Modify `aplikasi/publik/isian.js`, `aplikasi/publik/index.html`, `aplikasi/data.mjs`, `aplikasi/server.mjs` (rute `/warna.js`); Test `skrip/tes/aplikasi.py`

**Interfaces:**
- `warnaDariFoto(rgba: Uint8ClampedArray): string` — `#rrggbb` huruf kecil, atau `''`. Skrip biasa yang menaruh fungsinya di `globalThis`.
- Isian mendapat `warnaManual: boolean` (penginapan baru `false`). Isian lama tanpa kunci ini: dianggap manual bila `warna` tidak kosong.

Algoritma: abaikan piksel dengan saturasi < 0,25, terang > 0,92, atau < 0,08; kelompokkan per 30 derajat rona; ambil kelompok terbanyak (minimal 5% piksel, kalau tidak `''`); rata-ratakan; kalikan RGB dengan 0,92 berulang sampai kontras dengan putih >= 4,5.

- [ ] Tes gagal: (a) lewat `node` memuat `warna.js`: biru muda polos menghasilkan warna kebiruan berkontras >= 4,5; abu-abu dan putih menghasilkan `''`; kuning terang berkontras >= 4,5. (b) browser: pasang foto depan hijau, `[data-k="warna"]` menjadi kehijauan; pilih warna tangan, ganti foto, warna tetap; tekan `Pakai warna dari foto`, warna kembali mengikuti foto.
- [ ] Jalankan `py -3 skrip/tes/aplikasi.py`; yang baru GAGAL.
- [ ] Buat `warna.js`. Di `isian.js`, sesudah foto `sampul` terunggah, hitung dari kanvas 64 px; isi `warna` bila `warnaManual` salah. Input warna oleh tangan menyetel `warnaManual = true`; tombol `Pakai warna dari foto` menyetelnya `false`.
- [ ] Tes lulus; commit `Warna utama mengikuti foto depan`.

## Task 2: Daftar penginapan bergambar

**Files:** Modify `aplikasi/data.mjs`, `aplikasi/server.mjs`, `aplikasi/publik/isian.js`, `aplikasi/publik/index.html`; Test `skrip/tes/aplikasi.py`

**Interfaces:**
- `GET /api/penginapan` → `[{slug, nama, sampul, warna, keadaan, terisi, total}]`. `keadaan`: `'online' | 'jeda' | 'mati' | 'belum' | 'rusak'`, dari `statusOnline` di `terbit.mjs` tanpa memanggil Cloudflare.
- `total` = jumlah bagian isian (10). `terisi`: `dasar` terhitung bila `waResepsionis` terisi; `info` bila ada `penting[].i.id`; `kamar` bila ada kamar atau nama WiFi; selain itu bila daftarnya tidak kosong. `darurat` bila ada baris dengan `n` terisi.

- [ ] Tes gagal: bentuk jawaban untuk penginapan baru (`keadaan 'belum'`, `total 10`); `isian.json` rusak memberi `keadaan 'rusak'` dan yang lain tetap ada; kartu di 375 px memuat foto (`img.naturalWidth > 0`) dan tulisan `N dari 10 terisi`. Sesuaikan tes lama `daftar memuat nama`.
- [ ] Jalankan; GAGAL.
- [ ] Kartu `#daftar button`: foto 16:9, tanpa foto kotak berwarna `warna || #0d4a55`; nama; `Online` / `Dijeda` / `Dimatikan` / `N dari M terisi` / `Data rusak`. Form `#baru` + `#tambah` di bawahnya, lalu cadangan.
- [ ] Tes lulus; commit `Daftar penginapan dengan foto dan keadaan`.

## Task 3: Tiga tab dan bagian satu layar

**Files:** Modify `aplikasi/publik/isian.js`, `aplikasi/publik/index.html`; Test `skrip/tes/aplikasi.py`

**Interfaces:**
- Alamat: `#<slug>`, `#<slug>/isi/<idBagian>`, `#<slug>/lihat`, `#<slug>/tayang`; `popstate` mengikuti alamat tanpa memuat ulang `isian`.
- `#tab-isi`, `#tab-lihat`, `#tab-tayang` (bar bawah, ikon SVG + tulisan, `aria-current="page"`). `#lanjut` = `Simpan & lanjut`.

- **Isi:** daftar bagian (summary sebagai baris dengan `Terisi`/`Kosong`/jumlah baris) dan `#bantuan`. Satu bagian terbuka: yang lain tersembunyi; bar memuat `#kembali`, `#simpan`, `#lanjut`.
- **Lihat:** `#lihat` dan hasilnya `#buka`.
- **Tayang:** `#online`, `#kartu`, `#hapus-kotak`.
- `#galat` tampil di tab mana pun.

- [ ] Tes gagal: buka bagian `menu`, hanya `#b-menu` terlihat; isi tanpa simpan, `go_back()` menampilkan daftar bagian dan nilainya masih ada; `#lanjut` menyimpan lalu membuka bagian berikutnya; `#tab-tayang` menampilkan `#online` dan bukan bagian isian; `scrollWidth <= 375` di ketiga tab. Sesuaikan tes browser lama dengan pembantu `bagian(g, id)` dan `tab(g, nama)`.
- [ ] Jalankan; GAGAL.
- [ ] Susun ulang `tampilForm`, rapikan CSS sesuai Global Constraints.
- [ ] `aplikasi.py` GAGAL 0; lihat tangkapan layar 375 px; commit `Halaman isian disusun untuk HP`.

## Task 4: PWA

**Files:** Create `aplikasi/publik/manifest.webmanifest`, `sw.js`, `putus.html`, `ikon.svg`, `ikon-192.png`, `ikon-512.png`; Modify `aplikasi/server.mjs`, `aplikasi/publik/index.html`, `aplikasi/masuk.mjs`; Test `skrip/tes/aplikasi.py`

**Interfaces:** kelima berkas itu (dan `manifest`) dilayani **tanpa masuk**, `sw.js` sebagai `text/javascript`. Manifest: `name` `Panduan Tamu`, `short_name` `Panduan`, `start_url` `/`, `display` `standalone`, `theme_color` `#0d4a55`, `background_color` `#f4f7f7`, ikon 192 dan 512 (`purpose` `any maskable`).

- [ ] Tes gagal: tanpa masuk, manifest dan ikon berstatus 200 sedangkan `/isian.js` 401; service worker aktif di `127.0.0.1`; server dimatikan lalu muat ulang menampilkan "Server tidak bisa dihubungi"; sesi dihapus lalu muat ulang menampilkan form sandi.
- [ ] Jalankan; GAGAL.
- [ ] `sw.js`: simpan hanya `putus.html` saat pasang; navigasi: coba jaringan, bila gagal jaringan tampilkan `putus.html`; permintaan lain tidak disentuh. `index.html` dan halaman masuk memuat manifest, `theme-color`, `apple-touch-icon`, `viewport-fit=cover`, dan mendaftarkan `sw.js`.
- [ ] Tes lulus; commit `Halaman isian bisa dipasang di HP`.

## Task 5: Rapikan halaman tamu

**Files:** Modify `template/index.html`; Test `skrip/tes/*.py`

- [ ] Ambil tangkapan layar 375 px contoh sebelum diubah.
- [ ] Hanya gaya: jarak kelipatan 4, sasaran sentuh >= 44 px, `:active` `scale(.97)` pada `.b` dan kotak menu, transisi dengan properti disebut, `prefers-reduced-motion`. Susunan dan teks tetap.
- [ ] Jalankan `baseline.py`, `paket.py`, `tema.py`, `generator.py`, `instalasi.py`, `aplikasi.py`; GAGAL 0. Bandingkan tangkapan layar; commit `Rapikan halaman tamu`.

## Task 6: Versi, catatan, dan pasang di HP

**Files:** Modify `versi.json`, `dokumen/catatan-versi.md`, `dokumen/panduan-aplikasi.md`

- [ ] Versi `0.14.0`; tulis catatan versi dan bagian "Pasang di HP" (`tailscale serve`, pasang dari Chrome/Safari); commit.
- [ ] Minta persetujuan pemilik, lalu kirim ke home server.
- [ ] Pandu pemilik **satu langkah per pesan**: aktifkan HTTPS di Tailscale, jalankan `tailscale serve --bg 8080` di server, buka alamat `https://….ts.net` di HP, pasang ke layar depan.
- [ ] Sesudah alamat diketahui, tambahkan ke `Buka Panduan Tamu.bat` bila pemilik mau; commit.
