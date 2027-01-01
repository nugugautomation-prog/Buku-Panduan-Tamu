# Hospitality Digital Master

Proyek induk untuk produk digital penginapan. Nama ini sementara.

| Produk | Lokasi | Untuk siapa |
| --- | --- | --- |
| 1. Accommodation Website | `template/` | Calon tamu |
| 2. Digital Guest Directory (Panduan Tamu) | `template/` | Tamu yang menginap |
| 3. Internal Audit & Sales Toolkit | `alat-internal/` | Hanya pemilik proyek |

**Yang tayang untuk klien hanya folder `web` buatan Client Generator.** Folder di proyek ini tidak ada yang diunggah langsung.

## Mulai dari sini

- Menyiapkan klien baru: `dokumen/panduan-klien-baru.md`
- Memakai Client Generator: `dokumen/panduan-client-generator.md`
- Mengisi data, warna, logo, dan foto: `dokumen/panduan-konfigurasi.md`
- Memeriksa data sebelum tayang: `dokumen/panduan-validasi.md`
- Memahami susunan proyek: `dokumen/arsitektur.md`
- Mengembalikan versi lama: `dokumen/panduan-backup-restore.md`
- Cara alat internal menyimpan data: `dokumen/penyimpanan-alat.md`
- Menguji di Windows: `dokumen/TAHAP-6A-PANDUAN-TEST-WINDOWS.md`
- Hasil uji Windows: `dokumen/LAPORAN-UJI-WINDOWS.md`
- Temuan dan statusnya: `dokumen/daftar-temuan.md`
- Rencana Client Generator: `dokumen/desain-client-generator.md`
- Riwayat perubahan: `dokumen/catatan-versi.md`

## Sebelum menyimpan ke Git

```
python skrip/tes/baseline.py
python skrip/tes/paket.py
python skrip/tes/tema.py
python skrip/tes/data.py
python skrip/tes/simpan.py
python skrip/tes/generator.py
python skrip/tes/instalasi.py
python skrip/tes/audit.py
python skrip/cek-data/cek-isi.py
```

Hasil "BERSIH" bukan jaminan. Baca sendiri daftar berkas dan isinya.

## Status

Versi 0.5.1. Versi 0.5.0 sudah diuji di Windows 11, dan temuan T34 sampai T42 sudah diperbaiki. **Belum siap untuk klien**, karena belum dicoba di HP sungguhan dan hosting asli (Tahap 6). Nomor versi ada di `versi.json`.
