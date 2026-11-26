# Log Remediasi dan Penguatan Sistem Fase 3

Dokumen ini mencatat tindakan yang **benar-benar dijalankan** pada Target Node
(`192.168.12.5`) selama insiden `INC-20261020-KEL12`, lalu memisahkan usulan
perbaikan pada saat itu. Kontrol lanjutan yang semula usulan sudah diterapkan
pada verifikasi ulang pukul 17.12-17.30 WIB dan diuji ulang; hasilnya ada di
§3a dan di `evidence/remediasi/`. Kalimat "belum diterapkan" di
bawah merujuk keadaan 20 Oktober, bukan keadaan sekarang.

---

## 1. Tindakan yang Terlaksana (Bukti: `03-response-output.txt`, `04-verification-output.txt`, `05-post-incident-state.txt`)

| Tindakan | Status | Bukti |
| --- | --- | --- |
| Blokir IP penyerang `192.168.12.100` di iptables | Terlaksana | `03-response-output.txt` menampilkan aturan blokir; `04` menunjukkan koneksi port 9000 ditolak |
| Cabut token lama, terbitkan token baru, reload API | Terlaksana | Token lama dijawab `401` pada `04`; hash `.env` berubah (`d075ae06` -> `6d982c32`) |
| Kunci izin berkas kredensial ke mode `600` | Terlaksana | `03` dan `05` menampilkan `-rw-------` untuk `.env`, `mqtt.env`, `mqtt_users.json` |
| Persistensi aturan firewall setelah reboot | Terlaksana | `03` mengembalikan `1` untuk pengecekan persistensi |
| Restore `state.json` dari cadangan | Terlaksana | `03` menampilkan record `control` tanpa `updatedBy: attacker` |
| Verifikasi penolakan ulang | Terlaksana | `04`: `401` untuk token lama, port API ditolak, `CONNACK 5`, dashboard `200` |

Catatan: arsip `state-20261020-061320.tar.gz` terlihat di direktori cadangan
Target Node saat recon verifikasi ulang, tetapi tidak ada artefak yang mencatat
arsip mana yang dipakai restore 20 Oktober. Prosedur restore berchecksum
diverifikasi pada verifikasi ulang di
`docs/blueteam/evidence/verifikasi-ulang/02-c3-backup-restore.log`:
arsip sah lolos `archive-checksum` (4 berkas cocok manifest), arsip yang
dirusak ditolak dengan `data_mtime_unchanged=yes` dan layanan tetap `active`.

### 1.1 Verifikasi Ulang (Bukti: `docs/blueteam/evidence/verifikasi-ulang/`)

Lima belas log berikut adalah keluaran perintah asli dari VM lab pada
verifikasi ulang pukul 11.07-12.19 WIB. Ringkasan lengkap ada di `README.md`
dalam folder bukti tersebut.

| Uji | Hasil nyata | Berkas |
| --- | --- | --- |
| Kontrol C1 (API + MQTT) | `total=6 pass=6 fail=0`, diulang via `127.0.0.1:9000` dan via Nginx `192.168.12.5:80`; diulang lagi setelah rotasi kredensial | `01-c1-live-verification.log`, `14-c1-credential-and-liveness-recheck.log` |
| Backup/restore bergerbang checksum | `PASS archive-checksum`, `PASS restore-content-matches-manifest files=4`; arsip dirusak ditolak, `data_mtime_unchanged=yes` | `02-c3-backup-restore.log` |
| Konektivitas tiga node | 0% loss ke `.5`, `.100`, `.200` | `03-topology-reachability.log` |
| Monitoring Node | `SOC-KEL12-B`, `eth2=192.168.12.200/24`, `eth0` promiscuous tanpa IP | `04-onion-state.log` |
| Rantai deteksi IDS | `snort`, `barnyard2`, `sguild`, `mysqld` berjalan; rule SID 1000002 ada | `05-onion-ids-state.log` |
| Keadaan Target Node | `permitrootlogin no`, `passwordauthentication no`, `maxauthtries 3`; listener `127.0.0.1:9000`; iptables persist; izin kredensial `600`; `health=200` | `06-target-state-recon.log` |
| Unit backup | skrip `root:root` mode 750; `smartcow-backup.timer` `enabled`/`active` | `07-backup-units-after.log` |
| Login kata sandi SSH | ditolak untuk `root`, `sec_admin`, `analyst`; hanya `publickey` diterima | `08-password-login-rejected.log` |
| Query Sguil | CID `6125`/`6127` (26 Okt) dan `6352`/`6356` (verifikasi ulang 11:07:43 dan 11:09:16 WIB) | `09-sguil-alerts.log` |
| Rotasi kredensial MQTT | kredensial lama `rc=3` (`CONNACK 5`), kredensial baru `rc=0` | `10-mqtt-credential-rotation.log` |
| Pemeriksaan dari penyerang | port 22/80/1883 terbuka, `9000` tertutup, API lewat 80 membalas `401` tanpa token | `11-external-port-check.log` |
| Redaksi token | `access.log` menulis `auth=REDACTED`; kunci `.env` terdaftar tanpa nilai | `12-target-redaction-and-env.log` |
| Pemindahan arsip + pemasangan skrip | arsip pindah ke `/var/lib/smartcow/backup` (`root:root` 700, di luar home layanan); backup `Succeeded`; user `smartcow` tidak bisa menulis/membaca/menghapus arsip | `13-backup-relocation-and-deploy.log` |
| Kebijakan SSH efektif | ketiga node hanya menawarkan `publickey`; kata sandi akun tidak berubah | `15-ssh-password-auth-disabled.log` |

Verifikasi ini menguji kontrol Fase 2 (A/B/C) dan kesiapan layanan. Verifikasi
ini **bukan** bukti remediasi struktural Fase 3: pemisahan token sensor/pengelola
(`403`), pembacaan `X-Real-IP` di aplikasi, validasi laju, `limit_req`, dan
access log khusus Nginx tetap belum diterapkan.

### 1.2 Verifikasi Live (14.12-14.30 WIB)

Verifikasi ini dijalankan setelah IP Attacker Node dipulihkan ke
`192.168.12.100/24` (akar masalah: `/etc/rc.local` menulis Netplan DHCP setiap
boot; pool DHCP dipersempit ke `.150-.199`). Bukti: `16`-`22` dan `tangkapan/`
pada folder bukti yang sama.

| Uji | Hasil nyata | Berkas |
| --- | --- | --- |
| Token bocor 20 Oktober untuk telemetri, kontrol, dan tanpa token | ketiganya `HTTP 401` "tulis butuh token valid" | `18-serangan-token-lama.log`, `tangkapan/11` |
| MQTT tanpa kredensial | `CONNACK` mentah `20020005` (return code 5) | idem |
| Validasi `t1=150` dengan token sah | `HTTP 400` "t1 di luar rentang -20.0..70.0" | `19-validasi-api.log`, `tangkapan/13` (baris 400 tergeser) |
| Telemetri normal dan kontrol bertoken | `HTTP 200` keduanya | idem |
| Kontrol tanpa token | `HTTP 401` | idem |
| Deteksi IDS untuk uji live | CID `6600`, `6603`, `6606`, `6609`, `6610`, `6613` pukul 14:22-14:25 WIB dari `.100` | `20-deteksi-sguil.log`, `tangkapan/12` (tiga CID pertama) |
| Blokir sementara `.100` | `HTTP 000`, ping 100% loss; SSH admin tetap; rollback -> `HTTP 200` | `21-kontainmen.log`, `tangkapan/15` |
| Restore `state.json` | hash berkas sama tepat setelah restore; blok `control` identik `739eedf3...f58b55`; `updatedBy` kembali `admin_kel12` | `22-restore.log`, `tangkapan/14` |

Batasan yang tetap dicatat: aturan Snort mencocokkan isi payload (`validMask`
dan `t1`), sehingga payload lain tidak memicu alert walau tetap ditolak `401`;
langkah 5 `restore-state.sh` membaca kontrol tanpa token sehingga `401` memang
sesuai desain; pemisahan token sensor/pengelola (`403`), `X-Real-IP`, validasi
laju, dan `limit_req` tetap belum diterapkan.

---

## 2. Usulan Perbaikan per 20 Oktober 2026 (kondisi kode saat itu)

Kode di `scripts/smartcow-lab/app.py` masih memakai satu `SMARTCOW_TOKEN`,
belum membaca `X-Real-IP`/`X-Forwarded-For`, dan belum punya validasi laju.
`nginx-smartcow.conf` sudah meneruskan header IP tetapi belum memakai
`limit_req` maupun `access_log` khusus.

| No | Usulan | Kondisi kode per 20 Oktober |
| :---: | --- | --- |
| 1 | Pisahkan token sensor dan token pengelola; tolak kontrol dengan token sensor (`403`) | Satu token untuk semua operasi; `403` belum diuji |
| 2 | Catat IP asli klien di aplikasi | Header diteruskan Nginx, tetapi `app.py` mencatat `127.0.0.1` |
| 3 | Tolak lonjakan telemetri (mis. >5 °C dalam 5 detik) | Belum ada |
| 4 | `limit_req` di Nginx | Belum ada |
| 5 | Aktifkan access log Nginx | Belum ada konfigurasi khusus |
| 6 | Rotasi token berkala | Belum ada |

Butir 1-5 sudah diterapkan dan diuji pada verifikasi ulang (§3a).

Contoh patch yang diusulkan pada 20 Oktober (bukan kode yang berjalan saat itu):

```python
def get_client_ip(self):
    real_ip = self.headers.get("X-Real-IP")
    if real_ip:
        return real_ip.strip()
    forwarded_for = self.headers.get("X-Forwarded-For")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return self.client_address[0]
```

```nginx
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;
location /api/ {
    proxy_pass http://127.0.0.1:9000/;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    limit_req zone=api_limit burst=10 nodelay;
    access_log /var/log/nginx/access.log;
}
```

---

## 3. Rencana Pengujian Bila Usulan Diterapkan

| Uji | Kriteria lulus | Status |
| --- | --- | --- |
| Token sensor ke `/control` | `HTTP 403` | Lulus pada verifikasi ulang (`evidence/remediasi/03` A2/A7) |
| IP penyerang tercatat di log aplikasi | Baris log memuat `192.168.12.100` | Lulus pada verifikasi ulang (`07`) |
| Lonjakan suhu 28 -> 41 °C dalam 2 detik | Ditolak dan dicatat | Lulus pada verifikasi ulang; 12 °C/33 ms ditolak `400` (`03` A5) |
| `limit_req` | Permintaan berlebih menerima `503`/`429` | Lulus verifikasi ulang: 58 dari 120 permintaan `429` (`05`) |

---

## 3a. Penerapan dan Hasil Uji (17.12-17.30 WIB)

Bukti: `docs/blueteam/evidence/remediasi/`. Ringkasan:
`docs/blueteam/remediasi.md`.

- Pemisahan peran token diterapkan. Sensor ke kontrol `403`, operator ke
  telemetri `403`, tanpa token `401`, jalur sah `200`. Token tunggal lama
  otomatis tidak berlaku saat dua token berperan diisi.
- `X-Real-IP` dibaca aplikasi; log mencatat `192.168.12.100` dan
  `192.168.12.1`.
- Validasi laju 5 C per 5 detik diterapkan; simulator diubah memakai jalan acak
  halus agar data sah tidak ditolak.
- `limit_req` 180r/m burst 60 dan access log Nginx aktif. Access log versi
  pertama merekam token di query string, lalu format diubah ke
  `$request_method $uri` dan log dipotong.
- Aturan IDS `sid:1000004`/`1000005` ditambahkan agar deteksi tidak bergantung
  isi payload; `sid:1000003` tetap ada.
- 13 uji berjalan pada replika; repositori berisi `test_app_fresh_start.py` (7) dan `test_broker_antireplay.py` (8).

## 4. Kesimpulan

Insiden 20 Oktober ditutup dengan kontrol yang tersedia saat itu: blokir
jaringan, rotasi token, perbaikan izin berkas, dan restore data. Perbaikan
struktural yang dirumuskan di §2 kini sudah diterapkan dan diuji ulang pada
verifikasi ulang (§3a), dengan batasan yang tetap ditulis: aturan IDS baru
bergantung pada `http_inspect`, penulisan sah dari jaringan lab juga memicu
`1000004`, token masih tersimpan di satu `.env`, dan token masih diterima lewat
query string.
