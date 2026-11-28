import os
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

F = r"C:\Windows\Fonts"
pdfmetrics.registerFont(TTFont("Calibri", os.path.join(F, "calibri.ttf")))
pdfmetrics.registerFont(TTFont("Calibri-Bold", os.path.join(F, "calibrib.ttf")))
pdfmetrics.registerFont(TTFont("Consolas", os.path.join(F, "consola.ttf")))

BG = HexColor("#102D28"); PANEL = HexColor("#18352F")
MINT = HexColor("#BDE9D1"); PALE = HexColor("#EAF4EE")
WHITE = HexColor("#FFFFFF"); MUTED = HexColor("#D5E4DC")
W, H = 1280, 720

def bg(c, panel=False):
    c.setFillColor(BG); c.rect(0, 0, W, H, fill=1, stroke=0)
    if panel:
        c.setFillColor(PANEL); c.roundRect(40, 96, W-80, H-206, 10, fill=1, stroke=0)
    c.setFillColor(MINT); c.rect(0, H-8, W, 8, fill=1, stroke=0)

def header(c, section, title, subtitle=None):
    bg(c, panel=True)
    c.setFont("Calibri-Bold", 12); c.setFillColor(MINT)
    c.drawString(40, H-42, section.upper())
    c.setFont("Calibri-Bold", 30); c.setFillColor(WHITE)
    c.drawString(40, H-84, title)
    if subtitle:
        c.setFont("Calibri", 14); c.setFillColor(MUTED)
        c.drawString(40, H-110, subtitle)

def footer(c, n, source):
    c.setStrokeColor(HexColor("#2B4A44")); c.setLineWidth(1)
    c.line(40, 56, W-40, 56)
    c.setFont("Calibri", 8.5); c.setFillColor(MUTED)
    c.drawString(40, 40, "Sumber: " + source)
    c.setFont("Calibri-Bold", 10); c.setFillColor(MINT)
    c.drawRightString(W-40, 40, f"{n:02d} / 08")

def col(c, x, y, w, heading, bullets, body_size=14.5, lead=20.5, gap=14):
    c.setFont("Calibri-Bold", 16); c.setFillColor(MINT)
    c.drawString(x, y, heading)
    y -= 24
    c.setFont("Calibri", body_size); c.setFillColor(WHITE)
    for b in bullets:
        b = b.replace("`", "")
        lines = simpleSplit(b, "Calibri", body_size, w-18)
        c.setFillColor(MINT); c.drawString(x, y-1, "•")
        c.setFillColor(WHITE)
        for i, ln in enumerate(lines):
            c.drawString(x+16, y, ln); y -= lead
        y -= gap
    return y

def code(c, x, y, text, size=9.5, color=PALE):
    c.setFont("Consolas", size); c.setFillColor(color)
    c.drawString(x, y, text)

def note(c, text):
    text = text.replace("`", "")
    c.setFillColor(HexColor("#14332D")); c.roundRect(60, 116, W-120, 78, 8, fill=1, stroke=0)
    c.setFillColor(MINT); c.rect(60, 116, 6, 78, fill=1, stroke=0)
    c.setFont("Calibri", 12.5); c.setFillColor(PALE)
    lines = simpleSplit(text, "Calibri", 12.5, W-200)
    y = 116 + 78 - 26
    for ln in lines[:2]:
        c.drawString(84, y, ln); y -= 18

def slide1(c):
    bg(c)
    c.setFillColor(MINT); c.rect(0, 0, 14, H, fill=1, stroke=0)
    c.setFont("Calibri-Bold", 13); c.setFillColor(MINT)
    c.drawString(70, H-70, "TEK1314 / KELOMPOK 12 B / PRESENTASI AKHIR FASE 3 · MINGGU 15")
    c.setFont("Calibri-Bold", 44); c.setFillColor(WHITE)
    c.drawString(70, H-150, "Evaluasi Akhir Keamanan")
    c.drawString(70, H-198, "Sistem COSTMOSYS")
    c.setFont("Calibri", 20); c.setFillColor(MUTED)
    c.drawString(70, H-238, "Simulasi Serangan, Forensik PCAP, dan Incident Response NIST SP 800-61r2")
    c.setStrokeColor(HexColor("#2B4A44")); c.line(70, H-262, W-70, H-262)
    c.setFont("Calibri-Bold", 14); c.setFillColor(MINT)
    c.drawString(70, H-292, "FOKUS EVALUASI")
    c.setFont("Calibri", 13); c.setFillColor(WHITE)
    y = H-320
    for t in ["Insiden drill 20 Oktober 2026 pada replika lab terisolasi, bukan sistem mitra.",
              "Bukti yang dapat ditunjuk: PCAP 20 paket, keluaran perintah, log, dan manifest hash.",
              "Pemisahan tegas antara yang terlaksana, yang masih terbuka, dan yang belum ada."]:
        c.drawString(70, y, "•"); c.drawString(90, y, t); y -= 24
    c.setStrokeColor(HexColor("#2B4A44")); c.line(70, 132, W-70, 132)
    for x, name, nim, role in [(70, "Thevan Erlangga", "J0404241073", "Lead Team"),
                               (470, "Muhamad Akhdan Ramadhan", "J0404241102", "Red Team"),
                               (900, "Fachri Abyasa Tarid", "J0404241136", "Blue Team")]:
        c.setFont("Calibri-Bold", 16); c.setFillColor(WHITE); c.drawString(x, 100, name)
        c.setFont("Calibri", 12); c.setFillColor(MINT); c.drawString(x, 82, f"{nim} · {role}")
    c.setFont("Calibri", 10); c.setFillColor(MUTED)
    c.drawString(70, 44, "Status: dikoreksi terhadap bukti; uji live dan video demo sudah tersedia (tautan di docs/video-demo/video_demo.md).")
    c.drawRightString(W-70, 44, "01 / 08")

def slide2(c):
    header(c, "Ruang lingkup & topologi", "Arsitektur COSTMOSYS dan Lingkungan Lab",
           "Tiga node pada subnet 192.168.12.0/24, data dummy, terisolasi")
    col(c, 60, H-150, 560, "SISTEM COSTMOSYS", [
        "Sensor: 6 suhu DS18B20 dan 4 kelembapan DHT22; agregasi THI memicu sprinkler otomatis.",
        "Aktuator: solenoid 220V melalui relay solid-state.",
        "Backend replika: Python `app.py` (REST) di loopback 127.0.0.1:9000, di belakang Nginx port 80.",
        "Broker MQTT: `broker.py` (replika Python). Mosquitto tidak tersedia di lab offline.",
        "Dashboard dilayani langsung dari `app.py`, bukan `index.html` terpisah.",
    ], body_size=14.5, lead=20.5, gap=14)
    col(c, 660, H-150, 560, "NODE PENGUJIAN", [
        "Target Node `192.168.12.5`: Arch Linux, Nginx, app.py, broker.py, simulator.py.",
        "Attacker Node `192.168.12.100`: Cisco CyberOps LabVM (Ubuntu 22.04), statis dan bertahan setelah reboot (dipulihkan pada verifikasi ulang).",
        "Monitoring `192.168.12.200`: Security Onion (Snort, Sguil) dengan zona waktu WIB.",
        "Tidak ada akses internet; seluruh data sintetis.",
    ], body_size=14.5, lead=20.5, gap=14)
    note(c, "Seluruh node adalah VM lab terisolasi; tidak ada koneksi ke Firebase asli atau perangkat mitra. Drift IP .3 pada pengujian ulang pagi berasal dari `rc.local` dan sudah diperbaiki.")
    footer(c, 2, "docs/design/ip_plan.md, scripts/smartcow-lab/, LOGBOOK.md")

def slide3(c):
    header(c, "Red team · vektor serangan", "Eksploitasi Otorisasi API COSTMOSYS",
           "Satu token statis untuk telemetri dan kontrol aktuator")
    col(c, 60, H-150, 560, "DUA LANGKAH SERANGAN", [
        "Token API statis bocor di luar server; aplikasi memakai satu `SMARTCOW_TOKEN` untuk semua operasi.",
        "PUT telemetri: t1-t6 = 41 °C, h1-h4 = 90% -> `HTTP 200 OK`.",
        "PUT kontrol: `{\"mode\":\"manual\",\"manualSsr\":\"on\",\"updatedBy\":\"attacker\"}` -> `HTTP 200 OK`.",
        "Publish MQTT tanpa kredensial ditolak `CONNACK 5` (dua percobaan).",
        "Uji live pada verifikasi ulang: token lama untuk telemetri dan kontrol ditolak `HTTP 401`.",
    ], body_size=14.5, lead=20.5, gap=14)
    col(c, 660, H-150, 560, "BUKTI PAKET", [
        "Paket #4: request 335 byte, `User-Agent: curl/7.81.0`, `Content-Length: 120`.",
        "Paket #6: `HTTP/1.1 200 OK`, `Content-Length: 72`.",
        "Paket #14: request 262 byte, `Content-Length: 57`.",
        "Paket #16: `HTTP/1.1 200 OK`, `Content-Length: 63`.",
        "Token terlihat pada URL dan sudah diredaksi di salinan repo.",
    ], body_size=14.5, lead=20.5, gap=14)
    note(c, "Kedua request diterima 200 OK; tidak ada kontrol otorisasi yang membedakan token sensor dan token pengelola.")
    footer(c, 3, "incident-target.pcap, pcap-analysis-summary.txt, 01-attack-output.txt")

def slide4(c):
    header(c, "Red team · dampak & bukti", "Dampak Operasional dan Integritas Bukti",
           "PCAP target utuh; bukti penyerang kosong; tangkapan 01/04-07 tidak terverifikasi")
    col(c, 60, H-150, 560, "DAMPAK", [
        "Perintah `manualSsr: on` bertahan karena simulator tidak menulis blok `control`.",
        "Telemetri palsu tertimpa simulator dalam ~2 detik, sehingga jejaknya cepat hilang.",
        "Risiko: pompa menyala tanpa kendali, pemborosan air, dan kelembapan kandang berlebih.",
        "Tidak ada dampak ke sistem mitra; seluruhnya data dummy.",
    ], body_size=14.5, lead=20.5, gap=14)
    c.setFont("Calibri-Bold", 15); c.setFillColor(MINT); c.drawString(660, H-150, "RANTAI BUKTI")
    c.setFont("Calibri", 11.5); c.setFillColor(WHITE)
    c.drawString(660, H-176, "20 paket TCP, 2.722 byte, 17:16:59 WIB. SHA-256:")
    code(c, 660, H-196, "1d789bbeeafcf5f72eacdc5c484add02d42e6991dc1de348ad437453366bc810", 8.6)
    c.setFont("Calibri", 11.5); c.setFillColor(WHITE)
    c.drawString(660, H-222, "Salinan repo memakai token teredaksi; hash asli tetap dicatat.")
    c.drawString(660, H-244, "Bukti penyerang: incident.pcap 24 byte (kosong).")
    c.drawString(660, H-266, "Log aplikasi mencatat 127.0.0.1 (titik buta proxy).")
    c.setFont("Calibri-Bold", 12); c.setFillColor(HEX := HexColor("#F2C14E"))
    c.drawString(660, H-300, "Tangkapan 11-15 terverifikasi (verifikasi ulang); 01, 04-07 tidak dipakai.")
    note(c, "PCAP target adalah bukti utama. Tangkapan 11-15 terverifikasi; tangkapan 01, 04-07 tetap tidak terverifikasi.")
    footer(c, 4, "06-daftar-hash.txt, 01-attack-output.txt, dokumentasi-screenshot/README.md")

def slide5(c):
    header(c, "Blue team · deteksi & forensik", "Deteksi, Rekonstruksi, dan Empat Waktu Berbeda",
           "Tanpa alert pada jendela drill; verifikasi 26 Okt, uji sensor 11.07, dan uji live 14.22 WIB dipisahkan")
    col(c, 60, H-150, 560, "INSIDEN 20 OKTOBER", [
        "Tidak ada alert pada jendela drill 17:14-17:17; Sguil hanya mencatat event sampai 15:53.",
        "Deteksi dari `state.json`: `updatedBy: attacker`, `updatedAt` 17:15:42 WIB.",
        "PCAP target bertanda 17:16:59; selisih jam antar-VM dicatat sebagai batasan.",
        "Dua aliran TCP: telemetri (#4) dan kontrol (#14), keduanya dijawab 200.",
    ], body_size=14.5, lead=20.5, gap=14)
    col(c, 660, H-150, 560, "VERIFIKASI SENSOR (26 OKT & PENGUJIAN ULANG)", [
        "Sguil WIB mencatat alert `5.6125` (17:40:29) dan `5.6127` (17:40:47).",
        "Endpoint `.json` dan token berbeda dari PCAP 20 Oktober.",
        "Percobaan ulang pukul 11:07:43 WIB memicu alert `6352`/`6356` (uji sensor).",
        "Uji live pukul 14:22-14:25 WIB: CID `6600`-`6613` (6 alert) dari `.100`.",
        "Log aplikasi 17:17:55 mencatat token lama ditolak `401`.",
    ], body_size=14.5, lead=20.5, gap=14)
    note(c, "Empat waktu: drill 20 Okt tanpa alert 17:14-17:17, verifikasi 26 Okt, uji sensor pukul 11.07, dan uji live pukul 14.22-14.25.")
    footer(c, 5, "rekonstruksi-timeline.txt, 09/20-sguil-alerts, 05-post-incident-state.txt")

def slide6(c):
    header(c, "Blue team · penahanan & eradikasi", "Yang Terlaksana dan Yang Kini Diterapkan",
           "Kontrol saat insiden dibedakan dari perbaikan struktural yang diterapkan pada verifikasi ulang")
    col(c, 60, H-150, 560, "TERLAKSANA (20 OKT & UJI LIVE 14.22 WIB)", [
        "Blokir `192.168.12.100` di iptables; koneksi port API ditolak.",
        "Cabut token lama, terbitkan token baru, reload layanan.",
        "Izin `.env`, `mqtt.env`, `mqtt_users.json` menjadi 600.",
        "Aturan firewall dipersistensikan; restore `state.json` dari cadangan.",
        "Uji live pukul 14.22 WIB: DROP sementara `.100` -> `HTTP 000` + 100% loss; rollback -> `200`.",
        "Verifikasi: `401`, `CONNACK 5`, dashboard `200`.",
    ], body_size=14.5, lead=20.5, gap=14)
    col(c, 660, H-150, 560, "DITERAPKAN 17.12-17.30 WIB", [
        "Token berperan: sensor ke `/control` `403`, operator ke telemetri `403`.",
        "`X-Real-IP` dibaca `app.py`; log mencatat `.100` dan `.1`.",
        "Laju telemetri: `+12 °C` dalam `33 ms` ditolak `400`.",
        "`limit_req` 180r/m burst 60: 58 dari 120 permintaan `429`.",
        "IDS `sid:1000004`/`1000005` tidak bergantung payload; 14 alert.",
        "Penghapusan backdoor `index.html`/`js/firebase.js` tidak ada buktinya; klaim dicabut.",
    ], body_size=14.5, lead=20.5, gap=14)
    note(c, "Status diambil dari artefak 03/04/05, log 18-22, log remediasi 01-09, dan kode app.py serta nginx.conf, bukan dari klaim dokumen.")
    footer(c, 6, "03/04, 21-kontainmen.log, remediation_log.md")

def slide7(c):
    header(c, "Blue team · pemulihan & verifikasi", "Restorasi Data dan Batas Bukti",
           "Restore pada verifikasi ulang terbukti hash-match; arsip yang dipakai 20 Oktober tidak tercatat")
    col(c, 60, H-150, 560, "RECOVERY", [
        "`state.json` dipulihkan; record `control` kembali tanpa `updatedBy: attacker`.",
        "Telemetri normal sekitar 28 °C; simulator berjalan lagi.",
        "Dashboard dijawab `HTTP 200` oleh host pengawas.",
        "Pada verifikasi ulang: `control` aktif = cadangan (`739eedf3...f58b55`), `updatedBy` `admin_kel12`.",
        "Arsip `state-20261020-061320.tar.gz` ada, tetapi arsip yang dipakai 20 Oktober tidak tercatat.",
    ], body_size=14.5, lead=20.5, gap=14)
    col(c, 660, H-150, 560, "VERIFIKASI & BATASAN", [
        "Restore berchecksum dan pemindahan arsip ke `/var/lib/smartcow/backup` diverifikasi pada verifikasi ulang.",
        "Token lama `401`; port API ditolak; MQTT `CONNACK 5`; dashboard `200`.",
        "Blokir sementara `.100` diuji pada verifikasi ulang: `HTTP 000`, 100% loss, rollback `200`.",
        "Pada verifikasi ulang: token berperan menolak silang peran `403`; lonjakan suhu `400`; banjir `429`.",
        "Batasan: sensor mati saat drill, PCAP penyerang kosong, selisih jam belum diuji.",
        "Tangkapan 01, 04-07 tetap tidak terverifikasi dan tidak dipakai.",
    ], body_size=14.5, lead=20.5, gap=14)
    note(c, "Restore 20 Oktober tidak mencatat arsip yang dipakai; hash blok kontrol dan pemulihan pada verifikasi ulang diverifikasi pada log 22.")
    footer(c, 7, "03-response-output.txt, 21-22.log, verifikasi-ulang/")

def slide8(c):
    header(c, "Evaluasi akhir · kesimpulan", "Yang Terbukti dan yang Masih Terbuka",
           "Tidak ada klaim penyelesaian untuk pekerjaan yang belum ada")
    col(c, 60, H-150, 560, "TERBUKTI & SELESAI", [
        "Token bocor memberi dampak ganda: integritas telemetri dan kendali aktuator.",
        "Deteksi dapat dilakukan tanpa IDS melalui anomali `state.json`.",
        "Containment dan rotasi token menghentikan pengulangan (`401`, `CONNACK 5`).",
        "Uji live: `401`/`400`/`403`/`429`, alert Sguil live, blokir+rollback, restore hash.",
        "Bukti PCAP 20 paket konsisten dengan keluaran serangan dan log.",
        "Video demo live sudah direkam; tautan ada di `docs/video-demo/video_demo.md`.",
    ], body_size=14.5, lead=20.5, gap=14)
    col(c, 660, H-150, 560, "CATATAN & REKOMENDASI LANJUTAN", [
        "Commit, push repositori, dan rekaman video demo sudah selesai.",
        "Token masih di satu `.env`; rotasi berkala belum diterapkan.",
        "Aturan IDS baru bergantung `http_inspect`; tulis sah juga memicu alert.",
        "Untuk sistem mitra asli: pindahkan secret dari firmware ke backend & aktifkan TLS.",
        "Tangkapan 11-15 terverifikasi; 01, 04-07 tetap tidak dipakai.",
    ], body_size=14.5, lead=20.5, gap=14)
    note(c, "Tautan video demo: https://drive.google.com/drive/folders/1gJNWoFUtGAIOmDiHwdqVeXuqRTNS6uDv?usp=sharing (tercantum di docs/video-demo/video_demo.md).")
    footer(c, 8, "Laporan NIST SP 800-61r2, LOGBOOK Minggu 12-15, README")

def build(path):
    c = canvas.Canvas(path, pagesize=(W, H))
    c.setTitle("COSTMOSYS Kelompok 12 - Presentasi Akhir Fase 3 (verifikasi ulang)")
    c.setAuthor("Kelompok 12 Kelas B TEK1314")
    for fn in (slide1, slide2, slide3, slide4, slide5, slide6, slide7, slide8):
        fn(c); c.showPage()
    c.save()

if __name__ == "__main__":
    import sys
    build(sys.argv[1])
