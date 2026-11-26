# Verifikasi Live dan Perbaikan Jaringan

**Kelompok 12 | TEK1314 - PBL Keamanan Siber | Skenario 10: IoT Protocol Guardian**  
**Fase 3 (Minggu 12-15)**  
Dokumen ini mencatat pekerjaan verifikasi ulang. Insiden yang
dianalisis tetap **INC-20261020-KEL12 (20 Oktober 2026)**. Tidak ada bukti
20 Oktober yang dibuat ulang atau diubah oleh sesi ini.

---

## 1. Ringkasan

| Hal | Sebelum verifikasi ulang | Sesudah verifikasi ulang |
| --- | --- | --- |
| IP Attacker Node | `192.168.12.3` (DHCP) | `192.168.12.100/24` statis, bertahan setelah reboot |
| Akses SSH admin | `Permission denied (publickey)` | kunci lab `kel12-lab` diterima di Target `.5` dan Onion `.200` |
| Klaim 401/400/200 | campuran keluaran skrip | diuji live pada API asli, tercatat + tangkapan konsol |
| Deteksi IDS pada verifikasi ulang | hanya alert `6352`/`6356` pukul 11:07-11:09 | tambahan alert `6600`/`6603`/`6606`/`6609`/`6610`/`6613` pukul 14:22-14:25 WIB |
| Penahanan `.100` | keluaran skrip tanpa verifikasi | aturan sementara diuji lalu di-rollback, tercatat dan bertangkapan |
| Pemulihan state | klaim hash tanpa artefak | hash blok `control` aktif = cadangan, tercatat dan bertangkapan |

Seluruh pengujian dilakukan di lab terisolasi (Host-Only `192.168.12.0/24`).

---

## 2. Akar Masalah IP Attacker Berubah

Tiga penyebab, semuanya terbukti dari berkas di VM:

1. **`/etc/rc.local` Attacker Node menulis ulang Netplan setiap boot.**
   Berkas asli menghapus semua `*.yaml` lalu menulis konfigurasi `dhcp4: yes`.
   Karena itu, penetapan `.100` manual selalu hilang setelah reboot.
   Bukti: `evidence/verifikasi-ulang/16-jaringan-dan-persistensi.log` bagian 2
   dan salinan asli disimpan di VM pada `/root/rc.local.bak-<stempel>` (tidak diunggah).
2. **DHCP server Host-Only #2 aktif dengan pool `192.168.12.3`-`192.168.12.254`.**
   Pool mencakup `.100` (attacker) dan `.200` (onion), sehingga alamat statis
   bisa dibagikan ke klien lain. Kini pool dipersempit ke
   `192.168.12.150`-`192.168.12.199`.
3. **Konfigurasi Netplan aktif berisi `dhcp4: yes`** (salinan asli disimpan di
   `/root/netplan-original-dhcp-<stempel>.yaml` di VM).

Sebagai efek samping ditemukan `/etc/netplan/01-netcfg.yaml.bak-lab2` berisi kata
sandi teks-plain sisa pekerjaan sebelumnya. Berkas itu dihapus (bukan bagian
rantai bukti) dan dicatat pada log.

### Perbaikan yang diterapkan

- `/etc/rc.local` Attacker Node: menulis Netplan statis `192.168.12.100/24`
  dengan `dhcp4: no`, lalu `netplan apply`.
- `/etc/netplan/01-netcfg.yaml` disamakan dengan isi di atas.
- Pool DHCP VirtualBox dipersempit (tidak menonaktifkan DHCP, agar VM lab lain
  tetap bisa memakai jaringan).
- Backup: `/root/rc.local.bak-<stempel>`,
  `/root/netplan-original-dhcp-<stempel>.yaml` di VM.

### Bukti persistensi

Attacker Node di-reboot dua kali. Setelah boot terakhir:

```
uptime: up 4 minutes
enp0s3  UP  192.168.12.100/24
192.168.12.0/24 dev enp0s3 proto kernel scope link src 192.168.12.100
```

`192.168.12.3` tidak lagi ada, baik dari sisi guest maupun dari Target Node
(100% packet loss). Host Windows sempat menyimpan entri ARP lama untuk `.3`;
entri itu kedaluwarsa sendiri dan dicatat sebagai batasan.

---

## 3. Akar Masalah SSH Ditolak

| Gejala | Penyebab terverifikasi | Status |
| --- | --- | --- |
| `Permission denied (publickey)` ke `.5` | klien tidak memakai kunci lab; `passwordauthentication no`, `kbdinteractiveauthentication no` | Teratasi: `ssh -i ~/.ssh/kel12_lab` diterima |
| `Host key verification failed` ke `.200` | `known_hosts` belum memuat host key | Teratasi dengan `StrictHostKeyChecking=accept-new` |
| Attacker `.100` -> `.5` `Permission denied (publickey)` | VM attacker tidak memiliki kunci privat; hanya `authorized_keys` | **Dibiarkan**: ini perilaku hardening yang diinginkan, bukan kerusakan |
| `sudo: no password was provided` / `Sorry, try again` | `pam_faillock` aktif (`deny=3`, `unlock_time=600`); percobaan salah beruntun mengunci akun sementara | Pulih sendiri setelah ±10 menit; bukan kata sandi salah |

Sidik jari kunci yang terpasang di Target dan Onion sama dengan kunci host:
`SHA256:M9FXlSvvapj59sfcziweqmHYu0IvY92J4Z6yLxoKopM` (`kel12-lab`).

---

## 4. Pengujian Ulang

Waktu di bawah WIB (UTC+7). Log mentah ada di
`evidence/verifikasi-ulang/` (berkas 16-22), skrip di `evidence/verifikasi-ulang/skrip/`.

| Uji | Perintah/alat | Hasil |
| --- | --- | --- |
| Token lama (bocor 20 Okt) untuk telemetri | `serangan-live.sh` dari `.100` | `HTTP 401` "tulis butuh token valid" (log 14:14:36; diulang 14:25:22, tangkapan `11`) |
| Token lama untuk kontrol | idem | `HTTP 401` |
| Telemetri tanpa token | idem | `HTTP 401` |
| MQTT tanpa kredensial | `mqtt-tanpa-kredensial.py` | `CONNACK 20020005` = return code 5 (not authorized) |
| Telemetri `t1=150` dengan token sah | `uji-validasi-api.sh` di `.5` | `HTTP 400` "t1 di luar rentang -20.0..70.0" |
| Telemetri normal dengan token sah | idem | `HTTP 200` |
| Kontrol dengan token sah | idem | `HTTP 200` |
| Deteksi IDS | query `securityonion_db` | alert `1000003` 07:22:26/07:22:31/07:25:20 UTC dan `1000002` 07:22:50/07:24:44/07:25:20 UTC, src `.100` -> dst `.5` |
| Penahanan sementara | `iptables -I INPUT 1 -s 192.168.12.100 -j DROP` | dari `.100`: `HTTP 000`, ping 100% loss; SSH admin dari host tetap jalan; aturan dihapus, `HTTP 200` kembali |
| Pemulihan state | `restore-state.sh` dari `data.prev-<stempel>/state.json` | hash berkas sama tepat setelah restore; blok `control` identik (`739eedf3...f58b55`), `updatedBy` kembali `admin_kel12` |

### Batasan deteksi yang ditemukan

Aturan kustom melawan isi payload, bukan perilaku:

```
alert tcp any any -> 192.168.12.5 80 (msg:"SMARTCOW-HTTP Telemetry Attack Injection"; content:"validMask"; content:"t1"; nocase; sid:1000003; rev:1;)
alert tcp any any -> 192.168.12.5 1883 (msg:"SMARTCOW-MQTT Unauthorized Control Topic Access"; content:"cow-sprinkler-01/control"; nocase; sid:1000002; rev:1;)
```

Artinya payload injeksi yang tidak memuat `validMask` dan `t1` **tidak** memicu
alert walau tetap ditolak aplikasi (`401`). Ini dicatat sebagai kelemahan
deteksi, bukan sebagai keberhasilan sensor.

---

## 5. Tangkapan Layar Baru

Lima tangkapan konsol asli (tidak ada yang dibuat ulang dari skrip):
`11` (serangan + MQTT dari attacker), `12` (alert Sguil live), `13` (validasi
API di target), `14` (integritas blok kontrol setelah restore), `15` (efek
blokir sementara). Salinannya ada di `evidence/verifikasi-ulang/tangkapan/`
dengan hash pada `00-daftar-hash.txt`; rincian status ada di
`dokumentasi-screenshot/README.md` (lokal).

Catatan pembacaan: pada `13` baris `HTTP 400` tergeser ke atas layar, sehingga
nilai `400` dirujuk dari `19-validasi-api.log`; `12` hanya memuat tiga
CID pertama dari enam CID yang tercatat di `20-deteksi-sguil.log`.

Tangkapan `01`, `04`, `05`, `06`, `07` tetap **tidak terverifikasi** dan tidak
dipakai dalam laporan maupun unggahan.

---

## 6. Yang Masih Belum

- Video demo dan narasi rekaman: **ditunda** atas keputusan pengguna.
- Presentasi final Minggu 15: **belum dilaksanakan**.
- Uji `HTTP 403` (pemisahan token sensor/pengelola): **belum ada pada sesi
  14.12-14.30 WIB** karena fitur belum diterapkan; klaim 403 untuk 20 Oktober
  tetap dicabut. Sesi 17.12-17.30 WIB menerapkan pemisahan token dan menguji
  `403`; bukti di `evidence/remediasi/03` dan `04`.
- Berkas sumber tayangan kini tersedia: `docs/presentation-minggu15/build_slides.py`
  (ReportLab). `slides.pdf` dirender ulang pada verifikasi ulang dengan hasil uji
  live dan batasannya; 8 halaman 1280x720 pt.
- Push repositori: **tidak dilakukan** pada sesi ini.
