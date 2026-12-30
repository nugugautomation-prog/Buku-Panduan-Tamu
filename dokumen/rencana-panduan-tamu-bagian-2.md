# Panduan Tamu, Bagian 2: Online-kan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (or superpowers:subagent-driven-development) to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Satu tombol menayangkan Panduan Tamu sebuah penginapan di `https://<slug>.<akun>.workers.dev`, bisa dikembalikan dan dimatikan.

**Architecture:** Aplikasi menyusun ulang panduan lewat Client Generator, lalu mengunggah isi folder `web` sebagai Worker berisi berkas statis lewat Direct Upload API Cloudflare (`fetch` bawaan Node). Tanpa `wrangler` dan tanpa paket npm.

**Tech Stack:** Node.js 24, Python + Playwright untuk tes, Cloudflare API.

**Spec:** `dokumen/desain-panduan-tamu-tahap-1.md`. Penyimpangan: rancangan menyebut `wrangler`; API langsung dipilih supaya tidak ada paket tambahan di home server.

## Global Constraints

- Mengunggah hanya saat pemilik menekan tombol dan menyetujui alamatnya.
- Hanya isi folder `web` yang diunggah. Kata sandi WiFi, folder data, dan laporan tidak pernah diunggah.
- Aplikasi tidak boleh menimpa Worker yang tidak dibuatnya sendiri.
- Bila ada ERROR pemeriksa, tidak diunggah.
- Panduan tidak boleh muncul di Google (`X-Robots-Tag: noindex`).
- `CF_AKUN` dan `CF_TOKEN` dimasukkan pemilik sendiri di server. Tidak pernah masuk repo, catatan server, atau jawaban ke browser.
- Tes memakai API tiruan (`CF_URL`). Unggahan sungguhan hanya di Tugas 4, data karangan, setelah pemilik setuju.
- Teks layar: bahasa Indonesia sederhana. Versi akhir: template `0.7.0`, generator `1.1.0`. Commit lokal, tanpa push.

## Review Focus

1. Nama penginapan sama dengan Worker lain di akun: ditolak, Worker itu tidak berubah. [Tugas 1]
2. Internet putus atau token salah di tengah unggahan: versi online lama tetap, pesan menyebut sebabnya. [Tugas 1]
3. Token kurang izin: pesan menyebut izin yang harus ditambah, bukan kode angka. [Tugas 1]
4. Tombol ditekan dua kali: satu unggahan. [Tugas 2]
5. Isian diubah tetapi belum di-online-kan: layar menunjukkan bahwa yang online masih versi lama. [Tugas 3]

---

### Task 1: Modul terbit

**Files:** Create `aplikasi/terbit.mjs` · Test `skrip/tes/aplikasi.py` (API tiruan diperluas)

**Interfaces:**
- `terbitkan(folder, slug) -> { alamat, waktu }`: mengunggah `folder/contoh/web`.
- `kembalikan(folder, slug) -> { alamat, waktu }`: menayangkan versi sebelum yang sedang tayang.
- `matikan(folder, slug) -> void`
- `statusOnline(folder) -> null | { alamat, aktif, waktu, bisaKembali }`
- Catatan `folder/online.json`: `{ nama, alamat, aktif, tayang, versi: [{ id, waktu, sidik }] }`, ditulis lewat tmp lalu rename, hanya setelah Cloudflare menjawab berhasil.
- Semua kegagalan dilempar sebagai `Error` berbahasa Indonesia untuk pemilik.
- Env: `CF_AKUN`, `CF_TOKEN`, `CF_URL` (sama dengan `terjemah.mjs`).

Urutan API: `GET workers/subdomain` → bila `online.json` belum ada, pastikan `GET workers/scripts` tidak memuat nama itu → `POST workers/scripts/{nama}/assets-upload-session` → `POST workers/assets/upload?base64=true` (Bearer JWT dari langkah sebelumnya) → `PUT workers/scripts/{nama}` dengan `metadata.assets = { jwt, config: { _headers, html_handling: "auto-trailing-slash" } }`, tanpa modul → `POST workers/scripts/{nama}/subdomain {enabled: true, previews_enabled: false}` → baca id versi dari `GET workers/scripts/{nama}/deployments`. Kembali: `POST …/deployments {strategy:"percentage", versions:[{version_id, percentage:100}]}`. Matikan: `subdomain {enabled:false}`.

`_headers`: isi dari Tugas 1 rencana 6B (`dokumen/rencana-tahap-6b.md`), ditambah `X-Robots-Tag: noindex`.

- [ ] Tulis tes yang gagal: unggahan memuat tepat berkas di `web`; kata sandi WiFi karangan tidak ada di kiriman mana pun; nama bentrok ditolak tanpa satu pun PUT; unggahan gagal tidak mengubah `online.json`; 403 menghasilkan pesan berisi "Workers Scripts"; token tidak muncul di pesan atau catatan server; kembali menayangkan id sebelumnya; matikan mengirim `enabled:false`.
- [ ] Jalankan `py -3 skrip/tes/aplikasi.py`. Harapan: tes baru GAGAL.
- [ ] Tulis `terbit.mjs`. Jalankan lagi. Harapan: GAGAL 0.
- [ ] Commit.

### Task 2: Rute server

**Files:** Modify `aplikasi/server.mjs` · Test `skrip/tes/aplikasi.py`

**Interfaces:**
- `GET /api/<slug>/online` → `statusOnline` + `alamatBaru` + `berubah` (isian sekarang beda `sidik`-nya dengan yang tayang).
- `POST /api/<slug>/online` `{ setuju: "<alamat>" }` → `buatContoh` lalu `terbitkan`; `{ berhasil, pesan[], alamat }`. `setuju` harus sama dengan alamat yang akan dipakai.
- `POST /api/<slug>/online/kembali`, `POST /api/<slug>/online/matikan`.
- Antrean per penginapan sama dengan `buatContoh`.

- [ ] Tulis tes yang gagal: tanpa masuk 401; tanpa `setuju` yang cocok tidak ada panggilan ke Cloudflare; isian belum lengkap mengembalikan pesan pemeriksa dan tidak mengunggah; dua POST bersamaan menghasilkan satu PUT; tanpa `CF_TOKEN` pesannya "Kunci Cloudflare belum diisi".
- [ ] Jalankan, lihat GAGAL, tulis rute, jalankan lagi. Harapan: GAGAL 0.
- [ ] Commit.

### Task 3: Tombol di halaman isian, dan header diuji di browser

**Files:** Modify `aplikasi/publik/index.html`, `aplikasi/publik/isian.js` · Test `skrip/tes/aplikasi.py`

Kotak "Online" di atas bagian isian: alamat (tautan), kapan terakhir, tulisan "Ada perubahan yang belum online" bila `berubah`; tombol **Online-kan**, **Kembalikan versi sebelumnya**, **Matikan**. Setiap tombol meminta persetujuan. Pada unggahan pertama persetujuannya berbunyi: "Alamat ini akan dicetak di kartu kamar dan tidak bisa diganti: `<alamat>`".

- [ ] Tulis tes yang gagal: batal pada persetujuan tidak mengunggah; setuju menampilkan alamat; mengubah isian memunculkan "belum online"; di 375 px tidak ada geser samping.
- [ ] Tulis tes header: hasil contoh disajikan dengan `_headers` tadi; tidak ada pelanggaran `Content-Security-Policy` di konsol; foto, ganti bahasa, dan tombol WhatsApp bekerja.
- [ ] Jalankan, lihat GAGAL, kerjakan, jalankan semua tes. Harapan: GAGAL 0.
- [ ] Commit.

### Task 4: Pasang dan coba sungguhan

**Files:** Modify `aplikasi/Dockerfile`, `aplikasi/contoh.env`, `dokumen/panduan-aplikasi.md`, `versi.json`, `dokumen/catatan-versi.md`

- [ ] Tambahkan `terbit.mjs` ke `COPY` di Dockerfile (tes isi wadah harus tetap lulus), perbarui versi dan panduan (izin token: Workers Scripts Edit dan Workers AI).
- [ ] Jalankan semua tes. Harapan: GAGAL 0. Commit.
- [ ] Pandu pemilik, satu langkah per pesan: buat token, isi `.env`, pasang.
- [ ] Buat satu penginapan karangan bersama pemilik, online-kan **setelah pemilik setuju**, buka di HP memakai data seluler. Periksa: foto, dua bahasa, tombol WhatsApp, header (`curl -I`), kembali ke versi sebelumnya, matikan. Terjemahan Workers AI juga dibuktikan di sini.

## Sesudahnya

Bagian 3: kartu QR kamar. Sebelum ditawarkan ke orang: tombol "Unduh cadangan" dan hapus penginapan.
