# Presentasi Akhir PBL Fase 3 (Minggu 15)

Slide dan naskah presentasi akhir PBL Keamanan Siber TEK1314 Kelompok 12
Kelas B.

* **Slide**: [slides.pdf](slides.pdf), 13 slide 16:9
* **Sumber**: [build_slides.py](build_slides.py) (python-pptx; PDF diekspor lewat Microsoft PowerPoint)
* **Naskah lisan**: [naskah-presentasi-minggu15.md](naskah-presentasi-minggu15.md)
* **Manifest hash**: [00-daftar-hash.txt](00-daftar-hash.txt)

## Isi Slide

| No | Judul |
| :---: | --- |
| 1 | Keamanan Replika COSTMOSYS |
| 2 | Perjalanan Fase 1 sampai Fase 3 |
| 3 | Arsitektur Replika dan Lab |
| 4 | Hasil Sebelum dan Sesudah Hardening |
| 5 | Bukti RT-01 dan RT-02 |
| 6 | Bukti RT-03 dan RT-04 |
| 7 | Serangan dengan Token API yang Bocor |
| 8 | Deteksi dan Forensik |
| 9 | Menutup Celah yang Dipakai Penyerang |
| 10 | Pemulihan dan Uji Ulang |
| 11 | Kendala dan Solusi |
| 12 | Kesimpulan dan Rekomendasi |
| 13 | Terima Kasih (tautan repositori dapat diklik) |

Slide 5 dan 6 memakai potongan tangkapan layar dari `docs/redteam/evidence/`;
berkas aslinya tidak diubah.

## Membangun Ulang

```bash
python build_slides.py slides.pptx slides.pdf
```

Butuh Windows dengan Microsoft PowerPoint, `python-pptx`, `Pillow`, dan
`pywin32`. Berkas `.pptx` dipakai untuk impor ke Canva dan tidak disimpan di
repositori. Pratinjau `preview/slide-01.png` sampai `slide-13.png` dihasilkan
dari `slides.pdf` dengan PyMuPDF (72 dpi). Ekspor PowerPoint menulis metadata
waktu, jadi hash PDF berubah setiap render.

## Pratinjau

![Slide 01](preview/slide-01.png)
![Slide 02](preview/slide-02.png)
![Slide 03](preview/slide-03.png)
![Slide 04](preview/slide-04.png)
![Slide 05](preview/slide-05.png)
![Slide 06](preview/slide-06.png)
![Slide 07](preview/slide-07.png)
![Slide 08](preview/slide-08.png)
![Slide 09](preview/slide-09.png)
![Slide 10](preview/slide-10.png)
![Slide 11](preview/slide-11.png)
![Slide 12](preview/slide-12.png)
![Slide 13](preview/slide-13.png)
