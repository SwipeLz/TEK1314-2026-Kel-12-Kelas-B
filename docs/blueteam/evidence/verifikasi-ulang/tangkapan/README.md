# Tangkapan Konsol Terverifikasi Verifikasi Ulang

Lima tangkapan asli dari sesi verifikasi live pukul 14.11-14.30 WIB. Salinan
ini identik byte-per-byte dengan berkas mentah di
`dokumentasi-screenshot/` (lokal). Tidak ada token, kata sandi, atau metadata
teks di dalam PNG; pemeriksaan piksel dan chunk dilakukan pada verifikasi ulang.

| Berkas | Waktu | Isi | SHA-256 |
| --- | --- | --- | --- |
| `11-serangan-live-dan-mqtt-attacker.png` | 14:25:22 WIB | Attacker `.100`: token lama -> `HTTP 401`; MQTT tanpa kredensial -> `CONNACK 20020005` (kode 5) | `b6c575d8676997a9cac4489d8a1ac861e4083e8e006f8ed7d3c04dd67bbedf62` |
| `12-sguil-alert-live-security-onion.png` | 14:24 WIB (panel) | Query `securityonion_db`: tiga baris alert `1000003`/`1000002` pukul 14:22-14:22:50 WIB | `7ca692e8a682d60ca440dd51dae7eb4a4c74117dc7e0d429e85f70316a653f8a` |
| `13-uji-validasi-api-target.png` | 14:27 WIB | Target `.5`: `200` normal, `401` tanpa token, `200` kontrol bertoken; detail `400` langkah 1 terlihat sebagai `invalid payload` | `f03af7943bf797441b595bd6fc47c9167c1440f8d22b552d25a8d5e7717f3ead` |
| `14-integritas-kontrol-setelah-restore.png` | 14:30 WIB | Blok `control` aktif = cadangan (`739eedf3...f58b55`), `updatedBy` `admin_kel12` | `5a5bd30823a6b7d405bb57d1b8cc3781717439ec030b33e0bb79ac4a9712ff39` |
| `15-penahanan-sementara-dan-blokir.png` | 14:30:38 WIB | Saat `.100` di-DROP: `HTTP 000` + ping 100% loss; rollback -> `200` | `1ed87164c4dd06c5d33cf752780eaad4b691461224d140d8cc08105ee9179eca` |

Catatan: baris `HTTP 400` pada tangkapan `13` tergeser ke atas layar, sehingga
nilai `400` dan pesan rentang dirujuk dari `19-validasi-api.log`.
Tangkapan `12` hanya memuat tiga CID pertama; enam CID lengkap ada di
`20-deteksi-sguil.log`. Hash di atas juga tercatat di
`../00-daftar-hash.txt`.
