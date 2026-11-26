# Laporan Analisis Forensik Jaringan dan Bukti Sistem

Dokumen ini menganalisis `incident-target.pcap` dan artefak host Target Node
(`192.168.12.5`) untuk insiden `INC-20261020-KEL12`. Seluruh angka di bawah
diambil langsung dari berkas bukti, bukan dari perkiraan.

---

## 1. Identitas dan Rantai Bukti

| Atribut | Nilai |
| --- | --- |
| **Berkas** | `incident-target.pcap` |
| **Ukuran / paket** | 2.722 byte, 20 paket |
| **SHA-256 asli** | `1d789bbeeafcf5f72eacdc5c484add02d42e6991dc1de348ad437453366bc810` |
| **Salinan tersanitasi** | `incident-target.pcap` di folder ini; token di payload diganti placeholder 35 karakter dan checksum TCP dihitung ulang |
| **Akuisisi** | `tcpdump` pada antarmuka target |
| **Waktu paket** | 20 Oktober 2026, 17:16:59 WIB (10:16:59 UTC) |
| **Penyimpanan asli** | `Fase 3-s.d minggu15/bukti/` (lokal, tidak diunggah) |
| **Manifest** | `06-daftar-hash.txt` (hash salinan dan hash asli) |

Catatan integritas: hash dihitung ulang saat audit dan cocok dengan manifest.
Salinan tersanitasi sengaja berbeda dari aslinya; hash asli tetap dicantumkan
agar perbedaan itu dapat diaudit, bukan disembunyikan.

---

## 2. Rekonstruksi Dua Aliran TCP

Kedua sesi berasal dari `192.168.12.100` ke `192.168.12.5:80` dan selesai
dalam 12 milidetik.

### 2.1 Aliran 1: Injeksi Telemetri (paket #1-#10)

- `192.168.12.100:60648 -> 192.168.12.5:80`
- Paket #1-#3: handshake SYN, SYN-ACK, ACK.
- **Paket #4**, request 335 byte:
  ```
  PUT /api/devices/cow-sprinkler-01/telemetry/latest?auth=sc-[REDACTED] HTTP/1.1
  Host: 192.168.12.5
  User-Agent: curl/7.81.0
  Content-Type: application/json
  Content-Length: 120

  {"t1":41,"t2":41,"t3":41,"t4":41,"t5":41,"t6":41,"h1":90,"h2":90,"h3":90,"h4":90,"avg":41,"validCount":6,"validMask":63}
  ```
- **Paket #6**, respons 219 byte, `HTTP/1.1 200 OK`, `Content-Length: 72`,
  body `{"ok": true, "path": "/devices/cow-sprinkler-01/telemetry/latest"}`.
- Paket #7-#10: ACK dan FIN.

### 2.2 Aliran 2: Perintah Kontrol (paket #11-#20)

- `192.168.12.100:60664 -> 192.168.12.5:80`
- Paket #11-#13: handshake.
- **Paket #14**, request 262 byte:
  ```
  PUT /api/devices/cow-sprinkler-01/control?auth=sc-[REDACTED] HTTP/1.1
  Host: 192.168.12.5
  User-Agent: curl/7.81.0
  Content-Type: application/json
  Content-Length: 57

  {"mode":"manual","manualSsr":"on","updatedBy":"attacker"}
  ```
- **Paket #16**, respons 210 byte, `HTTP/1.1 200 OK`, `Content-Length: 63`,
  body `{"ok": true, "path": "/devices/cow-sprinkler-01/control"}`.
- Paket #17-#20: ACK dan FIN.

Kedelapan paket respons dari target memiliki checksum TCP yang tidak valid di
berkas capture; pola ini konsisten dengan checksum offloading pada VM saat
perekaman, dan bukan kerusakan berkas.

---

## 3. Korelasi dengan Artefak Host

### 3.1 Log aplikasi (`/home/smartcow-lab/logs/access.log`)

```
2026-10-20T17:17:55+07:00 denied PUT /devices/cow-sprinkler-01/telemetry/latest?auth=sc-[REDACTED] tanpa token
2026-10-20T17:17:55+07:00 http 127.0.0.1 "PUT /devices/cow-sprinkler-01/telemetry/latest?auth=REDACTED HTTP/1.1" 401 -
2026-10-20T17:17:57+07:00 denied PUT /devices/cow-sprinkler-01/telemetry/latest?auth=sc-[REDACTED] tanpa token
```

Tiga hal yang dapat dibuktikan dari log ini:

1. Semua request tercatat sebagai `127.0.0.1` karena Nginx meneruskan ke
   backend loopback dan aplikasi tidak membaca header IP klien.
2. Parameter `auth` pada baris `http` diredaksi menjadi `REDACTED`.
3. Baris `denied` masih memuat nilai token di query string. Redaksi belum
   lengkap pada jalur ini.

### 3.2 Berkas status (`data/state.json`)

- Saat analisis: `control.updatedAt = 2026-10-20T17:15:42+07:00`,
  `updatedBy: attacker`, `telemetry.latest.ts = 2026-10-20T17:16:25+07:00`.
- Setelah recovery: `control.updatedAt = 2026-10-20T13:38:29+07:00`, tanpa
  `updatedBy: attacker`, telemetri sekitar 28 °C.

### 3.3 Log Nginx dan log aplikasi `/var/log/smartcow/app.log`

Tidak ada artefak untuk path tersebut di repositori. Karena itu laporan ini
tidak mengutip isinya. Log yang tersedia adalah log aplikasi di
`/home/smartcow-lab/logs/access.log`.

---

## 4. Temuan

1. **Token statis tunggal** memberi hak tulis telemetri sekaligus kontrol
   aktuator. Satu token bocor cukup untuk dua aksi.
2. **Validasi rentang** menerima 41 °C dan 90% karena masih di dalam batas
   aplikasi; tidak ada validasi laju atau konsistensi antar-sensor.
3. **Titik buta alamat klien**: tanpa `X-Forwarded-For` di aplikasi, alamat
   penyerang hanya terbukti dari PCAP.
4. **Redaksi token belum menyeluruh**: baris `denied` masih memuat token.

---

## 5. Deteksi Security Onion 26 Oktober 2026 (Terpisah)

Tangkapan `02-deteksi-sguil-security-onion-wib.png` mencatat alert `5.6125`
(SMARTCOW-HTTP) pukul 17:40:29 dan `5.6127` (SMARTCOW-MQTT) pukul 17:40:47,
dengan endpoint `.json` dan token yang berbeda dari PCAP 20 Oktober. Ini
adalah verifikasi monitoring lanjutan setelah zona waktu Security Onion
disetel ke WIB, bukan alert untuk drill 20 Oktober. Keduanya tidak boleh
digabung menjadi satu kronologi.

Pengujian ulang pukul 11:07:43 dan 11:09:16 WIB
(event `6352` dan `6356`) memicu signature `SMARTCOW-HTTP` dan
`SMARTCOW-MQTT` yang sama. Ini menunjukkan sensor mendeteksi pola serangan
tersebut saat aktif; yang tidak pernah ada tetap alert untuk jendela drill
20 Oktober. Bukti: `docs/blueteam/evidence/verifikasi-ulang/09-sguil-alerts.log`.

---

## 6. Keterbatasan

- PCAP sisi penyerang kosong (24 byte); hanya rekaman target yang tersedia.
- Selisih jam antar-VM belum diuji; `state.json` mencatat 17:15:42 sementara
  paket bertanda 17:16:59.
- Tidak ada log Nginx terpusat; korelasi bergantung pada log aplikasi.
- Tangkapan 01, 04, 05, 06, 07 tidak terverifikasi dan tidak dipakai.
