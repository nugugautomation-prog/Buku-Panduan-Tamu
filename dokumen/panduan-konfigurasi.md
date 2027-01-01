# Panduan konfigurasi penginapan

Semua isi tiap klien ada di satu berkas, `villa.js`. HTML tidak perlu diubah.

- Salin `template/villa.js` ke folder bahan klien, lalu isi di sana. Isinya masih placeholder.
- Isi semua data yang ada, termasuk yang belum dibeli. Client Generator yang memilahnya sesuai `paket`.
- Contoh lengkap ada di `dokumen/contoh-konfigurasi/`. **Semuanya data karangan, bukan data produksi.**

| Contoh | Menunjukkan |
| --- | --- |
| `villa-kelapa-miring.js` | Semua bagian terisi, dengan tampilan bawaan |
| `guesthouse-bukit-hijau.js` | Warna, huruf, tombol, dan logo berbeda, tanpa menu makanan dan galeri |

Untuk mencoba contoh: salin folder `template` ke tempat lain, ganti `villa.js`-nya dengan salah satu contoh, lalu salin `contoh-logo.svg` dan `contoh-ikon.svg` ke `assets/icons/` dan gambar lainnya ke `assets/foto/`.

## Aturan menulis

- Tulisan dua bahasa selalu `{ en: "...", id: "..." }`.
- Harga ditulis angka saja, misalnya `850000`. Tulisan seperti `"Mulai Rp500 ribu"` juga bisa untuk kamar dan transportasi.
- Tiap baris diakhiri koma. Satu koma hilang membuat halaman menampilkan "Halaman ini belum siap", bukan web penginapan.
- Bagian yang tidak wajib boleh dihapus. Halaman tetap jalan dan bagian itu tidak tampil.
- Setiap selesai mengubah, jalankan pemeriksa: `node skrip/cek-data/cek-klien.mjs FOLDER --bahan`. Rinciannya di `panduan-validasi.md`.
- Jangan menulis password WiFi, kode pintu, atau data pribadi. Berkas ini bisa dibaca siapa saja.

## Tema

| Isi | Kegunaan | Bila kosong |
| --- | --- | --- |
| `nama` | Nama penginapan, ditulis di luar `tema` | Wajib diisi |
| `tema.namaPendek` | Tulisan di menu atas | Memakai `nama` |
| `tema.logo` | Gambar di menu atas, misalnya `assets/icons/logo.svg` | Tulisan nama |
| `tema.favicon` | Ikon kecil di tab browser | Ikon bawaan browser |
| `tema.warna.utama` | Menu, formulir, dan kepala Panduan Tamu | Biru laut |
| `tema.warna.sekunder` | Warna pendamping | Kuning mangga |
| `tema.warna.aksen` | Tombol | Oranye karang |
| `tema.warna.latar` | Latar halaman, pakai warna terang | Putih |
| `tema.warna.teks` | Tulisan, pakai warna gelap | Biru tua |
| `tema.huruf` | `"klasik"`, `"modern"`, `"elegan"`, atau `"hangat"` | `"klasik"` |
| `tema.tombol` | `"bulat"`, `"lembut"`, atau `"kotak"` | `"bulat"` |
| `tema.ilustrasi` | Gambar contoh di bagian atas: `"pantai"` atau `"polos"` | `"pantai"` |
| `tema.produk` | Nama sementara produk Anda. Tidak tampil ke tamu | Tidak ditulis |

- Warna ditulis dengan 6 huruf atau angka, misalnya `"#2f4a2c"`.
- Warna tulisan di atas tombol dipilih otomatis supaya terbaca. Warna tengah bisa digelapkan sedikit untuk alasan yang sama.
- Warna mode gelap dihitung otomatis dari warna utama.
- Salah tulis tidak merusak halaman. Warna bawaan dipakai, dan penyebabnya tertulis di pita atas selama `contoh: true`.

Nama produk sementara "Hospitality Digital" hanya ditulis di `tema.produk` dan `README.md`. Merek permanen belum ditentukan.

## Judul dan keterangan halaman

| Isi `metadata` | Kegunaan | Bila kosong |
| --- | --- | --- |
| `judul` | Judul tab browser | `nama` |
| `deskripsi` | Keterangan di hasil pencarian | `ringkas` |
| `ogJudul`, `ogDeskripsi` | Judul dan keterangan saat link dibagikan | Mengikuti dua isi di atas |
| `alamat` | Alamat web klien, misalnya `https://nama-villa.com` | Alamat kanonis dan gambar pratinjau tidak dibuat |
| `ogGambar` | Gambar saat link dibagikan: `{ foto: "assets/foto/depan.jpg", contoh: false }`. Pakai JPG atau PNG | Tidak ada |

`bahasaUtama` dipakai bila bahasa HP tamu bukan Indonesia atau Inggris.

Client Generator menulis semua ini langsung ke HTML, jadi pratinjau link bisa membacanya. Bahasanya mengikuti `bahasaUtama`.

Bila `deskripsi` kosong, paket web memakai `ringkas`, dan paket Panduan Tamu memakai kalimat umum.

## Web penginapan

| Isi | Bentuk | Wajib |
| --- | --- | --- |
| `slogan`, `ringkas` | Dua bahasa | Ya |
| `profil` | Dua bahasa, cerita singkat | Tidak |
| `kamar` | `nama`, `foto`, `orang` (kapasitas), `harga`, `isi` | Ya, minimal satu |
| `fasilitas` | Daftar dua bahasa. Tampil juga di Panduan Tamu | Tidak |
| `galeri` | `foto`, `jenis`, `ket`, dan `contoh` | Tidak |
| `jarak` | `ke`, `menit`, `cara` | Tidak |
| `tanya` | `q` pertanyaan, `a` jawaban | Tidak |
| `ota` | `nama`, `link`. Link kosong tidak tampil | Tidak |

Kamar tanpa harga menampilkan "Tanya harga".

## Foto

- Simpan di `assets/foto/`. Nama berkas cukup huruf, angka, dan tanda hubung. Ukuran yang disarankan: lebar 1600 piksel, di bawah 400 KB.
- `jenis` di galeri: `"kamar"`, `"area"`, `"fasilitas"`, atau `"sekitar"`.
- `fotoUtama` ditulis `{ foto: "assets/foto/depan.jpg", contoh: false, ket: { en: "…", id: "…" } }`. Bentuk lama yang hanya berisi alamat tetap terbaca, tetapi dianggap belum dipastikan.

Setiap foto punya status. Aturannya sama untuk foto utama, kamar, dan galeri:

| Yang ditulis | Artinya | Yang dilihat tamu |
| --- | --- | --- |
| `contoh: false` | Anda sudah memastikan ini foto asli penginapan dan pemilik mengizinkan | Foto tanpa tanda |
| `contoh: true` | Gambar contoh | Tanda "Gambar contoh" |
| Tidak ditulis | Belum jelas | Tanda "Belum dipastikan foto asli" |

**Client Generator hanya menerima `contoh: false` atau foto kosong.** Dua status lainnya menghentikan pembuatan.

Alat tidak bisa mengenali foto asli. Jadi `contoh: false` adalah pernyataan Anda, bukan hasil pemeriksaan.

| Keadaan | Yang tampil di web klien |
| --- | --- |
| Foto kamar kosong | "Foto menyusul" |
| `galeri: []` | Penjelasan singkat dan tombol minta foto lewat WhatsApp |
| Bagian `galeri` dihapus | Tidak ada judul dan menu Foto |
| Foto gagal dimuat | "Foto ini tidak bisa dimuat" |
| `fotoUtama` kosong atau gagal | Latar warna utama, tanpa ilustrasi |

## Panduan Tamu

| Isi | Bentuk | Wajib |
| --- | --- | --- |
| `penting` | `j` judul, `i` isi | Tidak |
| `caraPakai` | `q` alat, `a` caranya | Tidak |
| `aturan` | Daftar dua bahasa | Tidak |
| `menuInfo`, `menu` | `kelompok`, lalu `isi`: `n`, `i`, `harga` angka | Tidak |
| `wisata` | `n`, `jenis`, `menit`, `cari`, `i`, `tip` | Tidak |
| `transportasi` | `n`, `i`, `harga` | Tidak |
| `minta` | Daftar dua bahasa | Tidak |
| `darurat` | `j` nama, `n` nomor | Ya, minimal satu nomor |

## Kontak

| Isi | Untuk | Wajib di paket | Bila kosong atau salah |
| --- | --- | --- | --- |
| `whatsapp` | Pemesanan dari calon tamu | `website_only`, `complete` | Tombol pesan mati, dengan penjelasan |
| `waResepsionis` | Pesan dari tamu di kamar | Tidak, bila `whatsapp` terisi | Kosong: memakai `whatsapp`. Salah tulis: tombol mati, tidak pindah diam-diam |
| `ulasanGoogle` | Tombol ulasan di halaman depan dan Info | Tidak | Kosong: tombol tidak tampil. Bukan link Google: tidak bisa tayang |
| `telResepsionis` | Tombol telepon di halaman Darurat | `guest_directory_only`, `complete` | Tombol tidak tampil |
| `darurat` | Ambulans, polisi, pemadam, dan klinik | `guest_directory_only`, `complete` | Nomor kosong tidak tampil |
| `telepon` | Tulisan di kaki halaman web | Tidak | Tidak tampil |

Nomor klinik terdekat tidak menahan penayangan, tetapi selalu diingatkan. Tanyakan ke pemilik. **Jangan mengira-ngira nomor darurat.**

### Cara menulis nomor WhatsApp

| Anda tulis | Dibuka sebagai |
| --- | --- |
| `08xx-xxxx-xxxx` | `628xxxxxxxxxx` |
| `628xxxxxxxxxx` | Tetap |
| `+62 8xx xxxx xxxx` | `628xxxxxxxxxx` |
| `+61 …` atau kode negara lain | Kode negara itu. Tanda `+` wajib ditulis |

Nomor yang terlalu pendek, terlalu panjang, berisi huruf, atau tidak jelas awalannya ditolak. Alat tidak menebak. Bentuk yang benar belum tentu nomornya aktif, jadi kirim satu pesan percobaan.
