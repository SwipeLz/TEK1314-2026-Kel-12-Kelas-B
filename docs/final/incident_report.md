# Incident Report Kelompok 12

**Replika Backend SmartCow: Pengendali Sprinkler Otomatis Kandang Sapi Perah**
TEK1314 Keamanan Siber 2026/2027 · Skenario 10: IoT Protocol Guardian · Kelas B · Kerangka NIST SP 800-61r2

| Nama | NIM | Peran |
| --- | --- | --- |
| Thevan Erlangga | J0404241073 | Lead, Purple Team |
| Muhamad Akhdan Ramadhan | J0404241102 | Red Team |
| Fachri Abyasa Tarid | J0404241136 | Blue Team |

| Parameter | Keterangan |
| --- | --- |
| Nomor insiden | `INC-20261020-KEL12` |
| Sistem terdampak | Replika backend SmartCow, Target Node `SRV-IOT-KEL12-B` (`192.168.12.5`) |
| Sumber serangan | Attacker Node `ATTACKER-KEL12-B` (`192.168.12.100`) |
| Kategori | Penyalahgunaan kredensial, injeksi telemetri palsu, manipulasi aktuator |
| Tingkat keparahan | Tinggi: integritas data sensor dan kendali sprinkler terganggu |
| Waktu kejadian | Selasa, 20 Oktober 2026, 17.14-17.17 WIB |
| Status | Ditutup; kontrol perbaikan diterapkan dan diuji ulang |

Seluruh pengujian berlangsung di lab virtual terisolasi dengan data dummy. Tidak ada perangkat kandang mitra maupun layanan Firebase produksi yang disentuh. Nilai token dan kata sandi tidak dicetak di laporan ini.

## 1. Ringkasan Eksekutif

SmartCow adalah sistem pengendali sprinkler otomatis kandang sapi perah. Sistem aslinya memakai enam sensor suhu DS18B20 dan empat sensor kelembapan DHT22 pada dua ESP32, backend Firebase Realtime Database, web dashboard, serta aktuator solenoid 220V lewat relay SSR. Backend tersebut direplikasi ke Target Node lab supaya bisa diserang dan diperkuat tanpa menyentuh sistem produksi.

Pada Fase 2, Red Team menjalankan empat skenario: pemetaan port (RT-01), login SSH dengan kata sandi (RT-02), injeksi telemetri lewat REST dan publish MQTT ke topik kontrol (RT-03), serta replay pesan MQTT (RT-04). Sebelum hardening, keempatnya berhasil. Blue Team lalu menerapkan sepuluh kontrol (A1-A3, B1-B4, C1-C3). Pada uji ulang, keempat skenario ditolak.

Pada 20 Oktober 2026 dijalankan drill insiden dengan asumsi token API statis sudah bocor. Dari `192.168.12.100`, penyerang mengirim telemetri palsu (suhu 41 °C, kelembapan 90%) dan perintah `manualSsr: on` dengan `updatedBy: attacker`. Kedua permintaan dijawab `HTTP 200 OK` dan terekam utuh di PCAP sisi target. Blue Team menemukan perubahan itu dari isi `state.json`, memblokir `.100` di iptables, merotasi token, lalu memulihkan `state.json` dari cadangan. Percobaan ulang dengan token lama ditolak `HTTP 401`.

Akar masalahnya struktural: satu token dipakai untuk menulis telemetri sekaligus kendali, aplikasi di belakang Nginx hanya mencatat `127.0.0.1`, dan validasi tidak memeriksa laju perubahan. Ketiganya sudah diperbaiki pada replika dan diuji ulang. Bab 7 memuat rekomendasi untuk sistem SmartCow yang sebenarnya.

## 2. Deklarasi Tech Stack dan Arsitektur Lab

### 2.1 Pemetaan Sistem SmartCow ke Replika

| Komponen | Sistem SmartCow | Replika di Target Node |
| --- | --- | --- |
| Backend dan basis data | Firebase Realtime Database, path `devices/cow-sprinkler-01/{telemetry,control,status,events}` | Arch Linux; `app.py` menyimpan berkas JSON dan melayani REST ala RTDB di `127.0.0.1:9000` |
| Telemetri | ESP32 mengirim HTTPS REST tiap 2 detik dengan Database Secret | `simulator.py` mengirim data dummy tiap 2 detik lewat HTTP REST bertoken |
| Protokol IoT | MQTT disiapkan sebagai opsi pengembangan | `broker.py` di port 1883 dengan autentikasi, ACL topik, dan anti-replay |
| Antarmuka | Firebase Hosting, web statis | Nginx 1.18.0 menyajikan dashboard dan meneruskan `/api` ke backend lokal |
| Otorisasi | Firebase Auth dan security rules berbasis peran | Token REST terpisah untuk sensor dan operator, kredensial broker, ACL topik |
| Aktuator | SSR pada GPIO23 ke solenoid 220V | Blok `control` di REST dan topik MQTT, tanpa tegangan nyata |
| Log | Node `events` dan `status` di Firebase | systemd-journald, access log aplikasi dan Nginx, `broker.log` |
| Monitoring keamanan | Belum ada | Security Onion dengan Snort dan Sguil |

### 2.2 Topologi Lab

![Topologi lab Kelompok 12](../design/topology-akhir-fase2.png)

- **Attacker Node** `192.168.12.100`: Ubuntu 22.04, Nmap, curl, `mqtt_pub.py`, `ssh_try.py`.
- **Target Node** `192.168.12.5`: Arch Linux, replika backend SmartCow (Nginx, REST API, broker MQTT, simulator sensor).
- **Monitoring Node** `192.168.12.200`: Security Onion; Snort memantau trafik subnet lewat NIC promiscuous, alert ditinjau di Sguil.

Ketiga node berada di jaringan Host-Only VirtualBox `192.168.12.0/24` tanpa akses internet.

## 3. Persiapan dan Baseline Hardening

Hardening dikerjakan pada Fase 1 dan Fase 2. Rinciannya ada di `docs/blueteam/hardening_checklist.md`.

| Kode | Kontrol | Hasil verifikasi |
| --- | --- | --- |
| A1 | Login root lewat SSH ditolak | `PermitRootLogin no` efektif |
| A2 | Autentikasi kunci Ed25519, kata sandi dimatikan | Login kata sandi ditolak `Permission denied (publickey)` |
| A3 | `MaxStartups 3:50:10` dan hashlimit iptables | Koneksi baru dari `.100` dibatasi 3 per detik |
| B1 | Firewall iptables whitelist, kebijakan INPUT DROP | Aturan tersimpan dan bertahan setelah reboot |
| B2 | REST API hanya di loopback | Listener `0.0.0.0:9000` menjadi `127.0.0.1:9000` |
| B3 | Versi Nginx disembunyikan | Header `nginx/1.18.0` menjadi `Server: nginx` |
| B4 | Akses jaringan ke broker MQTT ditutup | Nmap: 22 dan 80 open, 1883 dan 9000 filtered |
| C1 | Validasi input REST dan ACL topik MQTT | Kelembapan 150% ditolak `HTTP 400`; publish ke topik kontrol ditolak broker |
| C2 | Kredensial di `.env` mode 600 dan rotasi token | Token lama ditolak `HTTP 401` |
| C3 | Logging, backup terjadwal, uji pemulihan | Arsip lolos checksum, 4 berkas cocok manifest, arsip rusak ditolak |

Baseline deteksi di Security Onion memakai ruleset Emerging Threats bawaan ditambah aturan lokal Kelompok 12: `sid:1000002` (publish ke topik `cow-sprinkler-01/control`) dan `sid:1000003` (payload telemetri berisi `validMask` dan `t1`).

## 4. Deteksi dan Analisis

### 4.1 Vektor Serangan

Penyerang tidak mengeksploitasi Nginx atau layanan lain. Ia memakai token API statis yang dianggap sudah bocor di luar server. Aplikasi saat itu memakai satu token, `SMARTCOW_TOKEN`, untuk semua operasi tulis. Akibatnya, pemegang token sensor punya hak yang sama dengan operator: menulis telemetri sekaligus mengubah status aktuator.

### 4.2 Kronologi

Semua jam dalam WIB dan diambil dari artefak.

| Waktu | Peristiwa | Artefak |
| --- | --- | --- |
| 17.14 | Perekaman sisi penyerang selesai; `incident.pcap` milik penyerang hanya 24 byte (kosong) | `01-attack-output.txt` |
| 17.15.42 | Blok `control` tercatat `manualSsr: on`, `mode: manual`, `updatedBy: attacker` | `02-detection-output.txt` |
| 17.16.25 | Snapshot telemetri saat analisis; nilai palsu sudah tertimpa simulator (`avg 31.36`, `validCount 6`) | `02-detection-output.txt` |
| 17.16.59 | PCAP target mencatat dua PUT, telemetri dan kontrol, keduanya `200 OK` | `incident-target.pcap` |
| 17.17.55-17.17.57 | Percobaan ulang dengan token lama ditolak `401` | `04-verification-output.txt`, `05-post-incident-state.txt` |

Stempel `control.updatedAt` (17.15.42) lebih awal dari stempel paket di PCAP (17.16.59). Penyebab paling mungkin adalah selisih jam antar-VM karena lab tidak memakai NTP terpusat, tetapi hal itu tidak dapat dibuktikan dari artefak 20 Oktober. Urutan sebab-akibatnya tetap jelas: kedua PUT diterima, `updatedBy: attacker` tersimpan, lalu token lama ditolak.

### 4.3 Analisis Paket

`incident-target.pcap` direkam di antarmuka target: 20 paket, dua aliran HTTP.

- **Aliran 1** (`192.168.12.100:60648 → 192.168.12.5:80`). Paket #4 berisi `PUT /api/devices/cow-sprinkler-01/telemetry/latest`, `User-Agent: curl/7.81.0`, payload `{"t1":41,...,"validMask":63}`. Paket #6 berisi `HTTP/1.1 200 OK`.
- **Aliran 2** (`192.168.12.100:60664 → 192.168.12.5:80`). Paket #14 berisi `PUT /api/devices/cow-sprinkler-01/control`, payload `{"mode":"manual","manualSsr":"on","updatedBy":"attacker"}`. Paket #16 berisi `HTTP/1.1 200 OK`.

Token dikirim di query string kedua request. Pada salinan PCAP di repositori, nilai token sudah diganti placeholder.

![Analisis PCAP insiden di Wireshark](../forensics/evidence/03-analisis-paket-wireshark-pcap.png)

*Wireshark memuat PCAP 20 Oktober. Jendela Sguil di latar belakang berasal dari 26 Oktober, bukan dari drill.*

### 4.4 Titik Buta

1. **Validasi rentang tidak menangkap data palsu yang wajar.** Nilai 41 °C dan 90% masih di dalam rentang yang diterima aplikasi. Laju perubahan dan konsistensi antar-sensor tidak diperiksa.
2. **IP sumber hilang di log aplikasi.** Nginx meneruskan request ke `127.0.0.1:9000`, dan aplikasi mencatat `127.0.0.1` untuk semua request. Alamat penyerang hanya terlihat di PCAP.
3. **Token bocor ke log.** Parameter `auth` disensor pada log akses aplikasi, tetapi baris `denied` masih memuat token di query string.
4. **Tidak ada alert IDS pada jendela drill.** Sguil mencatat event lain pada 20 Oktober sampai 15.53 WIB, tetapi tidak ada yang cocok dengan trafik 17.14-17.17. Deteksi insiden ini berasal dari pemeriksaan `state.json`.

### 4.5 Verifikasi Sensor

Untuk memastikan sensor mampu melihat pola serangan yang sama, serangan diulang setelah drill. Hasil query basis data Sguil (`verifikasi-ulang/09-sguil-alerts.log` dan `20-deteksi-sguil.log`):

| CID | Signature | Konteks |
| --- | --- | --- |
| 6125, 6127 | `SMARTCOW-HTTP Telemetry Attack Injection`, `SMARTCOW-MQTT Unauthorized Control Topic Access` | Uji monitoring 26 Oktober setelah zona waktu sensor disetel WIB |
| 6352, 6356 | Sama | Percobaan ulang saat sensor aktif |
| 6600-6613 | Sama | Uji live pada sesi verifikasi ulang, enam alert dalam tiga menit |

![Alert Sguil dari uji live](../blueteam/evidence/verifikasi-ulang/tangkapan/12-sguil-alert-live-security-onion.png)

## 5. Containment, Eradication, dan Recovery

### 5.1 Containment

Tercatat di `03-response-output.txt`:

1. **Jaringan.** Trafik dari `192.168.12.100` diblokir pada rantai `INPUT` iptables.
2. **Kredensial.** Token lama dicabut, token baru diterbitkan, dan layanan API dimuat ulang.

### 5.2 Eradication

1. Tiga berkas kredensial (`.env`, `mqtt.env`, `secrets/mqtt_users.json`) dipastikan bermode `600` dengan pemilik `smartcow`.
2. Aturan blokir disimpan agar tetap berlaku setelah reboot.
3. Token lama tidak berlaku lagi (dibuktikan di Bab 6).

### 5.3 Recovery

1. `state.json` dipulihkan dari cadangan. Blok `control` kembali ke `updatedAt: 2026-10-20T13:38:29+07:00` tanpa `updatedBy: attacker`, dan telemetri kembali ke kisaran 28 °C.
2. Simulator melanjutkan penulisan telemetri normal.
3. Dashboard menjawab `HTTP 200` dari host pengawas.

Artefak 20 Oktober tidak mencatat arsip cadangan mana yang dipakai. Karena itu, prosedur restore diuji ulang secara terpisah: arsip sah lolos checksum dan 4 berkas cocok manifest, arsip rusak ditolak tanpa mengubah data, dan user layanan `smartcow` tidak bisa membaca, menulis, atau menghapus arsip di `/var/lib/smartcow/backup` (`verifikasi-ulang/02` dan `13`).

![Integritas blok control setelah restore](../blueteam/evidence/verifikasi-ulang/tangkapan/14-integritas-kontrol-setelah-restore.png)

## 6. Verifikasi dan Pengujian Ulang

### 6.1 Penolakan Serangan Insiden

Dari `04-verification-output.txt` dan uji live pada sesi verifikasi ulang:

| Uji | Hasil |
| --- | --- |
| Telemetri dan kontrol dengan token lama | `HTTP 401` |
| Request tanpa token | `HTTP 401` |
| Telemetri `t1=150` | `HTTP 400` |
| Telemetri normal dan kontrol dengan token sah | `HTTP 200` |
| Koneksi langsung ke port 9000 dari penyerang | Tidak dijawab |
| Publish MQTT tanpa kredensial | `CONNACK` return code 5 |
| Blokir sementara `.100` | `HTTP 000` dan ping 100% loss; akses admin tetap jalan; aturan di-rollback setelah uji |

![Konsol attacker saat uji live](../blueteam/evidence/verifikasi-ulang/tangkapan/11-serangan-live-dan-mqtt-attacker.png)

### 6.2 Uji Ulang Skenario Red Team

| Skenario | Sebelum hardening | Kontrol | Sesudah hardening | Deteksi |
| --- | --- | --- | --- | --- |
| RT-01 Pemetaan port | 22, 80, 1883 terbuka; banner `nginx/1.18.0` | B2, B3, B4 | Hanya 22 dan 80 open; 1883 dan 9000 filtered; banner `nginx` | ET SCAN Nmap |
| RT-02 Login SSH | `sec_admin` berhasil login dengan kata sandi | A2, A3 | `sec_admin` dan `root` ditolak `Permission denied (publickey)`; dari 8 koneksi paralel sebagian diputus atau ditolak firewall | ET SCAN Potential SSH Scan |
| RT-03 Injeksi REST dan MQTT | Kelembapan 150% tersimpan; publish ke topik kontrol diterima | C1, C2 | REST `401` dan `400`; MQTT `CONNACK 5` | `SMARTCOW-HTTP` (CID 6125, 6352) |
| RT-04 Replay MQTT | Kiriman kedua diterima (`rc=0`) | Anti-replay stempel waktu, jendela 120 detik | Replay ditolak (`rc=4`) dan tercatat di `broker.log` | `SMARTCOW-MQTT` untuk topik kontrol (CID 6127, 6356) |

`rc` pada RT-04 adalah kode keluar `mqtt_pub.py`, bukan kode CONNACK.

### 6.3 Perbaikan dari Akar Masalah Insiden

| Perbaikan | Hasil uji |
| --- | --- |
| Token dipisah: `SMARTCOW_SENSOR_TOKEN` untuk telemetri, `SMARTCOW_OPERATOR_TOKEN` untuk kontrol | Token sensor ke `/control` `403`; token operator ke telemetri `403`; jalur sah `200` |
| Aplikasi mencatat `X-Real-IP` dari Nginx | Log mencatat `192.168.12.100` dan `192.168.12.1`, bukan lagi `127.0.0.1` |
| Validasi laju telemetri: tolak perubahan lebih dari 5 °C dalam 5 detik | Lonjakan 12 °C dalam 33 ms ditolak `400` dan dicatat `rejected` |
| `limit_req` Nginx 180 request/menit, burst 60 | Dari 120 request, 62 lolos dan 58 dijawab `429` |
| Access log Nginx berformat `$request_method $uri` | Tidak memuat query string maupun token; `grep -c "auth="` = 0 |
| Aturan IDS yang tidak bergantung isi payload: `sid:1000004` (PUT ke path perangkat) dan `sid:1000005` (PUT ke `/api/devices/`) | `sid:1000004` memicu alert, termasuk untuk payload tanpa `validMask`/`t1` |

Kode perbaikan ada di `scripts/smartcow-lab/`. Ringkasan lengkapnya ada di `docs/blueteam/remediasi.md`.

## 7. Post-Incident Activity dan Lessons Learned

### 7.1 Pembelajaran

1. Hardening server tidak menolong kalau kredensialnya sudah bocor. Yang membatasi kerusakan adalah pemisahan hak per token.
2. Validasi nilai absolut tidak menangkap data palsu yang masih masuk akal. Perlu pemeriksaan laju perubahan dan konsistensi antar-sensor.
3. Reverse proxy tanpa penerusan IP klien menghapus jejak audit di aplikasi.
4. Deteksi tidak boleh bergantung pada satu sumber. Pada drill ini, jejak yang tersedia hanya anomali di `state.json`.
5. Aturan IDS yang mencocokkan isi payload hanya menangkap bentuk serangan yang sudah dikenal.
6. Kontrol baru bisa membuka kebocoran baru: access log Nginx sempat merekam token sebelum formatnya diperbaiki pada hari yang sama.

### 7.2 Rekomendasi untuk Sistem SmartCow

| No | Rekomendasi | Dasar dari insiden | Prioritas |
| --- | --- | --- | --- |
| 1 | Ganti Database Secret di firmware ESP32 dengan kredensial per perangkat yang hanya boleh menulis telemetri | Satu token bocor cukup untuk menyalakan sprinkler | Tinggi |
| 2 | Batasi penulisan `control` lewat security rules RTDB hanya untuk akun operator | Token sensor setara hak operator | Tinggi |
| 3 | Validasi laju dan konsistensi telemetri di security rules atau Cloud Function | Data 41 °C dan 90% lolos validasi rentang | Sedang |
| 4 | Catat setiap perubahan `control` beserta identitas penulisnya di node `events` | Jejak satu-satunya adalah `updatedBy` di `state.json` | Sedang |
| 5 | Aktifkan enkripsi ESP-NOW antar-modul ESP32 | Komunikasi ESP-NOW saat ini tanpa enkripsi | Sedang |
| 6 | Rotasi kredensial berkala dan pindahkan rahasia dari berkas `.env` tunggal | Rotasi di lab masih manual dan semua token ada di satu berkas | Rendah |

### 7.3 Batasan Bukti

- Tidak ada alert Security Onion untuk jendela drill 17.14-17.17 WIB, dan penyebabnya tidak dapat dipastikan dari artefak.
- Rekaman paket sisi penyerang kosong (24 byte). Analisis paket memakai PCAP sisi target.
- `app.py` yang berjalan saat insiden tidak diarsipkan dan hash-nya berbeda dari versi di repositori. Analisis kode memakai versi repositori, yang perilakunya konsisten dengan keluaran perintah saat drill.
- Hashlimit A3 hanya berlaku untuk `192.168.12.100`; IP lain di subnet hanya dibatasi `MaxStartups`.
- `sid:1000005` belum pernah memicu alert karena uji memakai jalur `/devices/`.
- Stempel waktu anti-replay MQTT tidak ditandatangani, sehingga pemegang kredensial sah masih bisa mengganti nilainya.

## 8. Lampiran dan Tautan Artefak

| Artefak | Lokasi |
| --- | --- |
| Video demo | [Google Drive](https://drive.google.com/drive/folders/1gJNWoFUtGAIOmDiHwdqVeXuqRTNS6uDv?usp=sharing), juga di `docs/final/video_demo.md` |
| Slide presentasi akhir | `docs/presentation-final/slides.pdf` |
| Checklist hardening | `docs/blueteam/hardening_checklist.md` |
| Rencana dan bukti serangan | `docs/redteam/attack_plan.md`, `docs/redteam/evidence/` |
| Purple Team log | `docs/purple-team-log.md` |
| Vulnerability Assessment Report | `docs/vulnerability-assessment-report.md` |
| Analisis forensik | `docs/forensics/analisis-forensik-pcap-dan-log.md` |
| Bukti forensik tersanitasi | `docs/forensics/evidence/` |
| Remediasi dan uji ulang | `docs/blueteam/remediasi.md`, `docs/blueteam/evidence/remediasi/`, `docs/blueteam/evidence/verifikasi-ulang/` |
| Kode replika | `scripts/smartcow-lab/` |

### Rantai Bukti Forensik

Berkas di `docs/forensics/evidence/` adalah salinan tersanitasi. Berkas `00`-`05` dikonversi dari UTF-16LE ke UTF-8 dengan token diganti `[REDACTED]`. Pada PCAP, nilai `auth` diganti placeholder dan checksum TCP dua paket dihitung ulang. Berkas mentah disimpan lokal dan tidak diunggah.

| Berkas | Ukuran | SHA-256 salinan |
| --- | --- | --- |
| `00-pre-incident-state.txt` | 1.607 byte | `eda9539aeced8e5cb5828a0ac08fcaa41604fbd83606d0e34dfc1cda41897c74` |
| `01-attack-output.txt` | 1.310 byte | `37a44b0623e8306d2b5024ed67fd633686d7ab39b1887026e6b601ffbfd613da` |
| `02-detection-output.txt` | 745 byte | `c8a071d7d24529b61b229bcf2248499b355ef35aa7771e6ca9cbadb2bce23fef` |
| `03-response-output.txt` | 1.187 byte | `c8510c138dd69390476f05b79c2cf57b1ede042edcac1c518fed2f37e0db7889` |
| `04-verification-output.txt` | 609 byte | `f28a962e1ee94c5d8c80d1e1d43a65c0a76d8d876c6be6584642d0434d2f08d2` |
| `05-post-incident-state.txt` | 1.822 byte | `1333034d3328bacf67ca5c50743195ea8cf39f0008d257799c7a548101c61a10` |
| `incident-target.pcap` | 2.722 byte | `5c55b1b91696b51f6ceb8a0912b7cdae95361e8b7412478c32baa068cf31f5eb` |
| `pcap-analysis-summary.txt` | 2.964 byte | `654c97db767f1619012aa7a9d7e8e0eed620a66fc0bd70458b718534a39beeb4` |
