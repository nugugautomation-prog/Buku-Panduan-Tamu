# Panduan Uji Windows — Tahap 6A

Untuk versi `v0.5.0`. Dijalankan di PC Windows Anda, sekitar 45 sampai 60 menit.

Ibarat mencoba oven baru sebelum menerima pesanan kue: yang dipanggang kue percobaan, bukan pesanan pelanggan.

## Sebelum mulai

- Semua uji memakai data karangan di `C:\HD-Uji`. **Jangan memakai data klien.**
- Tidak ada perintah yang menghapus berkas, mengunggah, atau mengubah setelan Windows.
- Jangan menaruh `HD-Uji` di OneDrive, Desktop, atau Dokumen. Penyimpanan otomatis bisa mengunci folder dan mengacaukan hasil.
- Kerjakan berurutan. Bila satu langkah FAIL, catat lalu lanjutkan, kecuali tertulis **BERHENTI**.
- Jangan memperbaiki kode sendiri supaya lulus. Kirimkan hasilnya apa adanya.

Yang diperlukan:

| Berkas | Isinya |
| --- | --- |
| `hospitality-digital-master.zip` | Proyek |
| `bahan-uji-windows.zip` | Enam bahan karangan dan satu alat uji |

Semua perintah diketik di **PowerShell**. Buka lewat menu Start, ketik `PowerShell`, lalu Enter. Tidak perlu "Run as administrator".

## Langkah 1. Node.js

**Perintah**

```powershell
node -v
[Environment]::OSVersion.Version.ToString()
```

**Hasil yang diharapkan:** baris pertama `v22` atau `v24`, diikuti angka lain.

**Bukti:** foto layar.

**PASS:** versi 22 atau lebih baru. **FAIL:** lebih lama, atau muncul "not recognized".

**Bila gagal:** pasang versi LTS dari `https://nodejs.org`, tutup PowerShell, buka lagi, lalu ulangi.

## Langkah 2. Menyiapkan proyek dan mulai mencatat

1. Klik kanan `bahan-uji-windows.zip`, pilih **Extract All**, lalu ganti tujuannya menjadi `C:\`. Hasilnya folder `C:\HD-Uji`.
2. Lakukan hal yang sama untuk `hospitality-digital-master.zip`, dengan tujuan `C:\HD-Uji`. Hasilnya `C:\HD-Uji\hospitality-digital`.

Windows biasanya menambahkan nama zip di belakang tujuan. Hapus tambahan itu supaya foldernya tidak dobel. Bila ditanya izin untuk menulis ke `C:\`, pilih Continue.

**Perintah**

```powershell
cd C:\HD-Uji\hospitality-digital
[Console]::OutputEncoding = [Text.Encoding]::UTF8
Start-Transcript -Path ..\bukti\catatan-uji.txt
Get-Content versi.json
Get-ChildItem template,skrip,alat-internal -Recurse -File | Get-FileHash | Select-Object Hash,Path | Export-Csv ..\bukti\sidik-awal.csv -NoTypeInformation
(Import-Csv ..\bukti\sidik-awal.csv).Count
```

**Hasil yang diharapkan:** template `0.5.0`, generator `1.0.0`, lalu angka `26`.

**Bukti:** `sidik-awal.csv`. Mulai sekarang semua yang tampil juga tersimpan di `catatan-uji.txt`.

**PASS:** versi benar dan jumlahnya 26. **FAIL:** selain itu.

**Bila gagal:** biasanya foldernya dobel, misalnya `hospitality-digital\hospitality-digital`. Pindah ke folder yang berisi `versi.json`. Bila versinya berbeda, **BERHENTI**.

Bila PowerShell tertutup di tengah jalan, ulangi tiga baris pertama dengan nama catatan lain, misalnya `catatan-uji-2.txt`. **Jangan membuat ulang `sidik-awal.csv`.**

## Langkah 3. Semua tes otomatis

Perlu Python 3.11 atau lebih baru dan Google Chrome. Bila Python tidak ada, lewati langkah ini dan tulis TIDAK DIUJI. Langkah lain tetap bisa dikerjakan.

**Perintah**

```powershell
py -3 --version
py -3 -m pip install playwright pillow opencv-python
$env:PYTHONUTF8 = "1"
foreach ($t in "baseline","paket","tema","data","simpan","generator","instalasi") { Write-Host "== $t"; py -3 skrip\tes\$t.py | Tee-Object ..\bukti\tes-$t.txt | Select-String "GAGAL|Jumlah" | ForEach-Object Line }
```

Sekitar 10 sampai 15 menit. Jendela Chrome tidak akan muncul.

**Hasil yang diharapkan di v0.5.0:**

| Tes | Jumlah | Lulus | Gagal | Dilewati |
| --- | --- | --- | --- | --- |
| baseline | 49 | 49 | 0 | 0 |
| paket | 38 | 38 | 0 | 0 |
| tema | 49 | 48 | 0 | 1 |
| data | 105 | 105 | 0 | 0 |
| simpan | 68 | 68 | 0 | 0 |
| generator | 213 | 200 | **4** | 9 |
| instalasi | 42 | 41 | 0 | 1 |

**Empat kegagalan di `generator` sudah diperkirakan** (T36). Semuanya bernama "nomor produk lain tidak ada", dengan tulisan `KeyError 'web/villa.js'`. Yang salah tesnya, bukan generatornya.

Dua tes juga kadang gagal karena waktu, bukan karena aplikasinya: "Data browser dipindah ke akun" (T38) dan "Tidak memuat nomor telepon" (T39). Bila muncul, jalankan tes itu sekali lagi dan simpan kedua hasilnya.

**Bukti:** tujuh berkas `tes-….txt`.

**PASS:** sama dengan tabel. **FAIL:** ada GAGAL lain, atau tes berhenti dengan `Traceback`.

**Bila gagal:** jangan diulang-ulang sampai lulus. Simpan hasil pertama. Bila perintah `py` tidak dikenal, ganti `py -3` dengan `python`.

## Langkah 4. Pemeriksa data

**Perintah**

```powershell
node skrip\cek-data\cek-klien.mjs ..\bahan\1-website --bahan | Select-String "\*\*.*(ERROR|WARNING)" | ForEach-Object Line
"Kode: $LASTEXITCODE"
node skrip\cek-data\cek-klien.mjs ..\bahan\6-salah-tulis --bahan | Select-String "villa.js baris" | ForEach-Object Line
"Kode: $LASTEXITCODE"
node skrip\cek-data\cek-klien.mjs template | Select-String "BELUM BOLEH TAYANG" | ForEach-Object Line
"Kode: $LASTEXITCODE"
```

**Hasil yang diharapkan:**

1. "Tidak ada ERROR", lalu `Kode: 0`.
2. Menyebut `villa.js baris` dan angkanya, lalu `Kode: 1`.
3. "BELUM BOLEH TAYANG", lalu `Kode: 1`.

**Bukti:** sudah ada di `catatan-uji.txt`.

**PASS:** ketiganya sesuai. **FAIL:** ada yang berbeda.

**Bila gagal:** foto layarnya, lalu lanjutkan.

## Langkah 5. Instalasi website_only

**Perintah**

```powershell
node skrip\buat-klien\buat-klien.mjs ..\bahan\1-website --paket website_only --tujuan ..\hasil --folder klien-web
"Kode: $LASTEXITCODE"
Get-ChildItem ..\hasil\klien-web -Recurse -File -Name
```

**Hasil yang diharapkan:** "BERHASIL", `Kode: 0`, dan 13 berkas: `catatan-alat.json`, `laporan-qc.md`, `manifest.json`, `web\index.html`, `web\villa.js`, 6 foto, dan 2 ikon.

**Bukti:** `catatan-uji.txt`.

**PASS:** berhasil dan jumlah berkasnya benar. **FAIL:** "TIDAK JADI", atau berkas kurang.

**Bila gagal:** baca bagian "Bila muncul EPERM, EACCES, atau EBUSY" di bawah.

## Langkah 6. Instalasi guest_directory_only

**Perintah**

```powershell
node skrip\buat-klien\buat-klien.mjs ..\bahan\2-panduan --paket guest_directory_only --tujuan ..\hasil --folder klien-panduan
"Kode: $LASTEXITCODE"
Select-String -Path ..\hasil\klien-panduan\web\villa.js -Pattern "Webk","kamar","galeri" | Measure-Object | Select-Object -ExpandProperty Count
```

**Hasil yang diharapkan:** "BERHASIL", `Kode: 0`, lalu angka `0`. Artinya tidak ada data web yang ikut.

**Bukti:** `catatan-uji.txt`.

**PASS:** berhasil dan angkanya 0. **FAIL:** angkanya lebih dari 0.

**Bila gagal:** bila angkanya lebih dari 0, **BERHENTI** dan kirimkan `villa.js` itu. Artinya data yang tidak dibeli ikut terbawa.

## Langkah 7. Instalasi complete, dengan pertanyaan

**Perintah**

```powershell
node skrip\buat-klien\buat-klien.mjs
```

Jawab satu per satu:

| Pertanyaan | Jawaban |
| --- | --- |
| Folder bahan klien | Seret folder `C:\HD-Uji\bahan\3-lengkap` dari Explorer ke jendela PowerShell, lalu Enter |
| Paket yang dibeli | `3` |
| Tempat menyimpan hasil | `C:\HD-Uji\hasil` |

**Hasil yang diharapkan:** "BERHASIL" dan folder `klien-losmen-beringin-uji`.

**Bukti:** foto layar pertanyaan dan jawabannya. Jawaban yang diketik kadang tidak ikut tercatat.

**PASS:** foldernya jadi. **FAIL:** folder yang diseret ditolak, atau pertanyaannya tidak merespons.

**Bila gagal:** ketik alamatnya tanpa menyeret. Bila cara itu berhasil, tulis "seret gagal, ketik berhasil".

## Langkah 8. Nama folder dan karakter khusus

**Perintah**

```powershell
node skrip\buat-klien\buat-klien.mjs "..\bahan\4 nama khusus & spasi" --paket complete --tujuan ..\hasil
"Kode: $LASTEXITCODE"
foreach ($n in "CON","PRN","aux","nul","com1","lpt1","klien uji","klien.","a\b") { node skrip\buat-klien\buat-klien.mjs ..\bahan\1-website --paket website_only --tujuan ..\hasil --folder $n 2>&1 | Out-Null; "$n -> $LASTEXITCODE" }
Get-ChildItem ..\hasil -Name
```

**Hasil yang diharapkan:** yang pertama "BERHASIL" dengan folder `klien-vila-elan-rasa-laut`. Kesembilan nama berikutnya berakhir `-> 2`, artinya ditolak.

**Bukti:** `catatan-uji.txt`.

**PASS:** satu berhasil, sembilan ditolak, dan `hasil` hanya berisi empat folder. **FAIL:** ada nama yang diterima, atau ada folder tambahan.

**Bila gagal:** tulis nama mana yang diterima.

Lalu coba menghentikan proses:

```powershell
node skrip\buat-klien\buat-klien.mjs
```

Tekan **Ctrl+C** saat ditanya folder bahan. **PASS:** muncul "Dibatalkan" atau kembali ke baris perintah, dan tidak ada folder baru di `hasil`.

## Langkah 9. Folder tujuan sudah ada

**Perintah**

```powershell
$a = Get-FileHash ..\hasil\klien-web\manifest.json
node skrip\buat-klien\buat-klien.mjs ..\bahan\1-website --paket website_only --tujuan ..\hasil --folder klien-web
"Kode: $LASTEXITCODE"
New-Item -ItemType Directory ..\hasil\KLIEN-KOSONG | Out-Null
node skrip\buat-klien\buat-klien.mjs ..\bahan\1-website --paket website_only --tujuan ..\hasil --folder klien-kosong
"Kode: $LASTEXITCODE"
"Tidak berubah: " + ($a.Hash -eq (Get-FileHash ..\hasil\klien-web\manifest.json).Hash)
```

**Hasil yang diharapkan:** dua kali "sudah ada dan tidak disentuh" dengan `Kode: 1`, lalu `Tidak berubah: True`.

**Bukti:** `catatan-uji.txt`.

**PASS:** ketiganya sesuai. **FAIL:** ada yang "BERHASIL", atau `False`.

**Bila gagal:** **BERHENTI.** Ini berarti folder lama bisa tertimpa. Jangan memakai generator untuk klien.

## Langkah 10. Pemindahan gagal dan pemulihannya

### 10a. Kegagalan tiruan

**Perintah**

```powershell
foreach ($i in 1..4) { $env:LANGKAH = $i; node --import ./../alat-uji/gagal-pindah.mjs skrip\buat-klien\buat-klien.mjs ..\bahan\1-website --paket website_only --tujuan ..\hasil --folder klien-gagal 2>&1 | Select-String "TIDAK JADI|belum terhapus" | ForEach-Object Line; "Langkah $i -> $LASTEXITCODE, tersisa: " + (Get-ChildItem ..\hasil -Force | Where-Object { $_.Name -like "*gagal*" }).Count }
Remove-Item Env:LANGKAH
```

`Remove-Item Env:LANGKAH` hanya membersihkan catatan sementara di PowerShell, bukan berkas.

**Hasil yang diharapkan:** empat kali "TIDAK JADI", `-> 1`, dan `tersisa: 0`.

**PASS:** semuanya sesuai. **FAIL:** ada yang tersisa, atau muncul "BERHASIL".

### 10b. Kegagalan sungguhan

Buka `C:\HD-Uji\hasil` di Explorer dan biarkan terbuka. Antivirus dibiarkan menyala seperti biasa.

**Perintah**

```powershell
foreach ($i in 1..20) { node skrip\buat-klien\buat-klien.mjs ..\bahan\3-lengkap --paket complete --tujuan ..\hasil --folder "klien-ulang-$i" 2>&1 | Out-File -Append ..\bukti\ulang.txt -Encoding utf8; "$i -> $LASTEXITCODE" }
Select-String -Path ..\bukti\ulang.txt -Pattern "EPERM|EACCES|EBUSY|belum terhapus"
(Get-ChildItem ..\hasil -Force | Where-Object { $_.Name -like ".sementara*" }).Count
```

**Hasil yang diharapkan:** dua puluh kali `-> 0`, tidak ada EPERM, dan angka `0`.

**Bukti:** `ulang.txt`.

**PASS:** 20 dari 20 berhasil. **PASS DENGAN CATATAN:** ada yang gagal karena EPERM atau EBUSY, tetapi tidak ada sisa. Itu membuktikan T34. **FAIL:** ada sisa folder, atau folder jadi tanpa `manifest.json`.

**Bila gagal:** tulis berapa kali gagal. Jangan menghapus sisanya sebelum difoto.

## Langkah 11. Memeriksa hasil dan laporan QC

**Perintah**

```powershell
node skrip\buat-klien\qc-hasil.mjs ..\hasil\klien-web --bahan ..\bahan\1-website | Out-File ..\bukti\qc-web.txt -Encoding utf8
"web: $LASTEXITCODE"
node skrip\buat-klien\qc-hasil.mjs ..\hasil\klien-panduan --bahan ..\bahan\2-panduan | Out-File ..\bukti\qc-panduan.txt -Encoding utf8
"panduan: $LASTEXITCODE"
node skrip\buat-klien\qc-hasil.mjs ..\hasil\klien-losmen-beringin-uji --bahan ..\bahan\3-lengkap | Out-File ..\bukti\qc-lengkap.txt -Encoding utf8
"lengkap: $LASTEXITCODE"
foreach ($q in "web","panduan","lengkap") { "$q lolos: " + (Select-String -Path ..\bukti\qc-$q.txt -Pattern "\| Lolos \|").Count }
```

Lalu dengan mouse:

1. Klik dua kali `web\index.html` di ketiga folder. Foto, menu, dan ganti bahasa harus berjalan.
2. Di `klien-web`, tidak boleh ada menu Panduan Tamu.
3. Klik kanan satu foto di `klien-web\web\assets\foto`, pilih **Properties**, lalu tab **Details**. Tidak boleh ada bagian **GPS**. Bandingkan dengan foto yang sama di `bahan\1-website\assets\foto`, yang punya bagian GPS.
4. Salin folder `klien-web` ke tempat lain, misalnya flashdisk, lalu buka dari sana. Harus tetap berjalan.

**Hasil yang diharapkan:** tiga kali `0`, dan tiga kali `lolos: 16`.

**Bukti:** tiga berkas `qc-….txt`, foto layar ketiga halaman, dan foto layar tab Details.

**PASS:** semuanya sesuai. **FAIL:** ada yang tidak lolos, foto tidak tampil, atau GPS masih ada.

**Bila gagal:** bila GPS masih ada, **BERHENTI**.

## Langkah 12. Template tidak berubah

**Perintah**

```powershell
Get-ChildItem template,skrip,alat-internal -Recurse -File | Where-Object { $_.FullName -notlike "*__pycache__*" } | Get-FileHash | Select-Object Hash,Path | Export-Csv ..\bukti\sidik-akhir.csv -NoTypeInformation
"Berbeda: " + @(Compare-Object (Import-Csv ..\bukti\sidik-awal.csv) (Import-Csv ..\bukti\sidik-akhir.csv) -Property Hash,Path).Count
Stop-Transcript
```

**Hasil yang diharapkan:** `Berbeda: 0`.

**Bukti:** `sidik-akhir.csv`.

**PASS:** 0. **FAIL:** lebih dari 0.

**Bila gagal:** **BERHENTI** dan kirimkan kedua berkas sidik. Jangan memperbaiki template sendiri.

## Bila muncul EPERM, EACCES, atau EBUSY

Artinya Windows sedang memegang foldernya, seperti pintu yang masih dipegang orang lain.

1. Baca pesannya. Bila tidak ada tulisan "belum terhapus", tidak ada sisa dan aman diulang.
2. Pastikan `HD-Uji` tidak berada di OneDrive.
3. Ulangi sekali. Catat apakah yang kedua berhasil.
4. Bila selalu gagal, Windows mungkin melarang Node menulis di folder itu. Buka **Windows Security**, lalu **Protection history**, dan foto layar isinya. **Jangan mematikan antivirus.**

## Yang dikirim kembali

1. Klik kanan `C:\HD-Uji\bukti`, lalu **Compress to ZIP file** atau **Send to > Compressed folder**.
2. Kirim zip itu, foto layarnya, dan tabel ini:

| Langkah | PASS, FAIL, atau TIDAK DIUJI | Catatan |
| --- | --- | --- |
| 1. Node.js | | |
| 2. Persiapan | | |
| 3. Tes otomatis | | |
| 4. Pemeriksa | | |
| 5. website_only | | |
| 6. guest_directory_only | | |
| 7. complete | | |
| 8. Nama dan Ctrl+C | | |
| 9. Folder sudah ada | | |
| 10a. Gagal tiruan | | |
| 10b. Dua puluh kali | berapa berhasil: | |
| 11. Hasil dan QC | | |
| 12. Template | | |

`catatan-uji.txt` memuat nama pengguna dan nama PC Anda. Isinya tidak rahasia, tetapi baca dulu bila ingin membagikannya ke orang lain.

Jangan menghapus `C:\HD-Uji` sebelum hasilnya selesai diperiksa.
