# Naskah Presentasi Akhir PBL Fase 3 (Minggu 15)

Naskah lisan per slide untuk `slides.pdf` (13 slide). Durasi sekitar 10 menit
ditambah tanya jawab; angka ini target kelompok, bukan ketentuan resmi.

## 1. Pembagian Peran dan Waktu

| Slide | Pembicara | Estimasi |
| :---: | --- | :---: |
| 1-3 | Thevan Erlangga (Lead) | 2 menit |
| 4-7 | Muhamad Akhdan Ramadhan (Red Team) | 3 menit |
| 8-10 | Fachri Abyasa Tarid (Blue Team) | 3 menit |
| 11-13 | Thevan Erlangga | 2 menit |

## 2. Naskah per Slide

### Slide 1 - Judul

> "Assalamu'alaikum warahmatullahi wabarakatuh. Kami Kelompok 12 Kelas B,
> Skenario 10: IoT Protocol Guardian. Saya Thevan sebagai lead, bersama Akhdan
> dari Red Team dan Fachri dari Blue Team. Kami menguji keamanan replika
> COSTMOSYS, sistem pemantau stres sapi yang mengendalikan sprinkler kandang."

### Slide 2 - Perjalanan Fase 1 sampai Fase 3

> "Di Fase 1 kami membangun lab tiga VM di jaringan host-only dan memastikan
> Security Onion bisa mencatat alert. Di Fase 2 kami mereplikasi backend
> COSTMOSYS, menerapkan sepuluh kontrol hardening, lalu menjalankan empat
> skenario serangan lewat purple team loop. Di Fase 3 kami menangani drill
> insiden 20 Oktober: token API bocor dipakai untuk memalsukan data dan
> menyalakan sprinkler. Insiden itu kami analisis dengan PCAP, kami tahan,
> lalu celahnya kami tutup di replika."

### Slide 3 - Arsitektur Replika dan Lab

> "Sistem aslinya memakai ESP32, sepuluh sensor, dan Firebase. Lab kami tidak
> punya internet, jadi Firebase Emulator dan Mosquitto tidak bisa dipasang.
> Sebagai gantinya kami menulis REST API, broker MQTT, dan simulator sensor
> dengan Python, lalu menaruhnya di belakang Nginx. Target ada di `.5`,
> penyerang di `.100`, dan Security Onion di `.200`. Semua datanya dummy."

### Slide 4 - Hasil Sebelum dan Sesudah Hardening

> "Ini ringkasan empat skenario. RT-01: sebelum hardening port 22, 80, dan
> 1883 terbuka; sesudahnya tinggal 22 dan 80. RT-02: login SSH dengan kata
> sandi tadinya berhasil, sekarang ditolak karena hanya menerima kunci. RT-03:
> data palsu dan perintah sprinkler tadinya diterima, sekarang REST menolak
> dengan 401 atau 400, dan MQTT tanpa kredensial ditolak CONNACK 5. RT-04:
> pesan MQTT yang diputar ulang tadinya diterima, sekarang ditolak oleh
> anti-replay berbasis stempel waktu. Kolom terakhir menunjukkan alert yang
> muncul di Security Onion untuk tiap skenario."

### Slide 5 - Bukti RT-01 dan RT-02

> "Di kiri kondisi sebelum, di kanan sesudah. Pada nmap, status 1883 berubah
> dari open menjadi filtered. Header web yang tadinya `Server: nginx/1.18.0`
> kini hanya `Server: nginx`. Pada login SSH, `sec_admin` yang tadinya berhasil
> kini mendapat `Permission denied (publickey)`, dan dari delapan koneksi
> paralel sebagian diputus atau ditolak, sisanya tetap `Permission denied`."

### Slide 6 - Bukti RT-03 dan RT-04

> "Pada RT-03 lewat REST, request yang sama tadinya dijawab `ok: true`, sekarang
> ditolak karena token lama tidak berlaku. Lewat MQTT, publish ke topik kontrol
> tanpa kredensial tadinya diterima; sekarang ditolak `CONNACK 5`, begitu juga
> kredensial sensor lama yang bocor. Pada RT-04, kiriman kedua dengan byte yang
> sama tadinya diterima, sekarang broker menutup koneksi dengan `rc=4`."

### Slide 7 - Serangan dengan Token API yang Bocor

> "Masuk ke insiden. Insiden ini terjadi 20 Oktober pukul 17.14 sampai 17.17,
> sedangkan uji ulang dan video demo kami rekam 29 November setelah perbaikan
> selesai. Aplikasi memakai satu token untuk telemetri
> dan kontrol, dan token itu bocor. Dari `.100` kami mengirim telemetri palsu
> 41 derajat dan kelembapan 90 persen, lalu perintah `manualSsr: on`. Keduanya
> dijawab 200 OK. Publish MQTT tanpa kredensial ditolak. Dampak paling serius
> ada di sprinkler: perintahnya bertahan karena simulator tidak menimpa blok
> kontrol, sedangkan telemetri palsu tertimpa dalam sekitar dua detik."

### Slide 8 - Deteksi dan Forensik

> "Insiden ini ketahuan pada 20 Oktober, beberapa menit setelah serangan.
> Blue Team memeriksa `state.json` dan menemukan sprinkler dinyalakan oleh
> `updatedBy: attacker` pukul 17.15.42. Hari itu juga token lama dicabut,
> sehingga percobaan ulang penyerang pukul 17.17 ditolak 401. Setelah
> perbaikan, serangan yang sama kami uji ulang dan Sguil mengeluarkan alert,
> misalnya CID 6352 dan 6356. Dari PCAP 20 paket kami
> merekonstruksi dua request: paket 4 berisi telemetri palsu dan paket 14
> berisi perintah kontrol, keduanya dijawab 200. Log aplikasi hanya mencatat
> `127.0.0.1` karena request lewat Nginx, jadi IP penyerang kami ambil dari
> PCAP."

### Slide 9 - Menutup Celah yang Dipakai Penyerang

> "Penahanan dimulai dengan memblokir `.100` di iptables, mencabut token lama,
> dan mengunci izin berkas kredensial ke 600. Setelah itu kami menutup akar
> masalahnya. Token sensor dan operator dipisah, jadi token yang salah peran
> ditolak 403. Aplikasi membaca `X-Real-IP` supaya log mencatat IP asli.
> Lonjakan suhu yang tidak wajar ditolak 400, dan Nginx membatasi laju request:
> dari 120 request beruntun, 58 dibalas 429. Kami juga menambah rule Snort yang
> tidak bergantung isi payload."

### Slide 10 - Pemulihan dan Uji Ulang

> "`state.json` dipulihkan dari cadangan, dan hash blok kontrolnya sama dengan
> cadangan. Skrip backup sekarang memakai checksum dan manifest, dan arsipnya
> dipindah ke direktori milik root. Uji ulang menunjukkan token lama ditolak
> 401, MQTT tanpa kredensial ditolak, nilai di luar rentang 400, salah peran
> 403, banjir request 429, dan dari jaringan hanya port 22 dan 80 yang terbuka."

### Slide 11 - Kendala dan Solusi

> "Ada tiga kendala yang paling memakan waktu. Lab tidak punya internet,
> jadi backend harus kami tulis sendiri. IP attacker berubah setelah reboot
> karena `rc.local`, jadi kami pasang IP statis. Sguil awalnya kosong karena
> engine IDS belum aktif, jadi engine-nya kami nyalakan. Semuanya sudah kami
> perbaiki, dan buktinya ada di logbook."

### Slide 12 - Kesimpulan dan Rekomendasi

> "Kesimpulannya, satu token bocor cukup untuk memalsukan data sensor sekaligus
> mengendalikan sprinkler. Hardening menahan keempat skenario Red Team. Di
> samping IDS, integritas data dan log aplikasi juga perlu dipantau. Untuk
> sistem asli kami menyarankan secret dipindah dari firmware ke
> backend, TLS diaktifkan, token disimpan di secret store, dan rule IDS disetel
> agar penulisan sah tidak ikut memicu alert."

### Slide 13 - Penutup

> "Seluruh dokumen, bukti, dan kode ada di repositori kami. Terima kasih.
> Wassalamu'alaikum warahmatullahi wabarakatuh."

## 3. Antisipasi Pertanyaan

**Kenapa rule IDS baru bisa memicu alert untuk trafik sah?**
Aturannya hanya melihat metode dan path, bukan isi payload, sehingga penulisan
sah dari sensor juga tertangkap. Di produksi aturan ini perlu pengecualian per
host atau `threshold`.

**Mengapa token ada di PCAP?**
Token dikirim di query string. PCAP asli disimpan lokal; salinan di repositori
sudah diganti placeholder dengan panjang sama dan checksum TCP dihitung ulang.

**Apakah kontrol baru langsung aman?**
Tidak. Access log Nginx versi pertama ikut merekam token di URL. Formatnya
diubah ke `$request_method $uri`, log lama dipotong, lalu diuji ulang sampai
`grep -c "auth="` bernilai nol.

**Apa bukti containment berhasil?**
Token lama ditolak 401, MQTT tanpa kredensial ditolak CONNACK 5, dan blokir
sementara `.100` membuat HTTP `000` serta ping 100% loss, sementara akses admin
tetap berjalan. Setelah aturan dihapus, respons kembali 200 (`21-kontainmen.log`).

**Apa yang dikerjakan jika ada waktu tambahan?**
Rotasi token berkala, berkas rahasia terpisah per peran, token dipindah dari
query string ke header, dan pengecualian host pada rule IDS.
