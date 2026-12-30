/* ============================================================
   DATA CONTOH. BUKAN DATA PRODUKSI. Semua isinya karangan.
   Penjelasan tiap bagian: dokumen/panduan-konfigurasi.md
   ============================================================ */
const VILLA = {
  /* PAKET yang dibeli klien. Pilih satu:
     "website_only"          = hanya web penginapan
     "guest_directory_only"  = hanya Panduan Tamu / Guest Directory
     "complete"              = keduanya */
  paket: "complete",

  contoh: true,
  nama: "Villa Kelapa Miring",
  whatsapp: "",                 // boleh 08…, 628…, atau +628…. Kosong = hanya pratinjau pesan.
  telepon: "",
  waResepsionis: "",            // WA yang menerima pesan dari tamu di kamar. Kosong = pakai nomor whatsapp di atas.
  telResepsionis: "",           // nomor telepon resepsionis untuk keadaan darurat, contoh bentuk: "+62xxxxxxxxxxx"
  maps: "",                     // tempel link Google Maps
  bahasaUtama: "en",
  fotoUtama: "",

  tema: {
    produk: "Hospitality Digital",
    namaPendek: "Kelapa Miring",
    logo: "", favicon: "assets/icons/contoh-ikon.svg",
    warna: { utama: "", sekunder: "", aksen: "", latar: "", teks: "" },
    huruf: "klasik", tombol: "bulat", ilustrasi: "pantai"
  },

  metadata: {
    judul:     { en: "Villa Kelapa Miring, sample beach villa", id: "Villa Kelapa Miring, contoh villa pantai" },
    deskripsi: { en: "Sample page. Three rooms on the beach in North Lombok.", id: "Halaman contoh. Tiga kamar di tepi pantai Lombok Utara." },
    ogJudul: "", ogDeskripsi: "", ogGambar: ""
  },


  slogan:   { en: "Three rooms, one leaning palm, sunset over Bali", id: "Tiga kamar, satu kelapa miring, senja di atas Bali" },
  ringkas:  { en: "A small beachfront stay in North Lombok, a short boat ride from the Gili islands.",
              id: "Penginapan kecil di tepi pantai Lombok Utara, dekat penyeberangan ke tiga Gili." },

  profil: { en: "A family house turned into a small villa. The owners live next door and help with boats, drivers and dinner.", id: "Rumah keluarga yang dijadikan villa kecil. Pemiliknya tinggal di sebelah dan siap membantu soal kapal, sopir, dan makan malam." },

  ota: [                        // kosongkan link yang tidak dipakai, atau hapus barisnya
    { nama: "Airbnb", link: "" },
    { nama: "Booking.com", link: "" },
    { nama: "Agoda", link: "" }
  ],

  kamar: [                      // gambar: "laut", "kebun", atau "kolam". Isi foto untuk memakai foto asli.
    { nama: { en: "Sea Room", id: "Kamar Laut" }, foto: "", gambar: "laut", orang: 2, harga: 850000,
      isi: { en: "King bed facing the water, private terrace, outdoor shower.", id: "Kasur king menghadap laut, teras sendiri, shower luar ruang." } },
    { nama: { en: "Garden Room", id: "Kamar Kebun" }, foto: "", gambar: "kebun", orang: 2, harga: 600000,
      isi: { en: "Queen bed, shaded porch among the frangipani, the quietest room.", id: "Kasur queen, beranda teduh di antara kamboja, kamar paling tenang." } },
    { nama: { en: "Pool Family Room", id: "Kamar Keluarga Kolam" }, foto: "", gambar: "kolam", orang: 4, harga: 1100000,
      isi: { en: "One king and two single beds, a few steps from the pool.", id: "Satu kasur king dan dua single, beberapa langkah dari kolam." } }
  ],

  fasilitas: [
    { en: "Breakfast included", id: "Termasuk sarapan" },
    { en: "Swimming pool", id: "Kolam renang" },
    { en: "Air conditioning", id: "AC" },
    { en: "Free WiFi", id: "WiFi gratis" },
    { en: "Hot shower", id: "Air panas" },
    { en: "Free parking", id: "Parkir gratis" },
    { en: "Motorbike rental", id: "Sewa motor" },
    { en: "Airport pick-up on request", id: "Jemput bandara bila diminta" }
  ],

  galeri: [
    { foto: "assets/foto/contoh-kamar.svg", jenis: "kamar", contoh: true, ket: { en: "Sea Room", id: "Kamar Laut" } },
    { foto: "assets/foto/contoh-kolam.svg", jenis: "fasilitas", contoh: true, ket: { en: "The pool", id: "Kolam renang" } },
    { foto: "assets/foto/contoh-halaman.svg", jenis: "area", contoh: true, ket: { en: "The garden path", id: "Jalan setapak di halaman" } },
    { foto: "assets/foto/contoh-pantai.svg", jenis: "sekitar", contoh: true, ket: { en: "The beach in front", id: "Pantai di depan villa" } }
  ],

  jarak: [                      // menit, ukur sendiri dari lokasi klien
    { ke: { en: "Beach", id: "Pantai" }, menit: 1, cara: { en: "walk", id: "jalan kaki" } },
    { ke: { en: "Bangsal harbour, boats to the Gilis", id: "Pelabuhan Bangsal, kapal ke Gili" }, menit: 15, cara: { en: "drive", id: "naik mobil" } },
    { ke: { en: "Senaru waterfalls", id: "Air terjun Senaru" }, menit: 60, cara: { en: "drive", id: "naik mobil" } },
    { ke: { en: "Lombok airport", id: "Bandara Lombok" }, menit: 110, cara: { en: "drive", id: "naik mobil" } }
  ],

  tanya: [
    { q: { en: "What time are check-in and check-out?", id: "Jam berapa check-in dan check-out?" },
      a: { en: "Check-in from 2 pm, check-out by 11 am. You can leave bags with us before and after.", id: "Check-in mulai 14.00, check-out paling lambat 11.00. Tas boleh dititipkan sebelum dan sesudahnya." } },
    { q: { en: "How do I pay when I book by WhatsApp?", id: "Bagaimana cara bayar kalau pesan lewat WhatsApp?" },
      a: { en: "We first confirm your dates, then send the deposit details. Your room is held once the deposit arrives.", id: "Kami pastikan tanggalnya dulu, lalu kirim rincian DP. Kamar terkunci setelah DP masuk." } },
    { q: { en: "I already booked on Airbnb, Booking.com or Agoda. What now?", id: "Saya sudah pesan di Airbnb, Booking.com, atau Agoda. Lalu bagaimana?" },
      a: { en: "Your booking is safe there. Please send changes and payments through that same app.", id: "Pesanan Anda aman di sana. Perubahan dan pembayaran tetap lewat aplikasi yang sama." } },
    { q: { en: "Can you arrange a boat or a guide?", id: "Bisa bantu carikan kapal atau guide?" },
      a: { en: "Yes. Message us the day before and we will connect you with a local boat or guide.", id: "Bisa. Kabari sehari sebelumnya, nanti kami hubungkan dengan kapal atau guide lokal." } }
  ],

  /* Panduan Tamu / Guest Directory */
  penting: [
    { j: { en: "WiFi", id: "WiFi" }, i: { en: "Scan the WiFi code on the card in your room.", id: "Scan kode WiFi di kartu kamar Anda." } },
    { j: { en: "Breakfast", id: "Sarapan" }, i: { en: "7 to 10 am, by the pool.", id: "07.00–10.00, di samping kolam." } },
    { j: { en: "Check-out", id: "Check-out" }, i: { en: "By 11 am. Leave the key at reception.", id: "Paling lambat 11.00. Titipkan kunci di resepsionis." } },
    { j: { en: "Quiet hours", id: "Jam tenang" }, i: { en: "10 pm to 7 am.", id: "22.00–07.00." } }
  ],
  minta: [
    { en: "Clean towels", id: "Handuk bersih" }, { en: "Room cleaning", id: "Bersihkan kamar" }, { en: "Drinking water", id: "Air minum" },
    { en: "AC or hot water problem", id: "AC atau air panas bermasalah" }, { en: "Motorbike rental", id: "Sewa motor" }, { en: "Boat to the Gilis", id: "Kapal ke Gili" },
    { en: "Airport transfer", id: "Antar ke bandara" }, { en: "Late check-out", id: "Check-out lebih siang" }
  ],
  caraPakai: [
    { q: { en: "Air conditioner", id: "AC" }, a: { en: "Set it to 24°C and close the doors. Please switch it off when you go out.", id: "Atur ke 24°C dan tutup pintu. Mohon matikan saat keluar." } },
    { q: { en: "Hot water", id: "Air panas" }, a: { en: "Turn the tap to the left and wait about one minute.", id: "Putar keran ke kiri dan tunggu sekitar satu menit." } },
    { q: { en: "Drinking water", id: "Air minum" }, a: { en: "Please do not drink from the tap. Refill your bottle at the dispenser by reception.", id: "Air keran jangan diminum. Isi ulang botol di dispenser dekat resepsionis." } },
    { q: { en: "Toilet", id: "Toilet" }, a: { en: "Please put paper in the bin, not in the toilet.", id: "Buang tisu ke tempat sampah, jangan ke kloset." } }
  ],
  /* Menu makanan. harga = angka saja, tanpa titik. Hapus semua isinya kalau villa tidak menyediakan makanan. */
  menuInfo: { en: "Order before 9 pm. Food takes about 30 minutes.", id: "Pesan sebelum 21.00. Makanan siap sekitar 30 menit." },
  menu: [
    { kelompok: { en: "Main dishes", id: "Makanan utama" }, isi: [
      { n: "Ayam Taliwang", i: { en: "Grilled chicken in Lombok chilli sauce, with rice. Spicy.", id: "Ayam bakar bumbu pedas khas Lombok, dengan nasi." }, harga: 65000 },
      { n: "Plecing Kangkung", i: { en: "Water spinach with tomato chilli sambal. Spicy, contains shrimp paste.", id: "Kangkung dengan sambal tomat. Pedas, memakai terasi." }, harga: 25000 },
      { n: "Nasi Goreng", i: { en: "Fried rice with egg and vegetables. Contains egg.", id: "Nasi goreng dengan telur dan sayur." }, harga: 40000 },
      { n: "Ikan Bakar", i: { en: "Grilled fish of the day, with rice and sambal.", id: "Ikan bakar tangkapan hari ini, dengan nasi dan sambal." }, harga: 75000 } ] },
    { kelompok: { en: "Light bites", id: "Camilan" }, isi: [
      { n: "Pisang Goreng", i: { en: "Fried banana. Contains wheat.", id: "Pisang goreng hangat. Memakai terigu." }, harga: 25000 },
      { n: { en: "Fruit plate", id: "Buah potong" }, i: { en: "Fruit in season.", id: "Buah sesuai musim." }, harga: 30000 } ] },
    { kelompok: { en: "Drinks", id: "Minuman" }, isi: [
      { n: { en: "Young coconut", id: "Kelapa muda" }, i: { en: "Served whole.", id: "Disajikan utuh." }, harga: 25000 },
      { n: { en: "Lombok coffee", id: "Kopi Lombok" }, i: { en: "Black, hot or iced.", id: "Kopi hitam, panas atau dingin." }, harga: 20000 } ] }
  ],

  /* Wisata. jenis: "pantai", "alam", atau "budaya". menit = waktu tempuh dari villa, ukur sendiri.
     cari = kata yang dicari di Google Maps. tip = saran dari pemilik villa. */
  wisata: [
    { n: "Pantai Sire", jenis: "pantai", menit: 10, cari: "Pantai Sire Lombok Utara", i: { en: "A long, quiet beach for a walk or a swim.", id: "Pantai panjang yang tenang untuk jalan santai atau berenang." }, tip: { en: "Go in the late afternoon and bring your own water.", id: "Datang sore hari dan bawa air minum sendiri." } },
    { n: "Gili Trawangan, Meno & Air", jenis: "pantai", menit: 15, cari: "Pelabuhan Bangsal Lombok", i: { en: "Three islands without motor vehicles. Snorkel, cycle or do nothing.", id: "Tiga pulau tanpa kendaraan bermotor. Bisa snorkeling, bersepeda, atau santai." }, tip: { en: "Time shown is to Bangsal harbour. Buy tickets at the official counter.", id: "Waktu tempuh sampai Pelabuhan Bangsal. Beli tiket di loket resmi." } },
    { n: "Pura Medana", jenis: "budaya", menit: 12, cari: "Pura Medana Lombok Utara", i: { en: "A small Hindu temple by the sea, lovely near sunset.", id: "Pura kecil di tepi laut, indah menjelang senja." }, tip: { en: "Dress modestly and stay outside during prayers.", id: "Berpakaian sopan dan jangan masuk saat ada sembahyang." } },
    { n: "Sendang Gile & Tiu Kelep", jenis: "alam", menit: 60, cari: "Air Terjun Sendang Gile Senaru", i: { en: "Two waterfalls in Senaru, at the foot of Mount Rinjani.", id: "Dua air terjun di Senaru, di kaki Gunung Rinjani." }, tip: { en: "Go with a local guide and wear shoes that can get wet. Do not go after heavy rain.", id: "Pergi dengan guide lokal dan pakai alas kaki yang boleh basah. Jangan pergi setelah hujan deras." } },
    { n: "Masjid Kuno Bayan Beleq", jenis: "budaya", menit: 65, cari: "Masjid Kuno Bayan Beleq", i: { en: "One of the oldest mosques in Lombok, with bamboo walls.", id: "Salah satu masjid tertua di Lombok, berdinding bambu." }, tip: { en: "Dress modestly and ask before taking photos.", id: "Berpakaian sopan dan minta izin sebelum memotret." } },
    { n: "Hutan Pusuk", jenis: "alam", menit: 35, cari: "Pusuk Monkey Forest Lombok", i: { en: "A forest road over the hills, where wild monkeys live.", id: "Jalan hutan di perbukitan, tempat monyet liar tinggal." }, tip: { en: "Do not feed the monkeys, and keep food and glasses out of reach.", id: "Jangan memberi makan monyet. Simpan makanan dan kacamata." } }
  ],
  aturan: [
    { en: "Please smoke outside only.", id: "Merokok hanya di luar ruangan." },
    { en: "Children must be with an adult at the pool.", id: "Anak-anak harus ditemani orang dewasa di kolam." }
  ],
  transportasi: [
    { n: { en: "Motorbike rental", id: "Sewa motor" }, i: { en: "Bring your licence. Helmets included.", id: "Bawa SIM. Sudah termasuk helm." }, harga: 80000 },
    { n: { en: "Airport transfer", id: "Antar ke bandara" }, i: { en: "Book the day before.", id: "Pesan sehari sebelumnya." }, harga: 400000 }
  ],
  darurat: [
    { j: { en: "Ambulance", id: "Ambulans" }, n: "119" }, { j: { en: "Police", id: "Polisi" }, n: "110" },
    { j: { en: "Fire", id: "Pemadam kebakaran" }, n: "113" }, { j: { en: "Nearest clinic", id: "Klinik terdekat" }, n: "" }
  ]
};
