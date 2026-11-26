# Remediasi Diterapkan pada Replika

**Kelompok 12 | TEK1314 - PBL Keamanan Siber | Skenario 10: IoT Protocol Guardian**  
**Fase 3 (Minggu 12-15): tahap Respons dan Verifikasi Purple Team Loop**

Ringkasan kontrol yang benar-benar diterapkan pada replika Target Node dan
sensor IDS, beserta hasil uji ulang. Insiden yang dianalisis tetap
`INC-20261020-KEL12` (20 Oktober 2026); tidak ada bukti 20 Oktober yang diubah.

Bukti perintah: `docs/blueteam/evidence/remediasi/`.
Dokumen rinci versi lokal: `09-Remediasi-Diterapkan-dan-Uji-<stempel>.md`.

---

## Kontrol yang diterapkan

| Kontrol | Perubahan | Hasil uji |
| --- | --- | --- |
| Pemisahan peran token | `SMARTCOW_SENSOR_TOKEN` (telemetri) dan `SMARTCOW_OPERATOR_TOKEN` (kontrol, admin); `SMARTCOW_TOKEN` tunggal hanya berlaku bila keduanya kosong | sensor→kontrol `403`; operator→telemetri `403`; tanpa token `401`; jalur sah `200` |
| Pencatatan IP klien | `app.py` membaca `X-Real-IP` dengan validasi pola dan fallback | log aplikasi mencatat `192.168.12.100` dan `192.168.12.1`, bukan lagi `127.0.0.1` |
| Validasi laju telemetri | tolak perubahan `t1`-`t6`/`avg` > 5 C dalam 5 detik | lonjakan 12 C dalam 33 ms ditolak `400` dan dicatat `rejected` |
| Pembatas laju Nginx | `limit_req_zone` 180r/m, `burst=60 nodelay`, status `429` | 120 permintaan: 62 lolos, 58 `429` |
| Access log Nginx | `/var/log/nginx/smartcow-access.log`, format `$request_method $uri` | tidak memuat query string maupun token |
| Deteksi IDS tidak bergantung payload | `sid:1000004` (`PUT` path perangkat) dan `sid:1000005` (`PUT /api/devices/`) | 14 alert sejak 17.00 WIB, termasuk payload tanpa `validMask`/`t1`; `sid:1000003` = 0 pada jendela uji |

Perubahan kode diterapkan pada replika (VM); berkas kode tersebut tidak disertakan
dalam paket ini, sehingga kode di repositori pada push ini tetap versi Fase 1–2.
Uji unit pada replika: 13 uji berstatus `OK` (7 uji lama + 6 uji baru).

---

## Cadangan dan pemulihan

Sebelum perubahan, seluruh berkas disalin ke
`/root/backup-phase3-<stempel>` (root, `700`): `app.py`, `simulator.py`,
`.env`, `nginx.conf`, `smartcow-api.service`, aturan Snort, dan `snort.conf`.
Hash tercatat pada log `01`. Rollback cukup menyalin kembali berkas cadangan
dan menjalankan `systemctl restart smartcow-api smartcow-sim` serta
`systemctl reload nginx`.

---

## Temuan samping yang diperbaiki

Access log Nginx versi pertama merekam token karena token dikirim di query
`?auth=...`. Format diubah menjadi `$request_method $uri`, Nginx di-`reload`,
log yang memuat token dipotong, dan salinan tersanitasi disimpan di
`/root/backup-phase3-<stempel>/access-log-tersanitasi-1.txt` (root, `600`).
Uji ulang: `grep -c "auth="` pada access log = 0.

---

## Batasan yang diakui

- Aturan IDS baru bergantung pada `http_inspect` untuk port 80.
- `sid:1000005` (`PUT /api/devices/`) belum pernah memicu alert karena uji
  memakai jalur `/devices/`; aturan itu hanya lolos `snort -T`.
- Penulisan sah dari jaringan lab juga memicu `1000004`; belum ada pengecualian
  per host atau `threshold`.
- Token masih tersimpan dalam satu berkas `.env`; peran dipisahkan, lokasi
  penyimpanan rahasia belum.
- Token masih diterima lewat query string; header `Authorization: Bearer`
  didukung dan dianjurkan untuk klien baru.
- Reboot Target Node tidak dilakukan pada sesi ini; persistensi dibuktikan
  lewat berkas di disk dan status `enabled` unit.
- Dashboard diuji dengan `curl` (`200`), bukan sesi peramban.
- Video demo, presentasi formal, commit, dan push belum dilaksanakan.
