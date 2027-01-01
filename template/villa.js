/* ============================================================
   GANTI FILE INI SAJA UNTUK SETIAP KLIEN.
   Isinya masih placeholder. BUKAN DATA PRODUKSI.
   en = bahasa Inggris, id = bahasa Indonesia.
   Penjelasan lengkap ada di dokumen/panduan-konfigurasi.md
   JANGAN tulis password WiFi atau kode pintu di sini: file ini bisa dibaca siapa saja.
   ============================================================ */
const VILLA = {
  /* PAKET yang dibeli klien. Pilih satu:
     "website_only"          = hanya web penginapan
     "guest_directory_only"  = hanya Panduan Tamu / Guest Directory
     "complete"              = keduanya */
  paket: "complete",
  contoh: true,                 // true = ada tanda "contoh". Ubah ke false saat dipakai klien.

  /* ---------- KONTAK ---------- */
  nama: "Nama Penginapan",
  whatsapp: "",                 // WA pemesanan. Boleh 08…, 628…, atau +628…
  telepon: "",
  waResepsionis: "",            // WA yang menerima pesan dari tamu di kamar. Kosong = pakai nomor whatsapp
  telResepsionis: "",           // telepon resepsionis untuk keadaan darurat. Wajib untuk Panduan Tamu
  maps: "",                     // tempel link Google Maps

  /* ---------- IDENTITAS DAN TEMA ---------- */
  bahasaUtama: "en",            // dipakai bila bahasa HP tamu bukan Indonesia atau Inggris
  fotoUtama: { foto: "", ket: { en: "", id: "" } },
                                // contoh: { foto: "assets/foto/depan.jpg", contoh: false, ket: { en: "…", id: "…" } }
                                // STATUS FOTO, berlaku untuk semua foto:
                                //   contoh: false = foto asli penginapan ini, sudah dipastikan dan diizinkan pemilik
                                //   contoh: true  = gambar contoh, selalu diberi tanda
                                //   tidak ditulis = dianggap belum dipastikan, dan diberi tanda
  tema: {
    produk: "Hospitality Digital",   // nama sementara produk Anda, tidak tampil ke tamu
    namaPendek: "",             // untuk menu atas. Kosong = pakai nama
    logo: "",                   // contoh: "assets/icons/logo.svg". Kosong = tulisan nama
    favicon: "",                // ikon kecil di tab browser
    warna: {                    // tulis seperti "#0d4a55". Kosong = warna bawaan
      utama: "",                // latar formulir dan menu
      sekunder: "",             // warna pendamping
      aksen: "",                // tombol
      latar: "",                // latar halaman, pakai warna terang
      teks: ""                  // tulisan, pakai warna gelap
    },
    huruf: "klasik",            // "klasik", "modern", "elegan", atau "hangat"
    tombol: "bulat",            // "bulat", "lembut", atau "kotak"
    ilustrasi: "pantai"         // gambar contoh saat fotoUtama kosong: "pantai" atau "polos"
  },

  /* ---------- JUDUL TAB DAN KETERANGAN HALAMAN ---------- */
  metadata: {
    judul:     { en: "", id: "" },       // kosong = nama penginapan
    deskripsi: { en: "", id: "" },       // kosong = isi ringkas
    ogJudul: "", ogDeskripsi: "",
    alamat: "",                          // alamat web klien, contoh: "https://nama-villa.com". Kosong = belum ada domain
    ogGambar: ""                         // gambar pratinjau link, contoh: { foto: "assets/foto/depan.jpg", contoh: false }
  },

  /* ---------- FOTO PANDUAN TAMU (boleh kosong) ----------
     sampul: { foto: "assets/foto/depan.jpg", contoh: false }
     Isi menu, wisata, dan caraPakai juga boleh memakai foto dan contoh. */

  /* ---------- WEB PENGINAPAN ---------- */
  slogan:  { en: "Your slogan here", id: "Slogan penginapan di sini" },
  ringkas: { en: "One sentence about the place.", id: "Satu kalimat tentang penginapan." },
  profil:  { en: "", id: "" },           // cerita singkat. Kosong = bagian ini tidak tampil

  ota: [                        // link kosong tidak tampil di web klien
    { nama: "Airbnb", link: "" },
    { nama: "Booking.com", link: "" },
    { nama: "Agoda", link: "" }
  ],
  kamar: [                      // harga: angka saja, tanpa titik. orang: jumlah tamu paling banyak
    { nama: { en: "Room name", id: "Nama kamar" }, foto: "", orang: 2, harga: "", isi: { en: "Bed type, view, bathroom.", id: "Jenis kasur, pemandangan, kamar mandi." } }
  ],
  fasilitas: [                  // tampil di web dan di Panduan Tamu
    { en: "Facility", id: "Fasilitas" }
  ],
  galeri: [                     // jenis: "kamar", "area", "fasilitas", atau "sekitar". Hapus seluruh galeri bila tidak dipakai
    /* { foto: "assets/foto/kolam.jpg", jenis: "fasilitas", contoh: false, ket: { en: "The pool", id: "Kolam renang" } } */
  ],
  jarak: [                      // menit, ukur sendiri dari lokasi klien
    { ke: { en: "Place", id: "Nama tempat" }, menit: 10, cara: { en: "drive", id: "naik mobil" } }
  ],
  tanya: [
    { q: { en: "Question", id: "Pertanyaan" }, a: { en: "Answer", id: "Jawaban" } }
  ],

  /* ---------- PANDUAN TAMU / GUEST DIRECTORY ---------- */
  penting: [
    { j: { en: "Breakfast", id: "Sarapan" }, i: { en: "Time and place", id: "Jam dan tempat" } },
    { j: { en: "Check-out", id: "Check-out" }, i: { en: "Time", id: "Jam" } }
  ],
  caraPakai: [
    { q: { en: "Hot water", id: "Air panas" }, a: { en: "How to use it", id: "Cara memakainya" } }
  ],
  aturan: [
    { en: "House rule", id: "Aturan penginapan" }
  ],
  menuInfo: { en: "", id: "" },
  menu: [                       // harga: angka saja, tanpa titik. Kosongkan bila tidak menyediakan makanan
    { kelompok: { en: "Main dishes", id: "Makanan utama" }, isi: [
      { n: { en: "Dish", id: "Nama makanan" }, i: { en: "Contents and allergens", id: "Isi dan bahan pemicu alergi" }, harga: 0 } ] }
  ],
  wisata: [                     // jenis: "pantai", "alam", atau "budaya". cari = kata pencarian di Google Maps
    { n: "Nama tempat", jenis: "alam", menit: 30, cari: "", i: { en: "What to see", id: "Apa yang menarik" }, tip: { en: "Advice", id: "Saran" } }
  ],
  transportasi: [
    { n: { en: "Transport", id: "Transportasi" }, i: { en: "How to book", id: "Cara memesan" }, harga: "" }
  ],
  ulasanGoogle: "",             // link "Minta ulasan" dari profil Google Maps. Kosong = tombol ulasan tidak tampil
  minta: [
    { en: "Clean towels", id: "Handuk bersih" },
    { en: "Room cleaning", id: "Bersihkan kamar" },
    { en: "Something is broken", id: "Ada yang rusak" }
  ],
  darurat: [                    // cek nomor setempat sebelum tayang
    { j: { en: "Ambulance", id: "Ambulans" }, n: "119" },
    { j: { en: "Police", id: "Polisi" }, n: "110" },
    { j: { en: "Fire", id: "Pemadam kebakaran" }, n: "113" },
    { j: { en: "Nearest clinic", id: "Klinik terdekat" }, n: "" }
  ]
};
