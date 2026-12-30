# Panduan klien baru

1. Siapkan folder bahan di luar proyek ini. Isinya `villa.js` dan `assets/`. Isi sesuai `panduan-konfigurasi.md`.
2. Buat foldernya: `node skrip/buat-klien/buat-klien.mjs`
3. Baca `laporan-qc.md` dan bahas semua WARNING dengan pemilik.
4. Catat hasilnya di alat internal, di bagian **Instalasi klien**.
5. Kerjakan `ceklis-qc.md` sebelum tayang. Yang diunggah hanya isi folder `web`.

Langkah lengkapnya ada di `panduan-client-generator.md`.

**Jangan menyalin folder `template` langsung untuk klien.** Cara itu membawa data yang tidak dibeli (T23) dan pratinjau link yang salah (T25).

## Nomor WhatsApp

- `whatsapp` menerima pertanyaan dari calon tamu.
- `waResepsionis` menerima pesan dari tamu di kamar. Boleh nomor yang sama.
- Boleh ditulis 08…, 628…, atau +628…. Alat yang merapikannya.

## QR kamar

Alamat Guest Directory adalah alamat web ditambah `#guest`. QR tiap kamar memakai `#kamar-1`, `#kamar-2`, dan seterusnya, jadi nomor kamar terisi sendiri. Kartunya dibuat dari `alat-internal/index.html`.

**Jangan menulis password WiFi atau kode pintu di `villa.js`,** karena berkas itu bisa dibaca siapa saja.

## Memakai alat internal

1. Tambah nama villa, jawab pertanyaan singkatnya sambil membuka tombol pencariannya.
2. Salin pesan umpan, kirim lewat WA, lalu tekan "Sudah saya kirim".
3. Tunggu 4 hari. Alat memberi tahu villa mana yang perlu ditindaklanjuti.
4. Tertarik: kerjakan cek lengkap dan kirim laporannya. Diam: kirim satu pesan susulan. Tetap diam atau menolak: berhenti.
5. Setelah pemilik setuju dibantu: pilih pekerjaan, isi biaya, kirim rinciannya, tunggu balasan "Setuju", lalu ikuti daftar bahan dan langkah kerja.

Paket yang disepakati mengikuti pekerjaan yang dicentang: Web villa saja, Panduan Tamu saja, atau keduanya.
