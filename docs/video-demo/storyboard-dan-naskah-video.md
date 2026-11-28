# Storyboard dan Naskah Video Demonstrasi Proyek PBL Fase 3

Dokumen ini memuat panduan produksi video demonstrasi insiden dan respons
keamanan. **Status: belum direkam.** Tidak ada berkas video maupun tautan
hosting. Durasi target 7-9 menit adalah target internal kelompok; panduan resmi
hanya menyebut komponen "Presentasi & Video Demo (15%)".

---

## 1. Spesifikasi Rekaman

- **Judul**: Demonstrasi Respons Insiden dan Forensik Digital Sistem IoT COSTMOSYS
- **Kelompok**: 12 (Kelas B, TEK1314)
- **Narator**: Thevan Erlangga (Lead), Muhamad Akhdan Ramadhan (Red Team),
  Fachri Abyasa Tarid (Blue Team)
- **Format**: MP4, 1080p, 30 fps (target internal)
- **Aturan**: jangan menampilkan token atau kata sandi. Bukti yang memuat
  keduanya dipakai dalam bentuk salinan tersanitasi atau diblur saat editing.

---

## 2. Struktur dan Pembagian Waktu

| Segmen | Durasi | Topik | Penanggung jawab |
| --- | --- | --- | --- |
| I | 00:00-01:15 | Pengantar, arsitektur, baseline normal | Thevan |
| II | 01:15-03:00 | Injeksi telemetri dan override kontrol | Akhdan |
| III | 03:00-05:00 | Deteksi dan akuisisi forensik | Fachri |
| IV | 05:00-06:45 | Containment, rotasi token, pemulihan | Fachri |
| V | 06:45-08:00 | Evaluasi, batasan, penutup | Thevan |

---

## 3. Storyboard dan Naskah

### Segmen I: Pengantar dan Status Normal (00:00-01:15)

- **Visual**: diagram topologi tiga VM; terminal Target Node.
- **Naskah (Thevan)**:
  > "Demonstrasi PBL Keamanan Siber Kelompok 12, Skenario 10: IoT Protocol
  > Guardian. Lab terisolasi `192.168.12.0/24` dengan tiga VM: Target Node
  > `192.168.12.5`, Attacker `192.168.12.100`, dan Security Onion
  > `192.168.12.200`. Seluruh data adalah data dummy replika; sistem mitra
  > tidak disentuh."

### Segmen II: Simulasi Serangan (01:15-03:00)

- **Visual**: terminal Attacker; dua request `curl` dan dua percobaan MQTT.
- **Naskah (Akhdan)**:
  > "Token API statis dipakai dari mesin penyerang. Request pertama menulis
  > telemetri 41 °C dan 90% dan dijawab `200 OK`. Request kedua menulis
  > `manualSsr: on` dengan `updatedBy: attacker` dan juga dijawab `200 OK`.
  > Dua percobaan publish MQTT tanpa kredensial ditolak `CONNACK 5`."
- **Catatan editing**: nilai token diblur sepanjang rekaman.

### Segmen III: Deteksi dan Akuisisi Forensik (03:00-05:00)

- **Visual**: `state.json`, log aplikasi, Wireshark membuka PCAP.
- **Naskah (Fachri)**:
  > "Deteksi berasal dari isi `state.json`: record `control` memuat
  > `updatedBy: attacker`. Tidak ada alert Security Onion pada jendela drill
  > 17:14-17:17; Sguil hanya mencatat event lain sampai 15:53 pada 20 Oktober.
  > Rekaman target berisi
  > 20 paket: paket #4 membawa telemetri, paket #14 membawa perintah kontrol.
  > Tangkapan Sguil yang kami punya berasal dari 26 Oktober dan berfungsi
  > sebagai verifikasi zona waktu WIB, bukan sebagai alert insiden ini."

### Segmen IV: Containment, Rotasi, Pemulihan (05:00-06:45)

- **Visual**: `iptables -S INPUT`, rotasi token, restore `state.json`.
- **Naskah (Fachri)**:
  > "Containment: IP penyerang diblokir di iptables, token lama dicabut dan
  > diganti, izin berkas kredensial dikunci `600`. `state.json` dipulihkan
  > dari cadangan, sehingga `updatedBy: attacker` hilang dan telemetri kembali
  > sekitar 28 °C. Verifikasi: token lama `401`, port API ditolak, MQTT
  > `CONNACK 5`, dashboard `200`.
  >
  > Pemisahan token sensor/pengelola, pencatatan IP asli di aplikasi,
  > validasi laju, dan `limit_req` semula hanya usulan, lalu diterapkan pada
  > pengujian ulang pukul 17.12-17.30. Buktinya: token sensor ke kontrol `403`,
  > token operator ke telemetri `403`, lonjakan `+12 °C` dalam `33 ms` ditolak
  > `400`, dan 58 dari 120 permintaan dijawab `429`."

### Segmen V: Evaluasi dan Penutup (06:45-08:00)

- **Naskah (Thevan)**:
  > "Yang terbukti: token bocor memberi dampak ganda, deteksi bisa dilakukan
  > tanpa IDS lewat anomali data, dan containment membatasi dampak. Yang
  > menjadi batasan: sensor mati saat drill, PCAP penyerang kosong, dan
  > tangkapan 01 serta 04-07 tidak terverifikasi. Langkah berikutnya adalah
  > menerapkan usulan remediasi dan merekam demo dari kondisi itu."

---

## 4. Daftar Periksa Sebelum Rekaman

- [ ] Ketiga VM menyala dan saling terhubung.
- [ ] Token tampil di layar dalam keadaan diblur.
- [ ] Berkas bukti tersanitasi tersedia.
- [ ] Narasi latihan selesai.
- [ ] Rekaman uji 30 detik diperiksa.
- [ ] Tautan hosting disiapkan bila ukuran melebihi batas repo.
