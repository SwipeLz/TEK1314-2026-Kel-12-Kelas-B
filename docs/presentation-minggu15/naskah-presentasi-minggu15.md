# Naskah Presentasi Akhir PBL Fase 3 (Minggu 15)

Dokumen ini adalah naskah lisan per slide untuk presentasi evaluasi akhir.
Naskah diselaraskan dengan `slides.pdf` hasil render ulang pada verifikasi ulang
(8 halaman, memuat uji live 14.22-14.30 WIB). **Presentasi belum
dilaksanakan**; durasi 8-10 menit adalah target internal kelompok, bukan
ketentuan resmi.

---

## 1. Pembagian Peran dan Waktu

| Slide | Pembicara | Estimasi |
| :---: | --- | :---: |
| 1-2 | Thevan Erlangga (Lead) | 2,5 menit |
| 3-4 | Muhamad Akhdan Ramadhan (Red Team) | 2,5 menit |
| 5-7 | Fachri Abyasa Tarid (Blue Team) | 3,5 menit |
| 8 | Thevan Erlangga | 1,5 menit |

Total sekitar 10 menit, ditambah tanya jawab.

---

## 2. Naskah per Slide

### Slide 1 - Judul dan Fokus

> "Selamat pagi. Kami Kelompok 12 Kelas B, Skenario 10: IoT Protocol Guardian.
> Saya Thevan, bersama Akhdan dari Red Team dan Fachri dari Blue Team.
>
> Presentasi ini merangkum Fase 3 pada replika COSTMOSYS di lab terisolasi.
> Ada tiga hal yang ingin kami sampaikan dengan jelas. Pertama, insiden yang
> kami tangani adalah drill 20 Oktober 2026 pada replika, bukan sistem mitra.
> kedua, setiap klaim kami tunjukkan artefaknya. Ketiga, kami memisahkan yang
> sudah terlaksana dari yang masih usulan atau belum ada. Verifikasi live 12
> November 2026 kami sebut sebagai bukti tambahan, bukan pengganti bukti
> insiden 20 Oktober."

### Slide 2 - Arsitektur dan Lingkungan

> "COSTMOSYS memantau suhu dan kelembapan kandang, lalu menyalakan sprinkler
> bila indeks THI melewati ambang. Di lab, backend direplikasi dengan
> `app.py` sebagai REST API di loopback 9000 di belakang Nginx port 80, dan
> `broker.py` sebagai broker MQTT karena Mosquitto tidak tersedia offline.
>
> Ada tiga VM: Target di `192.168.12.5` berbasis Arch Linux, penyerang di
> `192.168.12.100` memakai Cisco CyberOps LabVM Ubuntu 22.04, dan Security
> Onion di `192.168.12.200`. Seluruhnya host-only, tanpa internet.
>
> Satu catatan jujur: pada pengujian ulang pagi hari alamat attacker sempat menjadi
> `192.168.12.3`. Penyebabnya `/etc/rc.local` menulis Netplan DHCP setiap boot.
> Sudah kami perbaiki menjadi statis `.100` dan diuji bertahan setelah reboot."

### Slide 3 - Vektor Serangan

> "Akar masalahnya satu token statis untuk semua operasi. Token itu bocor, dan
> karena tidak ada pemisahan peran, token sensor bisa dipakai mengontrol
> aktuator.
>
> Dua request berhasil. Telemetri 41 derajat dan 90 persen dijawab `200 OK`,
> lalu perintah `manualSsr: on` dengan `updatedBy: attacker` juga dijawab
> `200 OK`. Dua percobaan publish MQTT tanpa kredensial justru ditolak
> `CONNACK 5`. Bukti paketnya ada di paket nomor 4 dan 14. Uji live pada verifikasi ulang
> memakai token bocor yang sama: telemetri dan kontrol ditolak `HTTP 401`."

### Slide 4 - Dampak dan Bukti

> "Dampak yang paling serius bukan angka 41 derajat, karena telemetri palsu
> tertimpa simulator dalam sekitar dua detik. Yang bertahan adalah perintah
> kontrol, karena simulator tidak pernah menulis blok `control`.
>
> Bukti utama kami adalah PCAP target: 20 paket, 2.722 byte, dengan hash
> SHA-256 yang saya tampilkan. Rekaman dari sisi penyerang kosong, hanya 24
> byte, dan kami sebutkan apa adanya. Log aplikasi mencatat `127.0.0.1` karena
> proxy, jadi alamat penyerang hanya terbukti dari PCAP.
>
> Tangkapan layar `01`, `04` sampai `07` tidak kami pakai karena tidak cocok
> dengan keluaran perintah. Lima tangkapan baru `11` sampai `15` dari 12
> November sudah diperiksa pikselnya dan tidak memuat token."

### Slide 5 - Deteksi dan Empat Waktu

> "Di sini saya perlu memisahkan empat waktu yang mudah tercampur. Drill 20
> Oktober tidak menghasilkan alert pada jendela 17:14-17:17. Sguil memang
> mencatat event lain pada 20 Oktober sampai 15:53, tetapi tidak ada yang cocok
> dengan trafik drill. Deteksi datang dari `state.json`: record `control`
> memuat `updatedBy: attacker` pada 17:15:42.
>
> Tangkapan Sguil yang kami punya berasal dari 26 Oktober pukul 17:40, dengan
> alert 5.6125 dan 5.6127. Itu verifikasi bahwa zona waktu WIB dan sensor
> berjalan, bukan alert insiden 20 Oktober. Endpoint dan tokennya pun berbeda.
>
> Pada pengujian ulang pukul 11:07 dan 11:09 kami menguji ulang pola yang sama dan
> sensor aktif: Sguil mencatat alert 6352 dan 6356. Lalu pada 14:22 sampai
> 14:25, uji live menghasilkan enam alert, CID 6600 sampai 6613, semuanya dari
> `192.168.12.100` ke `.5`. Artinya sensor mendeteksi pola tersebut ketika
> hidup; yang tidak pernah ada tetap alert untuk jendela drill 20 Oktober.
>
> PCAP sendiri bertanda 17:16:59, sementara state tercatat 17:15:42. Selisih
> ini kami catat sebagai batasan; dugaan kami jam antar-VM tidak tersinkron,
> tetapi belum kami uji."

### Slide 6 - Yang Terlaksana dan Yang Kini Diterapkan

> "Saat insiden, kami memblokir IP penyerang di iptables, mencabut token,
> menerbitkan token baru, mengunci izin berkas kredensial ke 600,
> mempersistensikan aturan firewall, dan memulihkan `state.json` dari
> cadangan. Verifikasinya: token lama 401, port API ditolak, MQTT CONNACK 5,
> dan dashboard tetap 200. Pada verifikasi ulang kami menguji penahanan langsung:
> blokir sementara `.100` membuat HTTP `000` dan ping 100% loss, akses admin
> dari host tetap jalan, lalu aturan dihapus dan `200` kembali.
>
> Empat perbaikan struktural yang semula hanya usulan kini sudah diterapkan
> dan diuji pada pengujian ulang pukul 17.12 sampai 17.30. Token dipisah menjadi
> token sensor dan token operator: token sensor ke endpoint kontrol dijawab
> 403, token operator ke telemetri juga 403, dan tanpa token 401, sementara
> jalur yang sah tetap 200. Aplikasi sekarang membaca `X-Real-IP`, sehingga
> log mencatat `192.168.12.100` dan `192.168.12.1`, bukan lagi `127.0.0.1`.
> Lonjakan plus 12 derajat dalam 33 milidetik ditolak 400 dan dicatat. Nginx
> memakai `limit_req` 180 permintaan per menit dengan burst 60: dari 120
> permintaan berturut-turut, 58 dijawab 429. Deteksi juga diperkuat dengan dua
> aturan IDS yang tidak bergantung isi payload: 14 alert tercatat, termasuk
> payload yang sama sekali tidak memuat `validMask` atau `t1`.
>
> Klaim penghapusan backdoor di `index.html` tetap kami cabut karena tidak ada
> buktinya."

### Slide 7 - Pemulihan dan Batasan

> "Setelah restore, `updatedBy: attacker` hilang dan telemetri kembali sekitar
> 28 derajat. Dashboard dijawab 200. Arsip `state-20261020-061320.tar.gz` ada di
> direktori cadangan, tetapi arsip yang dipakai saat restore tidak tercatat,
> jadi klaim hash identik dengan kondisi sebelum serangan tidak kami pakai.
> Prosedur restore berchecksum dan pemindahan arsip ke `/var/lib/smartcow/backup`
> diverifikasi pada verifikasi ulang; buktinya ada di `docs/blueteam/evidence/verifikasi-ulang/`.
>
> Uji restore pada verifikasi ulang memakai cadangan 11:15: hash blok `control` aktif
> sama dengan cadangan, `739eedf3` sampai `f58b55`, dan `updatedBy` kembali
> `admin_kel12`. Hash berkas utuh berubah karena simulator menulis telemetri
> tiap dua detik; karena itu kami membandingkan blok, bukan berkas utuh.
>
> Batasan yang kami akui: sensor mati saat drill, PCAP penyerang kosong,
> selisih jam belum diuji, dan tangkapan `01`, `04` sampai `07` tidak
> terverifikasi sehingga tidak kami pakai."

### Slide 8 - Kesimpulan

> "Yang terbukti: satu token bocor memberi dampak ganda, deteksi masih mungkin
> tanpa IDS lewat anomali data, dan containment berhasil menghentikan
> pengulangan. Uji live pada verifikasi ulang memperkuat itu: `401`, `400`, `200`,
> `CONNACK 5`, enam alert `6600` sampai `6613`, blokir sementara dengan
> rollback, dan restore dengan hash blok kontrol yang cocok.
>
> Video demo live dan push repositori sudah selesai; tautan video tersedia di
> `docs/video-demo/video_demo.md`. Yang masih terbuka sebagai rekomendasi
> lanjutan adalah rotasi token berkala, pemisahan lokasi penyimpanan rahasia,
> serta pemindahan secret dari firmware ke backend dan enkripsi TLS pada sistem
> mitra asli. Aturan IDS baru juga masih memicu alert untuk penulisan sah dari
> jaringan lab, dan bergantung pada `http_inspect`. Kami memilih menyampaikan
> status ini apa adanya daripada mengklaim yang belum dikerjakan."

---

## 3. Antisipasi Pertanyaan

**Mengapa tidak ada alert Sguil untuk 20 Oktober?**
Tidak ada alert untuk jendela 17:14-17:17. Sguil mencatat event lain pada 20
Oktober sampai 15:53, tetapi tidak ada yang cocok dengan trafik drill. Kami
tidak mengarang alert. Deteksi memakai anomali `state.json`. Tangkapan Sguil
26 Oktober dipakai sebagai verifikasi zona waktu, dan pengujian ulang pukul 11.07 WIB
2026 (alert 6352/6356) membuktikan sensor mendeteksi pola tersebut saat aktif.

**Mengapa ada 403 di dokumen lama?**
Itu klaim yang tidak punya bukti uji pada 20 Oktober: pemisahan token belum
diterapkan, jadi kode tidak pernah mengembalikan 403. Klaim lama dicabut, lalu
diterbitkan ulang setelah pemisahan token benar-benar diterapkan dan diuji pada
pengujian ulang pukul 17.20-17.24 WIB. Buktinya log
`docs/blueteam/evidence/remediasi/03` dan `04`.

**Apakah kontrol baru langsung aman?**
Tidak otomatis. Saat access log Nginx pertama kali diaktifkan, URL yang
tercatat memuat token di query string. Kami menemukannya pada pengujian yang
sama, mengubah format log menjadi `$request_method $uri`, memotong log yang
terlanjur memuat token, dan menguji ulang sampai `grep -c "auth="` bernilai nol.

**Kenapa rule IDS baru bisa memicu alert untuk trafik sah?**
Karena aturannya sengaja tidak melihat isi payload, hanya metode dan path.
Konsekuensinya penulisan sah dari jaringan lab juga tertangkap. Untuk produksi
aturan itu perlu pengecualian per host atau `threshold`; di lab, sensitivitas
lebih penting daripada ketenangan alert.

**Mengapa token ada di PCAP?**
Token dikirim di query string. PCAP asli disimpan lokal, dan salinan yang
diunggah sudah diganti placeholder dengan panjang sama serta checksum TCP
dihitung ulang.

**Apa bukti bahwa containment berhasil?**
Dua lapis. Artefak 20 Oktober (`04-verification-output.txt`): token lama 401,
port API ditolak, MQTT CONNACK 5, dashboard 200. Uji live pada verifikasi ulang
(`21-kontainmen.log`, tangkapan `15`): blokir sementara `.100` membuat
HTTP `000` dan ping 100% loss, akses admin tetap, lalu rollback mengembalikan
`200`.

**Mengapa langkah 5 `restore-state.sh` menjawab 401?**
Langkah itu sengaja membaca endpoint kontrol tanpa token untuk menunjukkan
bahwa kontrol memang butuh otorisasi. Keberhasilan restore dibuktikan oleh
hash berkas dan isi blok `control` yang identik dengan cadangan, bukan oleh
langkah tersebut.

**Bagaimana tangkapan 11-15 diverifikasi?**
Semuanya konsol asli dengan jam dan hostname terlihat, dicocokkan dengan log
`18`-`22`. Pikselnya diperiksa: tidak ada token, kata sandi, atau metadata teks
pada PNG. Hash kelima berkas ada di manifest dan identik dengan salinan mentah
lokal. Tangkapan `13` tidak menampilkan baris `400` karena tergeser, jadi angka
itu dirujuk dari log, bukan dari gambar.

**Apa yang akan dilakukan dengan waktu tambahan?**
Merotasi token secara berkala, memisahkan berkas rahasia per peran, memindahkan
token dari query string ke header, menambahkan pengecualian host pada aturan
IDS, lalu merekam demo dan melakukan presentasi formal.
