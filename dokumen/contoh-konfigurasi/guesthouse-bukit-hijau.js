/* ============================================================
   DATA CONTOH. BUKAN DATA PRODUKSI. Semua isinya karangan.
   Penjelasan tiap bagian: dokumen/panduan-konfigurasi.md
   ============================================================ */
const VILLA = {
  paket: "complete",
  contoh: true,
  nama: "Guesthouse Bukit Hijau",
  whatsapp: "",
  telepon: "",
  waResepsionis: "",
  telResepsionis: "",
  maps: "",
  bahasaUtama: "id",
  fotoUtama: "",

  tema: {
    produk: "Hospitality Digital",
    namaPendek: "Bukit Hijau",
    logo: "assets/icons/contoh-logo.svg", favicon: "assets/icons/contoh-ikon.svg",
    warna: { utama: "#2f4a2c", sekunder: "#e6d3a3", aksen: "#b84f26", latar: "#fffdf8", teks: "#23301f" },
    huruf: "modern", tombol: "lembut", ilustrasi: "polos"
  },

  metadata: {
    judul: { en: "Guesthouse Bukit Hijau, sample hill guesthouse", id: "Guesthouse Bukit Hijau, contoh penginapan bukit" },
    deskripsi: { en: "Sample page. Two simple rooms among rice fields.", id: "Halaman contoh. Dua kamar sederhana di antara sawah." },
    ogJudul: "", ogDeskripsi: "", ogGambar: ""
  },

  slogan: { en: "Two quiet rooms above the rice fields", id: "Dua kamar tenang di atas persawahan" },
  ringkas: { en: "A simple guesthouse for walkers and early risers.", id: "Penginapan sederhana untuk pejalan kaki dan yang suka bangun pagi." },
  profil: { en: "", id: "" },

  ota: [
  ],
  kamar: [
    { nama: { en: "Valley Room", id: "Kamar Lembah" }, foto: "assets/foto/contoh-kamar.svg", contoh: true, orang: 2, harga: 350000, isi: { en: "Double bed and a small balcony.", id: "Kasur double dan balkon kecil." } },
    { nama: { en: "Rice Barn", id: "Kamar Lumbung" }, foto: "", gambar: "kebun", orang: 3, harga: 450000, isi: { en: "Wooden loft with three single beds.", id: "Loteng kayu dengan tiga kasur single." } }
  ],
  fasilitas: [
    { en: "Breakfast included", id: "Termasuk sarapan" },
    { en: "Free parking", id: "Parkir gratis" }
  ],
  galeri: [
  ],
  jarak: [
    { ke: { en: "Village shop", id: "Warung desa" }, menit: 5, cara: { en: "walk", id: "jalan kaki" } }
  ],
  tanya: [
  ],

  menuInfo: { en: "", id: "" },
  menu: [
  ],
  wisata: [
    { n: "Contoh Air Terjun", jenis: "alam", menit: 20, cari: "", i: { en: "Sample entry.", id: "Isian contoh." } }
  ],
  penting: [
    { j: { en: "Breakfast", id: "Sarapan" }, i: { en: "7 to 9 am.", id: "07.00–09.00." } }
  ],
  minta: [
    { en: "Clean towels", id: "Handuk bersih" }
  ],
  caraPakai: [
    { q: { en: "Hot water", id: "Air panas" }, a: { en: "Turn the tap to the left.", id: "Putar keran ke kiri." } }
  ],
  darurat: [
    { j: { en: "Ambulance", id: "Ambulans" }, n: "119" }
  ]
};
