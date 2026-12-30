# Panduan Tamu, Bagian 3: Cetak kartu kamar

**Goal:** Satu tombol menghasilkan lembar A4 (4 kartu) untuk semua kamar, berisi QR Panduan Tamu dan QR WiFi.

**Architecture:** Digambar di browser (`aplikasi/publik/kartu.js`, canvas), memakai gambar kartu dari `alat-internal` dan `qrcode.js` (MIT). Kata sandi WiFi tidak dikirim ke mana pun.

**Spec:** `dokumen/desain-panduan-tamu-tahap-1.md`

## Global Constraints
- Hanya untuk penginapan yang sedang online: alamat di QR diambil dari status online, tidak diketik.
- Nomor kamar di alamat harus cocok dengan halaman tamu: `#kamar-[a-z0-9-]{1,30}`.
- Isian disimpan dulu sebelum kartu dibuat.
- Tanpa nama WiFi, kartu hanya berisi QR Panduan Tamu.

## Review Focus
1. Kamar kembar ("1" dan "Kamar 1"): satu kartu, diberi tahu.
2. Kata sandi WiFi dengan `; : , "` : QR WiFi tetap benar.
3. Belum online atau dimatikan: tidak ada kartu, dijelaskan sebabnya.

### Task 1: Kartu dan tombolnya
**Files:** Create `aplikasi/publik/kartu.js`, `aplikasi/publik/qrcode.js`, `aplikasi/publik/qrcode-LICENSE` · Modify `server.mjs`, `publik/index.html`, `publik/isian.js`, panduan, versi `0.8.0` · Test `skrip/tes/aplikasi.py`
- [ ] Tes gagal (QR dibaca ulang dengan OpenCV), lalu kode, lalu semua tes GAGAL 0, commit.
