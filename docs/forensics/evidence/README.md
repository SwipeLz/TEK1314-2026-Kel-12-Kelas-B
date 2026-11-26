# Bukti Forensik Insiden 2026-10-20 (salinan siap unggah)

Folder ini memuat **salinan tersanitasi** dari bukti mentah yang disimpan
lokal di `Fase 3-s.d minggu15/bukti/`. Bukti mentah tidak pernah diunggah.

## Perlakuan sanitasi

- `00` sampai `05` dikonversi dari UTF-16LE ke UTF-8 dan nilai token API
  diredaksi menjadi `sc-[REDACTED]`.
- `incident-target.pcap` memuat token pada URL kedua request. Pada salinan ini
  token diganti placeholder dengan panjang sama (35 karakter) dan checksum TCP
  dihitung ulang. Panjang frame dan jumlah paket (20) tidak berubah.
- `06-daftar-hash.txt` mencantumkan hash salinan **dan** hash berkas asli.

## Status tangkapan layar

Folder ini hanya memuat tangkapan yang terkait insiden 20 Oktober. Lima
tangkapan verifikasi live pada pengujian ulang (`11`-`15`) ada di
`docs/blueteam/evidence/verifikasi-ulang/tangkapan/`.

| Berkas | Status | Catatan |
| --- | --- | --- |
| `02-deteksi-sguil-security-onion-wib.png` | Terverifikasi, 26 Okt 2026 | Sguil WIB, alert `5.6125` (SMARTCOW-HTTP) dan `5.6127` (SMARTCOW-MQTT). Ini verifikasi monitoring lanjutan, **bukan** alert drill 20 Oktober. Panel packet-data dipotong karena memuat token. |
| `03-analisis-paket-wireshark-pcap.png` | Terverifikasi sebagian | Wireshark membuka `incident-target.pcap` (20 paket, 17:16:59). Panel hex dan data diblok hitam karena memuat token. Latar belakang Sguil berasal dari 26 Oktober. |

Tangkapan `01`, `04`, `05`, `06`, dan `07` **tidak disertakan** karena tidak
terverifikasi (keluaran skrip, bukan sesi terminal nyata) dan memuat token
serta kata sandi. Berkas aslinya tetap disimpan di `dokumentasi-screenshot/`.

## Isi bukti teks

| Berkas | Isi |
| --- | --- |
| `00-pre-incident-state.txt` | Token (diredaksi), izin berkas, hash berkas, jumlah baris log, aturan firewall |
| `01-attack-output.txt` | Keluaran langkah serangan, termasuk kegagalan `pkill` di sisi penyerang dan PCAP penyerang yang kosong (24 byte) |
| `02-detection-output.txt` | Snapshot `state.json` dengan `updatedBy: attacker` |
| `03-response-output.txt` | Containment, eradikasi, recovery |
| `04-verification-output.txt` | Pengulangan serangan: `401`, port API ditolak, `CONNACK 5`, dashboard `200` |
| `05-post-incident-state.txt` | Keadaan akhir, hash berkas, access log |
| `incident-target.pcap` | Rekaman target, 20 paket, dua sesi HTTP PUT |
| `pcap-analysis-summary.txt` | Ringkasan 20 paket |
| `06-daftar-hash.txt` | Manifest salinan dan asli |
