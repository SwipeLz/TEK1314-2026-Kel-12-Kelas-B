# Laporan Penanganan Insiden Keamanan Siber (NIST SP 800-61r2)

**Proyek PBL TEK1314: Keamanan Siber | Skenario 10: IoT Protocol Guardian**  
**Kelompok 12 - Kelas B | Semester 5 (2026/2027)**  
**Fase 3: Defensive & Incident Response (Minggu 12 s.d. 15)**

**Status: draf lengkap berbasis bukti. Belum diserahkan atau dipresentasikan.**

> Dokumen ini hanya memuat hal yang dapat ditunjuk buktinya pada artefak di
> `docs/forensics/evidence/`, `forensik/`, dan repositori. Klaim yang tidak punya artefak
> pendukung dinyatakan sebagai batasan atau rekomendasi, bukan sebagai hasil.
> Nilai token API diredaksi pada dokumen dan seluruh salinan bukti yang diunggah.
> Berkas bukti mentah (UTF-16, memuat token) tetap disimpan lokal di
> `Fase 3-s.d minggu15/bukti/` (di luar paket ini) dan tidak pernah masuk repositori.

---

## Informasi Insiden dan Tim Penanganan

| Parameter | Keterangan |
| --- | --- |
| **Nomor Insiden** | `INC-20261020-KEL12` |
| **Sistem Terdampak** | Replika Backend & IoT Gateway SmartCow (`SRV-IOT-KEL12-B`) |
| **Alamat IP Target** | `192.168.12.5` (Arch Linux x86_64, Kernel 5.15) |
| **Alamat IP Sumber Serangan** | `192.168.12.100` (`ATTACKER-KEL12-B`) |
| **Kategori Insiden** | Kebocoran Kredensial, Injeksi Telemetri Palsu & Manipulasi Aktuator IoT |
| **Tingkat Keparahan** | Tinggi (Integritas Data Sensor & Kendali Fisik Terganggu) |
| **Waktu Kejadian** | Selasa, 20 Oktober 2026, terjadi dalam rentang 17:14-17:17 WIB |
| **Lead Team** | Thevan Erlangga (NIM J0404241073) |
| **Red Team (Simulasi Serangan)** | Muhamad Akhdan Ramadhan (NIM J0404241102) |
| **Blue Team (Deteksi & Respons)** | Fachri Abyasa Tarid (NIM J0404241136) |

---

## Bab I: Ringkasan Eksekutif

Pada 20 Oktober 2026, token API statis pada replika backend SmartCow
(`192.168.12.5`) dipakai dari host `192.168.12.100` untuk mengirim data
telemetri palsu (suhu 41 °C, kelembapan 90%) dan perintah kendali
`manualSsr: on` dengan atribut `updatedBy: attacker`. Kedua permintaan dijawab
`HTTP 200 OK`. Rekaman paket target memuat kedua transaksi tersebut secara
utuh.

Blue Team mendeteksi anomali dari isi `data/state.json`, bukan dari alert IDS:
selama drill 20 Oktober sensor Security Onion tidak aktif. Containment
dilakukan dengan memblokir `192.168.12.100` di iptables dan merotasi token,
lalu `state.json` dipulihkan dari cadangan. Pengulangan serangan dengan token
lama dijawab `HTTP 401`, koneksi langsung ke port API ditolak, dan publish MQTT
tanpa kredensial ditolak `CONNACK 5`.

Perbaikan struktural yang diusulkan dari insiden ini (`X-Real-IP` di aplikasi,
pemisahan token sensor/pengelola, validasi laju, `limit_req` dan access log
Nginx) pada saat insiden **belum diterapkan** pada replika. Status pada saat insiden adalah rekomendasi, bukan hasil; status terkini ada di Bab IV.

---

## Bab II: Fase Deteksi & Analisis (Detection & Analysis)

### 2.1 Vektor Serangan dan Titik Masuk (Attack Vector)

Penyerang tidak membobol biner atau layanan Nginx. Penyerang memakai token API
statis yang sudah bocor di luar server. Aplikasi memakai satu token
(`SMARTCOW_TOKEN`) untuk seluruh operasi tulis, sehingga token sensor setara
dengan hak pengawas operasional. Akibatnya, satu string yang bocor cukup untuk
menulis telemetri sekaligus mengubah status aktuator.

### 2.2 Kronologi Berbasis Artefak

Semua jam WIB (UTC+7). Waktu diambil dari artefak, bukan dari rekonstruksi
perkiraan.

| Waktu (WIB) | Peristiwa | Artefak |
| --- | --- | --- |
| 17:14 (perkiraan) | Perekaman di sisi penyerang berakhir; berkas `incident.pcap` di sisi penyerang hanya 24 byte (kosong) | `docs/forensics/evidence/01-attack-output.txt` |
| 17:15:42 | Record `control` tercatat `manualSsr: on`, `mode: manual`, `updatedBy: attacker` | `docs/forensics/evidence/02-detection-output.txt` |
| 17:16:25 | Snapshot telemetri saat analisis; nilai sudah ditimpa simulator, `avg 31.36`, `validCount 6` | `docs/forensics/evidence/02-detection-output.txt` |
| 17:16:59 | Rekaman target mencatat dua sesi PUT: telemetri (paket #4) dan control (paket #14), keduanya dijawab `200 OK` | `docs/forensics/evidence/incident-target.pcap`, `docs/forensics/evidence/pcap-analysis-summary.txt` |
| 17:17:55-17:17:57 | Pengulangan serangan dengan token lama ditolak `401`, tercatat di access log aplikasi | `docs/forensics/evidence/05-post-incident-state.txt`, `docs/forensics/evidence/04-verification-output.txt` |

Catatan urutan waktu: `control.updatedAt` tercatat 17:15:42, sedangkan paket
PCAP bertanda 17:16:59. Selisih ini tidak dihilangkan dari laporan. Penjelasan
yang paling mungkin adalah selisih jam antar-VM lab (tidak ada NTP tersentral),
tetapi hal itu belum diuji khusus. Pemeriksaan cepat pada verifikasi ulang pukul 13:51-13:53 WIB
(tangkapan konsol `dokumentasi-screenshot/08-uji-jam-dan-ip-attacker-<stempel>.png`,
sha256 `aa1405b4...b374a`, tidak diunggah) menunjukkan jam host, konsol Target
Node, dan Attacker Node sama sampai resolusi menit, sehingga
selisih 20 Oktober bukan perbedaan konfigurasi yang bertahan; penyebabnya tetap
tidak dapat direkonstruksi dari artefak yang ada. Yang dapat dipastikan dari bukti adalah
urutan sebab-akibat: kedua PUT diterima `200 OK`, `updatedBy: attacker`
tersimpan, lalu pengulangan dengan token lama ditolak `401`.

Klaim lama "backup diperiksa pukul 16:13" dan "token diterima penyerang pukul
16:47" tidak dipakai lagi karena tidak ada artefak yang mencatat jam tersebut.
Bagian `=== BACKUP TERSIMPAN ===` pada `00-pre-incident-state.txt` kosong.

### 2.3 Analisis Paket Forensik (`incident-target.pcap`)

Rekaman diambil pada antarmuka target, 20 paket, dua aliran HTTP:

- **Aliran 1 (paket #1-#10)**: `192.168.12.100:60648 -> 192.168.12.5:80`.
  Paket #4 memuat request 335 byte: `PUT
  /api/devices/cow-sprinkler-01/telemetry/latest`, `User-Agent: curl/7.81.0`,
  `Content-Length: 120`, payload `{"t1":41,...,"validMask":63}`. Paket #6
  adalah `HTTP/1.1 200 OK` (`Content-Length: 72`).
- **Aliran 2 (paket #11-#20)**: `192.168.12.100:60664 -> 192.168.12.5:80`.
  Paket #14 memuat request 262 byte: `PUT
  /api/devices/cow-sprinkler-01/control`, `Content-Length: 57`, payload
  `{"mode":"manual","manualSsr":"on","updatedBy":"attacker"}`. Paket #16
  adalah `HTTP/1.1 200 OK` (`Content-Length: 63`).

Token otentikasi terlihat pada URL kedua request. Nilai token tidak dicetak
ulang di dokumen ini; nilainya ada pada PCAP asli dan sudah dicabut pada
insiden yang sama.

### 2.4 Temuan Analisis Struktural dan Titik Buta Sistem

1. **Validasi rentang tidak menahan data palsu.** Nilai 41 °C dan 90% berada
   di dalam rentang yang diterima aplikasi, sehingga lolos validasi. Aplikasi
   tidak memeriksa laju perubahan maupun konsistensi antar-sensor.
2. **Alamat IP sumber hilang di log aplikasi.** Nginx meneruskan request ke
   `127.0.0.1:9000`. Aplikasi mencatat `127.0.0.1` untuk semua request dan
   tidak membaca `X-Forwarded-For`. Alamat asli hanya terlihat di PCAP.
3. **Redaksi token bekerja.** Parameter `auth` ditulis `auth=REDACTED` pada
   log akses aplikasi. Namun baris `denied` masih memuat path dan token di
   query string, sehingga berkas log tidak sepenuhnya bebas kredensial.
4. **Deteksi bergantung pada anomali data.** Karena sensor IDS tidak aktif
   pada drill 20 Oktober, satu-satunya jejak yang bisa dipakai adalah record
   `control` di `state.json`.

### 2.5 Verifikasi Sensor

Query basis data Sguil
(`docs/blueteam/evidence/verifikasi-ulang/09-sguil-alerts.log`) memuat
signature `SMARTCOW-HTTP Telemetry Attack Injection` (SID 1000003) dan
`SMARTCOW-MQTT Unauthorized Control Topic Access` (SID 1000002) untuk lalu
lintas `192.168.12.100 -> 192.168.12.5` pada dua tanggal:

| Waktu basis data (GMT) | WIB | Event SID | Catatan |
| --- | --- | --- | --- |
| 2026-10-26 10:40:29 | 17:40:29 | 6125 | Verifikasi monitoring setelah zona waktu disetel WIB |
| 2026-10-26 10:40:47 | 17:40:47 | 6127 | idem, topik kontrol MQTT |
| 04:07:43 | 11:07:43 | 6352 | Percobaan ulang saat sensor aktif |
| 04:09:16 | 11:09:16 | 6356 | idem, topik kontrol MQTT |

Kesimpulan: sensor mampu mendeteksi pola serangan yang sama ketika aktif.
Yang tetap tidak ada adalah alert untuk jendela drill 20 Oktober 17:14-17:17.

### 2.6 Verifikasi Live dan Perbaikan Lingkungan

Sesi verifikasi ulang memulihkan lingkungan lab lalu menguji ulang kontrol
secara langsung. Semua keluaran tersimpan di
`docs/blueteam/evidence/verifikasi-ulang/16`-`22`.

| Temuan | Akar masalah terverifikasi | Tindakan |
| --- | --- | --- |
| Attacker Node memakai `192.168.12.3` | `/etc/rc.local` menulis Netplan `dhcp4: yes` setiap boot; pool DHCP Host-Only `.3-.254` | Netplan statis `192.168.12.100/24` ditulis dari `rc.local`; pool dipersempit ke `.150-.199`; dibuktikan bertahan setelah reboot |
| `Permission denied (publickey)` | klien tidak memakai kunci lab; target `passwordauthentication no` | akses admin memakai `kel12-lab` berhasil di `.5` dan `.200`; penolakan dari `.100` dibiarkan sebagai hardening |
| `sudo` menolak kata sandi yang benar | `pam_faillock` (`deny=3`, `unlock_time=600`) setelah percobaan salah beruntun | pulih setelah ±10 menit; tidak ada kata sandi diubah |

Hasil uji live: token lama dan permintaan tanpa token `HTTP 401`; telemetri
`t1=150` `HTTP 400`; telemetri normal dan kontrol bertoken `HTTP 200`; MQTT
tanpa kredensial `CONNACK` return code 5; blokir sementara `.100` memutus HTTP
dan ICMP tanpa mengganggu akses admin, lalu di-rollback; restore `state.json`
mengembalikan blok `control` identik dengan cadangan. Alert baru CID `6600`,
`6603`, `6606`, `6609`, `6610`, `6613` (14:22-14:25 WIB) membuktikan sensor
melihat uji ini. Semua bukti verifikasi ulang dipisahkan dari drill 20 Oktober.
Lima tangkapan konsol asli dari sesi ini disimpan di
`docs/blueteam/evidence/verifikasi-ulang/tangkapan/` dengan hash pada
`00-daftar-hash.txt`; tidak ada token atau kata sandi pada pikselnya.

---

## Bab III: Fase Penahanan & Pemulihan (Containment, Eradication, & Recovery)

### 3.1 Tindakan Penahanan (Containment)

Tindakan yang tercatat pada `docs/forensics/evidence/03-response-output.txt`:

1. **Jaringan**: aturan pada rantai `INPUT` menolak trafik dari
   `192.168.12.100` (blokir per-source dengan `REJECT --reject-with
   tcp-reset` untuk SSH yang melebihi batas, dan `DROP` pada kebijakan).
2. **Kredensial**: token lama dicabut dan diterbitkan token baru; layanan API
   dimuat ulang.

### 3.2 Pembersihan dan Eradikasi (Eradication)

1. Tiga berkas kredensial (`.env`, `mqtt.env`, `secrets/mqtt_users.json`)
   memiliki mode `600` dengan pemilik `smartcow`.
2. Aturan blokir disimpan agar tetap berlaku setelah reboot.
3. Token lama tidak lagi berlaku; pengujian pada Bab III.4 membuktikannya.

Catatan: klaim "tombol akses cepat admin dihapus dari `index.html` dan
`js/firebase.js`" **dihapus dari laporan ini** karena tidak ada berkas maupun
log yang membuktikannya di repositori. Aplikasi replika menyajikan dashboard
dari `DASHBOARD_HTML` di `app.py`, bukan dari `index.html` terpisah.

### 3.3 Pemulihan Layanan (Recovery)

1. **Restorasi data**: `state.json` dipulihkan dari cadangan. Setelah restore,
   record `control` kembali ke `updatedAt: 2026-10-20T13:38:29+07:00` tanpa
   `updatedBy: attacker`, dan telemetri kembali ke kisaran 28 °C.
   Catatan validitas: arsip `state-20261020-061320.tar.gz` ada di direktori
   cadangan Target Node (terlihat pada recon verifikasi ulang,
   `docs/blueteam/evidence/verifikasi-ulang/06-target-state-recon.log`),
   tetapi tidak ada artefak yang mencatat arsip mana yang dipakai saat restore
   20 Oktober, dan klaim "hash SHA256 identik dengan keadaan sebelum serangan"
   tetap tidak punya bukti. Prosedur restore bergerbang checksum diverifikasi
   pada verifikasi ulang (`.../02-c3-backup-restore.log`: arsip sah lolos
   `archive-checksum`, 4 berkas cocok manifest, arsip rusak ditolak dengan
   `data_mtime_unchanged=yes`), lalu diuji ulang setelah arsip dipindahkan ke
   `/var/lib/smartcow/backup` (`.../13-backup-relocation-and-deploy.log`:
   skrip `root:root` mode 750, direktori arsip `root:root` 700, backup
   `Succeeded`, pemulihan 4/4 cocok, dan user layanan `smartcow` tidak dapat
   menulis, membaca, atau menghapus arsip).
2. **Normalitas operasional**: simulator melanjutkan penulisan telemetri pada
   kisaran 28 °C.
3. **Dashboard**: dijawab `HTTP 200` dari host pengawas.

### 3.4 Pengujian Verifikasi Penolakan (Closure Verification)

Dari `docs/forensics/evidence/04-verification-output.txt`:

- Request telemetri dengan token lama: `http=401`.
- Request kontrol dengan token lama: `http=401`.
- Koneksi langsung ke API port `9000` dari penyerang: ditolak/tidak dijawab.
- Publish MQTT tanpa kredensial: `CONNACK 5`.
- Dashboard untuk pengawas: `http=200`.

Tidak ada pengujian `403 Forbidden` pada drill 20 Oktober. Pemisahan peran
token baru diterapkan pada verifikasi ulang dan diuji silang: token sensor ke
`/control` `403`, token operator ke telemetri `403`
(`docs/blueteam/evidence/remediasi/03`, `04`).

---

## Bab IV: Aktivitas Pasca Insiden (Post-Incident Activity)

### 4.1 Pembelajaran Utama (Lessons Learned)

1. Pertahanan server tidak menolong bila kredensialnya sudah keluar dari
   server.
2. Validasi nilai absolut tidak mendeteksi data palsu yang "masuk akal".
3. Reverse proxy tanpa penerusan identitas klien menghapus jejak audit.
4. Deteksi tidak boleh bergantung pada satu sensor. Saat IDS mati, anomali
   data adalah satu-satunya jejak.
5. Aturan deteksi yang mencocokkan isi payload hanya menangkap bentuk serangan
   yang sudah dikenal; penyerang yang mengubah bentuk payload lolos walau tetap
   ditolak aplikasi.
6. Kontrol baru bisa membuka kebocoran baru: access log Nginx sempat merekam
   token di query string sebelum format log diperbaiki pada hari yang sama.

### 4.2 Rekomendasi Perbaikan

| No | Rekomendasi Teknis | Sasaran | Prioritas | Status |
| :---: | --- | --- | :---: | --- |
| 1 | Pisahkan token sensor (tulis `/telemetry`) dari token pengelola (tulis `/control`) | `app.py` | Tinggi | Diterapkan verifikasi ulang; silang peran `403` (`evidence/remediasi/03`, `04`) |
| 2 | Catat `X-Real-IP`/`X-Forwarded-For` di aplikasi, bukan hanya di Nginx | Nginx & `app.py` | Tinggi | Diterapkan verifikasi ulang; log mencatat `.100` dan `.1` (`07`) |
| 3 | Rotasi kredensial berkala (token berbasis waktu) | Arsitektur | Sedang | Belum diterapkan |
| 4 | Tolak lonjakan telemetri (mis. >5 °C dalam 5 detik) dan periksa konsistensi antar-sensor | `app.py` | Sedang | Diterapkan verifikasi ulang; lonjakan 12 °C/33 ms ditolak `400` (`03` A5) |
| 5 | Aktifkan access log Nginx dan `limit_req` | Nginx | Sedang | Diterapkan verifikasi ulang; 58 dari 120 permintaan `429` (`05`, `07`) |
| 6 | Samakan zona waktu seluruh simpul ke WIB | Konfigurasi OS | Rendah | Selesai untuk Security Onion (terlihat pada tangkapan Sguil 26 Oktober 2026) |
| 7 | Deteksi IDS tidak bergantung isi payload | Snort/Sguil | Tinggi | Diterapkan verifikasi ulang; `sid:1000004`/`1000005` (`06`, `09`) |

Ringkasan perubahan, hasil uji, dan batasannya ada di
`docs/blueteam/remediasi.md`.

### 4.3 Batasan Bukti

- Tidak ada alert Security Onion untuk jendela drill 17:14-17:17 WIB. Sguil
  mencatat event lain pada 20 Oktober sampai 15:53 WIB, tetapi tidak ada yang
  cocok dengan trafik drill, sehingga deteksi insiden ini bersumber dari
  `state.json`.
- Rekaman paket dari sisi penyerang kosong (24 byte).
- Keadaan lab pada verifikasi ulang sempat menyimpang: Attacker Node memakai
  `192.168.12.3/24` pukul 13:51-13:53 WIB karena `/etc/rc.local` menulis Netplan
  `dhcp4: yes` setiap boot. Setelah `rc.local` dan Netplan diperbaiki pukul
  14:03 WIB, Attacker kembali ke `192.168.12.100/24` dan bertahan setelah reboot
  (`docs/blueteam/evidence/verifikasi-ulang/16-jaringan-dan-persistensi.log`).
  Drift ini pasca-insiden dan tidak mengubah bukti 20 Oktober; tangkapan `08`
  tetap mencatat kondisi `.3` pada jam tersebut.
- Provenans kode: `broker.py` di repositori identik dengan berkas di Target Node
  (`sha256 3aec25847a07d5bd8fb2735981b485004e5dd8e996e88cf1ae62809a7d32094a`).
  Sebaliknya `app.py` di repositori (`935823a9...b9c0a`) **tidak identik** dengan
  `app.py` yang tercatat berjalan saat insiden (`ecfb577c...8fc415`). Berkas yang
  berjalan tidak diarsipkan pada 20 Oktober, sehingga perbedaannya tidak bisa
  dijelaskan dari artefak. Analisis kode pada laporan ini memakai versi repositori;
  perilaku yang diklaim (token tunggal, tanpa `X-Real-IP`, tanpa validasi laju)
  konsisten dengan keluaran perintah saat drill.
  Setelah remediasi pada verifikasi ulang, berkas yang berjalan di Target Node
  tercatat (`sha256 20fe0277...b222d2` untuk berkas LF di VM); berkas kode
  tersebut tidak disertakan dalam paket ini, sehingga kode di repositori pada
  push ini tetap versi Fase 1–2. Berkas lama yang berjalan saat insiden tetap
  tidak tersedia, jadi perbedaan 20 Oktober tidak diklaim telah dijelaskan.
- Tangkapan layar `01`, `04`, `05`, `06`, dan `07` pada
  `dokumentasi-screenshot/` (lokal, tidak diunggah) **tidak terverifikasi**: isinya tidak cocok dengan
  keluaran perintah yang tersimpan (antara lain field `status: TAMPERED`,
  berkas `users.json`, ambang suhu 20-38 °C, dan rentang waktu 26 Oktober).
  Tangkapan itu tidak dipakai sebagai bukti dalam laporan ini.
- Tangkapan `02` (Sguil) berasal dari 26 Oktober 2026, bukan dari drill 20
  Oktober. Tangkapan `03` menampilkan PCAP 20 Oktober di Wireshark dengan
  jendela Sguil 26 Oktober di latar belakang.
- Seluruh pengujian memakai data dummy di lab terisolasi. Tidak ada data atau
  sistem mitra yang tersentuh.

---

## Lampiran: Rantai Bukti Forensik (Chain of Custody)

Berkas di `docs/forensics/evidence/` adalah **salinan tersanitasi**, bukan berkas
mentah. Karena itu tabel mencantumkan dua nilai: hash salinan di paket ini dan hash
berkas mentah di `Fase 3-s.d minggu15/bukti/` (lokal, tidak diunggah). Seluruh nilai
dicocokkan ulang dengan `sha256sum` saat audit.

| Berkas Bukti | Ukuran salinan | SHA-256 salinan (paket ini) | SHA-256 mentah (lokal) |
| --- | :---: | --- | --- |
| `00-pre-incident-state.txt` | 1.607 byte | `eda9539aeced8e5cb5828a0ac08fcaa41604fbd83606d0e34dfc1cda41897c74` | `12cce566c2722bd4208779b03343e7681f36a9b0ffb29277c66d2b359bb6cb56` |
| `01-attack-output.txt` | 1.310 byte | `37a44b0623e8306d2b5024ed67fd633686d7ab39b1887026e6b601ffbfd613da` | `b0614961f3e1318b83a8b7d0f4c96d2a7af3abbb0775eed8a7285d651cf795f5` |
| `02-detection-output.txt` | 745 byte | `c8a071d7d24529b61b229bcf2248499b355ef35aa7771e6ca9cbadb2bce23fef` | `c8e77633d7b2f579c225778d07021294345ee804e6f2335567c98660c7d5d458` |
| `03-response-output.txt` | 1.187 byte | `c8510c138dd69390476f05b79c2cf57b1ede042edcac1c518fed2f37e0db7889` | `566d7445f3d62ce3697c2cb1d2f7a20faeb1c22b91621efb2ab7ba8dfa56bf44` |
| `04-verification-output.txt` | 609 byte | `f28a962e1ee94c5d8c80d1e1d43a65c0a76d8d876c6be6584642d0434d2f08d2` | `71d6ee9c4ff1904c894b136c90753cbff8ebccb90a2d72fea329cf26628dc6e7` |
| `05-post-incident-state.txt` | 1.822 byte | `1333034d3328bacf67ca5c50743195ea8cf39f0008d257799c7a548101c61a10` | `a01c3fbfc8c0bfb22752be7e7f4becf3c54da8767719e90dfc88076622fcab9c` |
| `incident-target.pcap` | 2.722 byte | `5c55b1b91696b51f6ceb8a0912b7cdae95361e8b7412478c32baa068cf31f5eb` | `1d789bbeeafcf5f72eacdc5c484add02d42e6991dc1de348ad437453366bc810` |
| `pcap-analysis-summary.txt` | 2.964 byte | `654c97db767f1619012aa7a9d7e8e0eed620a66fc0bd70458b718534a39beeb4` | `654c97db767f1619012aa7a9d7e8e0eed620a66fc0bd70458b718534a39beeb4` |

Perlakuan tiap salinan:

- `00`-`05`: dikonversi UTF-16LE -> UTF-8 dan nilai token diganti `[REDACTED]`.
  Potongan `sc-` yang memang tercetak terpotong pada artefak asli dibiarkan apa adanya
  karena hanya prefiks tiga karakter, bukan nilai kredensial.
- `incident-target.pcap`: nilai `auth` di payload diganti placeholder 35 karakter dan
  checksum TCP dua paket dihitung ulang, sehingga hash salinan berbeda dari hash mentah.
- `pcap-analysis-summary.txt`: tidak diubah, hash salinan = hash mentah.

### Tangkapan Layar

Salinan tangkapan `11`-`15` ada di
`docs/blueteam/evidence/verifikasi-ulang/tangkapan/`; hash dan ukurannya
dicatat pada `00-daftar-hash.txt` di folder induk. Salinan itu identik
byte-per-byte dengan berkas mentah di `dokumentasi-screenshot/` (lokal).

| Berkas | Status | Keterangan |
| --- | --- | --- |
| `02-deteksi-sguil-security-onion-wib.png` | Terverifikasi (26 Okt 2026) | Sguil WIB, alert `5.6125` dan `5.6127`. Bukan alert drill 20 Oktober |
| `03-analisis-paket-wireshark-pcap.png` | Terverifikasi sebagian | Wireshark memuat PCAP 20 Oktober; jendela Sguil di latar belakang berasal dari 26 Oktober |
| `01`, `04`, `05`, `06`, `07` | Tidak terverifikasi | Keluaran skrip/simulasi; tidak dipakai sebagai bukti (lihat Bab IV.3) |
| `11-serangan-live-dan-mqtt-attacker.png` | Terverifikasi (verifikasi ulang) | Konsol attacker: `HTTP 401` untuk token lama dan `CONNACK 20020005` (kode 5) untuk MQTT tanpa kredensial |
| `12-sguil-alert-live-security-onion.png` | Terverifikasi (verifikasi ulang) | Query `securityonion_db` menampilkan alert `6600`, `6603`, `6606` dari `.100` pukul 14:22-14:22:50 WIB; enam CID sampai 14:25 ada di `20-deteksi-sguil.log` |
| `13-uji-validasi-api-target.png` | Terverifikasi (verifikasi ulang) | Konsol target: `400` untuk `t1=150` (baris kode tergeser; nilai dirujuk dari `19-validasi-api.log`), `200` untuk data normal dan kontrol bertoken, `401` tanpa token |
| `14-integritas-kontrol-setelah-restore.png` | Terverifikasi (verifikasi ulang) | Hash blok `control` aktif sama dengan cadangan; `updatedBy` kembali `admin_kel12` |
| `15-penahanan-sementara-dan-blokir.png` | Terverifikasi (verifikasi ulang) | Saat `.100` diblokir: `HTTP 000` dan ping 100% loss; aturan di-rollback setelah uji |

*Laporan ini disusun oleh Kelompok 12 Kelas B untuk penilaian akhir TEK1314
Keamanan Siber 2026/2027.*
