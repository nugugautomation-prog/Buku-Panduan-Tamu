# Cara alat internal menyimpan data

| Dibuka di | Tempat simpan | Terlihat di perangkat lain |
| --- | --- | --- |
| Claude | Database halaman, di akun Anda | Ya |
| Berkas atau web biasa | `localStorage` browser itu | Tidak |
| Aplikasi Panduan Tamu, `/audit` | `localStorage`, lalu home server | Ya |

**Ketiganya terpisah dan tidak tersinkron otomatis.** Pindahkan dengan cadangan.

## Di home server

Tiap villa dibandingkan tiga arah: isi di perangkat ini, isi di server, dan isi terakhir yang pernah sama (`audit-villa-server`).

| Keadaan | Yang terjadi |
| --- | --- |
| Hanya perangkat ini berubah | Dikirim ke server |
| Hanya server berubah | Perangkat ini ikut memperbarui |
| Dua-duanya berubah | Muncul pilihan, tidak ada yang ditimpa |
| Dihapus di perangkat lain | Ikut terhapus, kecuali baru diubah di sini |
| Data browser kosong | Diisi dari server |
| Data server kosong atau mundur | Diisi lagi dari perangkat, tidak menghapus isinya |

## Dua tab di PC

Ibarat dua orang menulis di satu buku tamu. Dulu, orang terakhir mengganti seluruh buku. Sekarang tiap villa punya halaman sendiri, dan isi terbaru dibaca lagi sebelum menulis.

| Keadaan | Yang terjadi |
| --- | --- |
| Dua tab mengubah villa berbeda | Keduanya tersimpan |
| Hanya tab lain yang berubah | Tab ini ikut memperbarui tampilan dan memberi tahu |
| Villa yang sama berubah di dua tab | Tidak ada yang ditimpa. Muncul pilihan |
| Dihapus di satu tab, diubah di tab lain | Muncul pilihan |

Pilihannya:

- **Simpan keduanya.** Isi dari tab ini menjadi villa baru dengan nama "(salinan)". Tidak ada yang hilang.
- **Pakai isi tab ini** atau **Pakai isi tab lain.** Ada penjelasan dulu, karena versi satunya dibuang.

Selama belum dipilih, perubahan Anda disimpan sebagai salinan sementara. Memuat ulang atau menutup tab tidak menghilangkannya.

## Isi simpanan

| Kunci | Isi |
| --- | --- |
| `audit-villa` | `skema`, `rev`, `r` (nomor versi tiap villa), `v` (data villa), `saya` |
| `audit-villa-bentrok:…` | Perubahan yang menunggu pilihan Anda |
| `audit-villa-rusak-…` | Simpanan lama yang tidak terbaca. Tidak dihapus |

Data lama tanpa `skema` tetap terbaca.

Alat memakai kabar `storage` dari browser **dan** nomor versi tiap villa. Kabar saja tidak cukup, karena bisa terlambat atau tidak sampai ke tab yang tertidur. Nomor versi mengenali isi usang yang tertulis kembali.

## Catatan instalasi

Disimpan di dalam data villa masing-masing, di bagian `ins`. Jadi ikut aturan yang sama: ikut cadangan, digabung per villa, dan diperiksa saat dibuka.

- Hanya bagian yang dikenal yang disimpan. Isi yang mirip password atau token ditolak.
- ID yang sudah tercatat, di villa mana pun, tidak dicatat dua kali.
- Data lama tanpa `ins` tetap terbaca.
- Alat tidak bisa membaca folder di PC. Isinya ditempel atau dipilih sendiri.

## Data yang rusak

Villa bertanggal atau berstatus salah tidak mengunci daftar. Villa itu disebut di halaman Daftar villa beserta penyebabnya, dan yang lain tetap bisa dipakai. **Salin data bermasalah** menyalin isi aslinya.

## Batasannya

- Bila dua tab menulis di saat yang persis sama lalu salah satunya langsung ditutup, ketikan terakhir di tab itu masih mungkin hilang. Browser tidak menyediakan kunci penuh untuk `localStorage`.
- Di Claude, villa yang sama diubah di dua perangkat bersamaan masih memakai simpanan terakhir (T27, Tahap 7).
- Membersihkan data browser menghapus daftar. Salin cadangan secara berkala.
- Password WiFi di kartu QR tidak pernah disimpan.
