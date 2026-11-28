# Presentasi Evaluasi Akhir Proyek PBL Fase 3 (Minggu 15)

Berkas tayangan dan naskah untuk evaluasi akhir PBL Keamanan Siber TEK1314
Kelompok 12 Kelas B.

* **Slide**: [slides.pdf](slides.pdf)
* **Sumber tayangan**: [build_slides.py](build_slides.py) (ReportLab, font Calibri/Consolas dari Windows)
* **Naskah lisan**: [naskah-presentasi-minggu15.md](naskah-presentasi-minggu15.md)
* **Format**: PDF 16:9 (1280 x 720 pt), 8 halaman
* **Tipografi**: Calibri; Consolas untuk hash
* **Warna**: hijau gelap `#102D28`/`#18352F`, mint `#BDE9D1`, pale `#EAF4EE`

**Status**: draf terkoreksi, dirender ulang pada verifikasi ulang (uji live
14.22-14.30 WIB dan remediasi 17.12-17.30 WIB). Presentasi formal Minggu 15
belum dilaksanakan; video demo belum ada.

Hash terbaru: `slides.pdf` `3020477e...cd9a` (8 halaman, 1280x720 pt).
Manifest lengkap (PDF, sumber, naskah, 8 pratinjau) ada di
[00-daftar-hash.txt](00-daftar-hash.txt).

---

## Perubahan dari Versi Lama

Versi lama memuat klaim yang tidak cocok dengan bukti. Versi ini memperbaiki:

| Sebelum | Sesudah |
| --- | --- |
| Target menjalankan Mosquitto | Target menjalankan `broker.py`; Mosquitto tidak tersedia offline |
| Attacker Kali Linux | Attacker Cisco CyberOps LabVM (Ubuntu 22.04) |
| Insiden `INC-20261026-01` | `INC-20261020-KEL12`; Sguil 26 Oktober dipisahkan sebagai verifikasi monitoring |
| `curl/7.88.1` | `curl/7.81.0` (sesuai PCAP) |
| `nftables` | `iptables` |
| `X-Real-IP`, token split, rate limit "diterapkan" | Ditandai belum diterapkan pada render pengujian ulang pukul 14.30; render 17.35 menandainya diterapkan setelah uji ulang |
| `403 Forbidden` diuji | Tidak pernah diuji pada 20 Oktober; klaim dicabut, lalu diterbitkan ulang setelah pengujian ulang pukul 17.20 WIB |
| Hash SHA-256 terpotong | Ditulis utuh dalam satu baris |
| Hanya 26 Oktober sebagai bukti sensor | Ditambah pengujian ulang pukul 11:07 dan 11:09 WIB (alert `6352`/`6356`) |
| Video/presentasi "selesai" | Ditandai belum ada/belum dilaksanakan |

---

## Render Ulang Kedua (Remediasi Diterapkan, 17.35 WIB)

Isi yang berubah pada render ini, hanya slide 1, 6, 7, dan 8; slide 2-5
dibuktikan identik piksel-per-piksel dengan PDF sebelumnya:

| Slide | Sebelum | Sesudah |
| --- | --- | --- |
| 1 | "yang belum diterapkan" | "yang masih terbuka" |
| 6 | Kolom "BELUM DITERAPKAN": token terpisah, `X-Real-IP`, validasi laju, `limit_req` | Kolom "DITERAPKAN 17.12-17.30 WIB" berisi hasil uji: `403` silang peran, log IP asli, `400` lonjakan, `429` 58/120, IDS `1000004` 14 alert |
| 7 | Batasan saja | Ditambah baris hasil uji remediasi (`403`, `400`, `429`) |
| 8 | "Remediasi struktural" masih di daftar belum selesai | Diganti sisa celah: video, presentasi, commit/push, token satu `.env`, ketergantungan `http_inspect`, false positive penulisan sah |

Catatan jujur yang tetap ada: aturan IDS baru memakai `http_method`/`http_uri`
sehingga bergantung pada `http_inspect`, dan penulisan sah dari jaringan lab
juga memicu `1000004`.

---

## Koreksi Hasil Uji Live

Render ulang memakai `build_slides.py`; isi yang berubah:

| Slide | Sebelum | Sesudah |
| --- | --- | --- |
| 1 | Status tanpa tanggal verifikasi | Menyebut uji live pada verifikasi ulang tercatat |
| 2 | IP attacker hanya statis | Menyebut pemulihan `.100` dan persistensi setelah reboot |
| 3 | Hanya bukti 20 Oktober | Ditambah uji token lama pada verifikasi ulang: `HTTP 401` |
| 4 | "lima tangkapan tidak terverifikasi" | Tangkapan `11`-`15` terverifikasi; `01`/`04`-`07` tetap tidak dipakai |
| 5 | "Tiga waktu berbeda" | "Empat waktu berbeda"; ditambah alert live `6600`-`6613` 14.22-14.25 WIB |
| 6 | Hanya kontrol 20 Oktober | Ditambah uji blokir sementara `.100` dan rollback `200` |
| 7 | Hash-match 20 Oktober tidak terbukti | Ditambah bukti hash blok `control` pada verifikasi ulang dan uji blokir |
| 8 | Kesimpulan tanpa uji live | Ditambah ringkasan hasil uji live dan status tangkapan |

Batasan yang tetap ditampilkan pada render 17.35: penulisan sah dari jaringan
lab juga memicu `1000004`, aturan bergantung `http_inspect`, token masih di satu
`.env`, serta video/presentasi/commit/push belum ada. `403` sudah diuji dan
ditampilkan sebagai hasil, bukan batasan.

---

## Membangun Ulang dan Verifikasi

```bash
python build_slides.py slides.pdf
```

- Hasil: 8 halaman, 1280 x 720 pt, judul PDF "verifikasi ulang".
- SHA-256 `slides.pdf` saat ini: `3020477e8eef8a03651d351377d6542710bb2af59d7d3c27b360803185cacd9a`. ReportLab menulis `CreationDate`, jadi render ulang menghasilkan hash berbeda; yang wajib sama adalah jumlah halaman, ukuran, dan isi teks.
- Pratinjau `preview/slide-01.png` sampai `slide-08.png` dihasilkan dari PDF yang sama dengan PyMuPDF (72 dpi).
- Salinan identik ada di folder kerja lokal sebagai `COSTMOSYS-Kel12-Minggu15-Final.pdf` (hash sama); berkas itu bukan bagian paket unggah.

---

## Pratinjau

### Slide 01: Judul dan Fokus
![Slide 01](preview/slide-01.png)

### Slide 02: Arsitektur dan Lingkungan Lab
![Slide 02](preview/slide-02.png)

### Slide 03: Vektor Serangan (Red Team)
![Slide 03](preview/slide-03.png)

### Slide 04: Dampak dan Integritas Bukti
![Slide 04](preview/slide-04.png)

### Slide 05: Deteksi dan Empat Waktu Berbeda (Blue Team)
![Slide 05](preview/slide-05.png)

### Slide 06: Yang Terlaksana dan Yang Masih Usulan
![Slide 06](preview/slide-06.png)

### Slide 07: Pemulihan dan Batas Bukti
![Slide 07](preview/slide-07.png)

### Slide 08: Yang Terbukti dan Yang Masih Terbuka
![Slide 08](preview/slide-08.png)
