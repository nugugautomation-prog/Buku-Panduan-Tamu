# Cadangan dan pemulihan

## Proyek ini

| Cadangan | Letak | Kegunaan |
| --- | --- | --- |
| Tag Git `v0.1.0` | Di dalam repo | Kondisi awal |
| `cadangan-baseline-v0.1.0.zip` | Disimpan pemilik di luar repo | Bila repo rusak atau hilang |

Melihat kondisi awal tanpa mengubah pekerjaan sekarang:

```
git worktree add ../baseline-v0.1.0 v0.1.0
```

Folder baru `baseline-v0.1.0` berisi kondisi awal. Isi folder kerja tidak berubah.

Dari zip: extract ke folder kosong, lalu cocokkan dengan `SIDIK-JARI.txt` di dalamnya.

## Data klien

| Folder | Perlu dicadangkan | Alasan |
| --- | --- | --- |
| Folder bahan | **Ya, paling penting** | Satu-satunya sumber isi dan foto asli |
| Folder klien buatan generator | Ya | Bukti apa yang diserahkan. Bisa dibuat ulang dari bahan, tetapi dengan ID baru |

Simpan keduanya di luar repo ini.

## Data calon klien di alat internal

- Tekan **Salin cadangan** di halaman Daftar villa, lalu simpan teksnya di tempat pribadi. **Jangan simpan di repo ini.**
- Untuk memulihkan, tempel teksnya dan tekan **Kembalikan daftar**.
- Data di Claude dan di PC terpisah, dan tidak tersinkron otomatis. Pindahkan dengan salin dan kembalikan.
- Villa yang sudah ada di daftar tidak ditimpa cadangan. Namanya disebut supaya Anda tahu.

### Bila cadangan ditolak

Semua isi diperiksa sebelum dimasukkan. Satu bagian saja bermasalah, seluruh cadangan ditolak dan daftar Anda tidak berubah. Pesannya menyebut nama villa dan bagian yang salah, misalnya:

> Vila Cemara: tanggal pesan dikirim (kirim1) "2027-02-29" bukan tanggal yang benar

| Penyebab | Yang dilakukan |
| --- | --- |
| Teks terpotong | Salin ulang dari tanda `{` pertama sampai `}` terakhir |
| Tanggal tidak benar | Perbaiki di salinan teksnya dengan bentuk `2026-12-29` |
| Versi alat lebih baru | Perbarui alatnya dulu |

Cadangan dari versi 0.3.0 dan sebelumnya tetap bisa dikembalikan.

Bila ada peringatan bentrok yang belum dipilih, cadangan menyertakan kedua versi. Yang dari tab lain diberi nama "(tab lain)".

Cara data disimpan dijelaskan di `penyimpanan-alat.md`.

Panduan ini dilengkapi di Tahap 7.
