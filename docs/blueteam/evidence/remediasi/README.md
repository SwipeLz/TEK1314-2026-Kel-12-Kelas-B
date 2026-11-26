# Bukti Remediasi dan Uji Ulang

Folder ini memuat log nyata dari penerapan kontrol Fase 3 pada replika Target
Node dan sensor IDS, dijalankan pada pengujian ulang pukul 17.12-17.30 WIB di lab
terisolasi `192.168.12.0/24`.

Salinan di folder ini **byte-identik** dengan berkas di
`Fase 3-s.d minggu15/bukti/remediasi-dan-uji-<stempel>/` (lokal). Semua log
sudah tersanitasi: tidak ada nilai token, tidak ada pola `auth=<hex>`, tidak
ada private key. Pemeriksaan dilakukan otomatis terhadap seluruh berkas di
folder ini sebelum unggah.

| Berkas | Isi |
| --- | --- |
| `01-persiapan-dan-backup.log` | cadangan `/root/backup-phase3-<stempel>`, hash sebelum/sesudah, izin berkas, jumlah baris berubah |
| `02-deploy-dan-konfigurasi.log` | `nginx -t`, status unit, `/health`, journal tanpa galat |
| `03-uji-pemisahan-token-attacker.log` | uji A1-A8 dari Attacker Node `192.168.12.100` |
| `04-uji-pemisahan-token-operator.log` | uji B1-B5 dan B3b dari Workstation `192.168.12.1` |
| `05-uji-rate-limit-nginx.log` | banjir 120 permintaan: 62 lolos, 58 `429` |
| `06-deteksi-ids-payload-agnostic.log` | aturan `1000004`/`1000005`, peta pesan, daftar CID, `1000003` = 0 |
| `07-log-klien-ip-dan-access-log.log` | log aplikasi sebelum/sesudah perbaikan `X-Real-IP`, access log tanpa query |
| `08-status-akhir-dan-persistensi.log` | status unit, hash, keadaan `state.json`, tulisan simulator |
| `09-status-sensor-ids.log` | versi Snort, proses, aturan aktif, alert terakhir |
| `10-pembersihan-kredensial-uji.log` | penghapusan token uji dan berkas sementara setelah pengujian |
| `skrip/` | `uji-attacker.sh`, `check-akhir.sh`, `check-onion.sh` |
| `00-daftar-hash.txt` | SHA256 seluruh berkas di folder ini |

## Hasil ringkas

- Token sensor ke `/control`: `403`. Token operator ke telemetri: `403`.
  Tanpa token: `401`. Jalur sah tetap `200`.
- Lonjakan `+12 C` dalam `33 ms` ditolak `400` dengan pesan
  `t1 melonjak 12.0 C dalam 33 ms (maks 5.0 C per 5000 ms)`.
- Payload tanpa `validMask`/`t1` tetap memicu alert `sid:1000004`
  (CID `6815`, 17.22.51 WIB dari `192.168.12.100`).
- Nama alert sebelum `barnyard2` dimuat ulang tampil sebagai
  `Snort Alert [1:1000004:1]`; setelah muat ulang tampil dengan nama resmi.
- Access log Nginx versi pertama merekam token di query string; log dipotong,
  format diperbaiki menjadi `$request_method $uri`, dan `grep -c "auth="` = 0.

## Batasan

- Aturan baru memakai `http_method`/`http_uri` sehingga bergantung pada
  `http_inspect` port 80.
- `sid:1000005` (`PUT /api/devices/`) belum pernah memicu alert pada sesi ini;
  hanya lolos `snort -T`.
- Penulisan sah dari jaringan lab juga memicu `1000004`; belum ada pengecualian
  per host.
- Token masih berada di satu berkas `.env`; yang dipisahkan adalah perannya,
  bukan lokasi penyimpanan.
- Reboot Target Node tidak dilakukan pada sesi ini; persistensi diverifikasi
  lewat berkas dan status `enabled`.
- Bukti berbentuk log perintah, bukan tangkapan layar konsol.
