/* Contoh isian untuk tombol "Bantu isi dengan contoh". Ubah kalimatnya di sini.
   Sengaja tidak ada: nama, nomor telepon, harga, WiFi, kamar, klinik, dan tempat wisata. Itu berbeda di tiap penginapan.
   Tiap contoh membawa tanda "contoh" berisi teks aslinya. Tanda itu tidak berlaku lagi begitu teksnya diubah,
   dan tidak ikut ke halaman tamu. */
(() => {
  const teks = (id, en) => ({ id, en, otomatis: true, sumber: id });
  const contoh = ([id, en]) => ({ ...teks(id, en), contoh: id });
  const INFO = [
    ['Check-in', 'Check-in', 'Mulai jam 14.00', 'From 2:00 PM'],
    ['Check-out', 'Check-out', 'Paling lambat jam 12.00', 'No later than 12:00 noon'],
    ['Sarapan', 'Breakfast', 'Jam 07.00 sampai 10.00', '7:00 to 10:00 AM'],
    ['Jam tenang', 'Quiet hours', 'Jam 22.00 sampai 07.00', '10:00 PM to 7:00 AM'],
  ];
  /* [judul id, judul en, jawaban id, jawaban en] */
  const TANYA = [
    ['Datang larut malam', 'Arriving late at night', 'Kabari resepsionis lewat WhatsApp sebelum jam 18.00, supaya kunci bisa disiapkan.', 'Message reception on WhatsApp before 6:00 PM so we can prepare your key.'],
    ['Check-in lebih awal atau check-out lebih lambat', 'Early check-in or late check-out', 'Tanyakan ke resepsionis sehari sebelumnya. Tergantung kamar kosong, dan mungkin ada biaya tambahan.', 'Ask reception a day ahead. It depends on room availability and may cost extra.'],
    ['Kunci kamar', 'Room key', 'Titipkan kunci di resepsionis saat keluar. Kalau hilang, segera beri tahu kami.', 'Leave your key at reception when you go out. If you lose it, tell us right away.'],
    ['WiFi lambat atau tidak tersambung', 'WiFi is slow or not connecting', 'Matikan WiFi di HP, lalu nyalakan lagi. Kalau masih bermasalah, hubungi resepsionis.', 'Turn WiFi off and on again on your phone. If it still does not work, contact reception.'],
    ['AC', 'Air conditioner', 'Nyalakan dengan remote di kamar. Suhu yang nyaman sekitar 24 sampai 26 derajat. Tutup pintu dan jendela.', 'Use the remote in your room. Around 24 to 26 degrees is comfortable. Keep doors and windows closed.'],
    ['Air panas', 'Hot water', 'Putar keran ke arah tanda merah, lalu tunggu sekitar satu menit.', 'Turn the tap to the red mark and wait about one minute.'],
    ['TV', 'TV', 'Tekan tombol power di remote. Kalau tidak ada gambar, tekan tombol sumber atau input.', 'Press the power button on the remote. If there is no picture, press the source or input button.'],
    ['Listrik dan colokan', 'Power and sockets', 'Listrik 220 volt dengan colokan dua lubang bulat. Adaptor bisa ditanyakan ke resepsionis.', 'Power is 220 volts with two round pin sockets. Ask reception about an adaptor.'],
    ['Listrik padam', 'Power cut', 'Tunggu sebentar. Kalau hanya kamar Anda yang padam, hubungi resepsionis.', 'Please wait a moment. If only your room is without power, contact reception.'],
    ['Air minum', 'Drinking water', 'Jangan minum air keran. Air minum tersedia di resepsionis.', 'Do not drink tap water. Drinking water is available at reception.'],
    ['Handuk, sprei, dan kebersihan kamar', 'Towels, sheets and room cleaning', 'Kamar dibersihkan setiap hari bila diminta. Handuk bisa diganti kapan saja, sprei tiap tiga hari.', 'Rooms are cleaned daily on request. Towels can be changed any time, sheets every three days.'],
    ['Cuci pakaian', 'Laundry', 'Serahkan pakaian ke resepsionis pagi hari. Selesai keesokan harinya. Biaya dihitung per kilogram.', 'Give your clothes to reception in the morning. Ready the next day. Charged per kilogram.'],
    ['Parkir', 'Parking', 'Parkir tersedia di halaman untuk motor dan mobil. Kunci kendaraan dan jangan tinggalkan barang berharga.', 'Parking is available on site for motorbikes and cars. Lock your vehicle and do not leave valuables.'],
    ['Cara membayar', 'How to pay', 'Bisa tunai atau transfer. Pesanan selama menginap dibayar saat check-out.', 'Cash or bank transfer. Orders during your stay are paid at check-out.'],
    ['Tambah kasur atau tamu', 'Extra bed or extra guest', 'Beri tahu resepsionis dulu. Ada biaya tambahan.', 'Please tell reception first. There is an extra charge.'],
    ['Menitipkan koper', 'Leaving your luggage', 'Koper bisa dititipkan di resepsionis sebelum check-in atau sesudah check-out.', 'You can leave your bags at reception before check-in or after check-out.'],
    ['Minimarket, ATM, dan apotek', 'Shop, ATM and pharmacy', 'Tanyakan ke resepsionis, kami tunjukkan yang terdekat.', 'Ask reception and we will point you to the nearest one.'],
    ['Tempat ibadah', 'Places of worship', 'Tanyakan ke resepsionis untuk tempat ibadah terdekat dan jadwalnya.', 'Ask reception about the nearest place of worship and its times.'],
    ['Barang tertinggal', 'Something left behind', 'Hubungi kami lewat WhatsApp. Barang yang ditemukan kami simpan selama 30 hari.', 'Message us on WhatsApp. We keep found items for 30 days.'],
  ];
  const ATURAN = [
    ['Dilarang merokok di dalam kamar', 'No smoking in the room'],
    ['Matikan AC dan lampu saat keluar', 'Turn off the AC and lights when you leave'],
    ['Tamu dari luar lapor ke resepsionis', 'Visitors must report to reception'],
    ['Hewan peliharaan tidak diperbolehkan', 'Pets are not allowed'],
    ['Dilarang memasak di dalam kamar', 'No cooking in the room'],
    ['Simpan barang berharga dengan baik', 'Keep your valuables safe'],
    ['Kerusakan barang kamar dikenakan biaya ganti', 'Damage to room items will be charged'],
  ];
  const MINTA = [['Selimut tambahan', 'Extra blanket'], ['Bantal tambahan', 'Extra pillow'], ['Sabun dan sampo', 'Soap and shampoo'], ['Setrika', 'Iron']];
  const MENU = [
    [['Minuman', 'Drinks'], [['Teh manis', 'Sweet tea', 'Panas atau dingin', 'Hot or iced'], ['Kopi', 'Coffee', 'Kopi hitam, gula terpisah', 'Black coffee, sugar on the side'], ['Air mineral', 'Mineral water', 'Botol 600 ml', '600 ml bottle']]],
    [['Makanan', 'Food'], [['Nasi goreng', 'Fried rice', 'Dengan telur. Mengandung telur dan kedelai', 'With egg. Contains egg and soy'], ['Mi goreng', 'Fried noodles', 'Mengandung gandum, telur, dan kedelai', 'Contains wheat, egg and soy'], ['Roti panggang', 'Toast', 'Dengan selai. Mengandung gandum dan susu', 'With jam. Contains wheat and milk']]],
  ];
  const INFO_MENU = ['Pesan sebelum jam 20.00. Diantar ke kamar.', 'Order before 8:00 PM. Delivered to your room.'];
  const TRANSPORT = [
    ['Sewa motor', 'Motorbike rental', 'Pesan ke resepsionis sehari sebelumnya. Bawa SIM dan pakai helm.', 'Book with reception a day ahead. Bring your licence and wear a helmet.'],
    ['Antar jemput bandara', 'Airport transfer', 'Kirim jam kedatangan ke resepsionis paling lambat sehari sebelumnya.', 'Send your arrival time to reception at least one day ahead.'],
    ['Taksi atau ojek online', 'Online taxi or motorbike taxi', 'Bisa dipesan lewat aplikasi. Resepsionis bisa membantu menunjukkan titik jemput.', 'Book through an app. Reception can show you the pick-up point.'],
  ];
  const sama = (a, b) => a.trim().toLowerCase() === b.trim().toLowerCase();

  /* Hanya mengisi yang masih kosong atau belum ada. Mengembalikan jumlah contoh yang ditambahkan. */
  window.isiContoh = v => {
    let n = 0; const c = pasangan => { n++; return contoh(pasangan); };
    INFO.forEach(([id, en, iId, iEn], urut) => {
      let x = v.penting.find(p => sama(p.j.id, id));
      if (!x) { x = { j: teks(id, en), i: { id: '', en: '', otomatis: false } }; v.penting.splice(urut, 0, x); }
      if (!x.i.id.trim() && !x.i.en.trim()) x.i = c([iId, iEn]);
    });
    for (const [id, en, aId, aEn] of TANYA) if (!v.caraPakai.some(x => sama(x.q.id, id))) v.caraPakai.push({ q: teks(id, en), a: c([aId, aEn]), foto: '' });
    for (const [daftar, isi] of [[v.aturan, ATURAN], [v.minta, MINTA]]) for (const x of isi) if (!daftar.some(y => sama(y.id, x[0]))) daftar.push(c(x));
    /* Daftar berharga tidak dicampur: kalau sudah ada isinya, dibiarkan. */
    if (!v.menu.length) {
      v.menu = MENU.map(([k, isi]) => ({ kelompok: teks(...k), isi: isi.map(([id, en, iId, iEn]) => ({ n: teks(id, en), i: c([iId, iEn]), harga: '', foto: '' })) }));
      if (!v.menuInfo.id.trim() && !v.menuInfo.en.trim()) v.menuInfo = c(INFO_MENU);
    }
    if (!v.transportasi.length) v.transportasi = TRANSPORT.map(([id, en, iId, iEn]) => ({ n: teks(id, en), i: c([iId, iEn]), harga: '' }));
    return n;
  };
  window.masihContoh = x => !!x?.contoh && x.contoh === x.id;
  window.hitungContoh = x => !x || typeof x !== 'object' ? 0 : masihContoh(x) ? 1 : Object.values(x).reduce((a, y) => a + hitungContoh(y), 0);
})();
