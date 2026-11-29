import io
import re
import sys
from pathlib import Path

from PIL import Image
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

DOCS = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/SwipeLz/TEK1314-2026-Kel-12-Kelas-B"

BG = RGBColor(0x10, 0x2D, 0x28)
PANEL = RGBColor(0x18, 0x35, 0x2F)
ROW_ALT = RGBColor(0x1D, 0x3C, 0x35)
HEAD = RGBColor(0x24, 0x4A, 0x41)
LINE = RGBColor(0x2B, 0x4A, 0x44)
MINT = RGBColor(0xBD, 0xE9, 0xD1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0xC2, 0xD6, 0xCC)
RED = RGBColor(0xF2, 0x9C, 0x8F)
GREEN = RGBColor(0x8F, 0xE3, 0xB4)

W, H = 13.333, 7.5
TOTAL = 13

MEMBERS = [
    ("Thevan Erlangga", "J0404241073", "Lead, Purple Team"),
    ("Muhamad Akhdan Ramadhan", "J0404241102", "Red Team"),
    ("Fachri Abyasa Tarid", "J0404241136", "Blue Team"),
]

EVIDENCE = {
    "rt01-before": ("redteam/evidence/13-pemindaian-port-mqtt-sebelum.png", (0, 163, 820, 352)),
    "rt01-after": ("redteam/evidence/14-pemindaian-port-mqtt-setelah.png", (0, 163, 820, 352)),
    "rt02-before": ("redteam/evidence/03-percobaan-login-sebelum.png", (0, 145, 760, 248)),
    "rt02-after": ("redteam/evidence/04-percobaan-login-setelah.png", (0, 128, 760, 213)),
    "rt03-before": ("redteam/evidence/08-suntik-telemetri-rest-sebelum.png", (0, 25, 560, 510)),
    "rt03-after": ("redteam/evidence/09-suntik-telemetri-rest-setelah.png", (0, 25, 830, 440)),
    "rt03mqtt-before": ("redteam/evidence/05-publish-mqtt-sebelum.png", (0, 35, 620, 116)),
    "rt03mqtt-after": ("redteam/evidence/07-publish-mqtt-topik-terlarang-setelah.png", (0, 38, 790, 246)),
    "rt01banner-before": ("blueteam/evidence/kontrol B3 - Menyembunyikan versi Nginx/header-http-sebelum.png", (0, 57, 300, 97)),
    "rt01banner-after": ("blueteam/evidence/kontrol B3 - Menyembunyikan versi Nginx/header-http-setelah.png", (0, 57, 300, 97)),
    "rt02parallel-after": ("redteam/evidence/10-uji-rate-limit-koneksi.png", (0, 38, 915, 262)),
    "rt04-before": ("redteam/evidence/15-replay-sebelum-diterima.png", (0, 128, 850, 370)),
    "rt04-after": ("redteam/evidence/16-replay-sesudah-ditolak.png", (0, 128, 850, 352)),
}


def text(slide, x, y, w, h, value, size=14, color=WHITE, bold=False, align=PP_ALIGN.LEFT, font="Calibri"):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    for i, line in enumerate(value.split("\n")):
        para = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        para.alignment = align
        run = para.add_run()
        run.text = line
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return box


def rect(slide, x, y, w, h, fill, rounded=False):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    if rounded:
        shape.adjustments[0] = 0.04
    return shape


def bullets(slide, x, y, w, h, heading, items, size=15):
    text(slide, x, y, w, 0.35, heading, size=16, color=MINT, bold=True)
    box = slide.shapes.add_textbox(Inches(x), Inches(y + 0.45), Inches(w), Inches(h - 0.45))
    frame = box.text_frame
    frame.word_wrap = True
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    for i, item in enumerate(items):
        para = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        para.space_after = Pt(9)
        para.line_spacing = 1.1
        for value, color, bold in (("•  ", MINT, True), (item, WHITE, False)):
            run = para.add_run()
            run.text = value
            run.font.name = "Calibri"
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = color


def base(prs, n, kicker, title, evidence=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG
    rect(slide, 0, 0, W, 0.08, MINT)
    text(slide, 0.6, 0.35, 10, 0.3, kicker.upper(), size=11, color=MINT, bold=True)
    text(slide, 0.6, 0.62, 12, 0.6, title, size=30, bold=True)
    rect(slide, 0.6, 6.95, W - 1.2, 0.012, LINE)
    if evidence:
        text(slide, 0.6, 7.04, 10.5, 0.25, "Bukti: " + evidence, size=9.5, color=MUTED)
    text(slide, W - 1.6, 7.04, 1.0, 0.25, f"{n} / {TOTAL}", size=10, color=MINT, bold=True, align=PP_ALIGN.RIGHT)
    return slide


def two_columns(prs, n, kicker, title, left, right, evidence=None, size=18):
    slide = base(prs, n, kicker, title, evidence)
    rect(slide, 0.6, 1.5, 5.95, 5.25, PANEL, rounded=True)
    rect(slide, 6.78, 1.5, 5.95, 5.25, PANEL, rounded=True)
    bullets(slide, 0.9, 1.75, 5.4, 4.9, left[0], left[1], size)
    bullets(slide, 7.08, 1.75, 5.4, 4.9, right[0], right[1], size)
    return slide


def table(slide, x, y, w, col_widths, header, rows, size=12, row_h=0.62):
    shape = slide.shapes.add_table(len(rows) + 1, len(header), Inches(x), Inches(y), Inches(w), Inches(row_h * (len(rows) + 1)))
    tbl = shape.table
    tbl.first_row = True
    for i, width in enumerate(col_widths):
        tbl.columns[i].width = Inches(width)
    for r, values in enumerate([header] + rows):
        tbl.rows[r].height = Inches(0.42 if r == 0 else row_h)
        for c, value in enumerate(values):
            cell = tbl.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = HEAD if r == 0 else (PANEL if r % 2 else ROW_ALT)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.04)
            frame = cell.text_frame
            frame.word_wrap = True
            run = frame.paragraphs[0].add_run()
            run.text = value
            run.font.name = "Calibri"
            run.font.size = Pt(size)
            run.font.bold = r == 0 or c == 0
            run.font.color.rgb = MINT if r == 0 else WHITE
    return tbl


def evidence_image(key):
    path, box = EVIDENCE[key]
    img = Image.open(DOCS / path).convert("RGB").crop(box)
    buf = io.BytesIO()
    img.save(buf, "PNG")
    buf.seek(0)
    return buf, img.width / img.height


def place(slide, key, x, y, max_w, max_h):
    buf, ratio = evidence_image(key)
    w = min(max_w, max_h * ratio)
    h = w / ratio
    slide.shapes.add_picture(buf, Inches(x + (max_w - w) / 2), Inches(y + (max_h - h) / 2), Inches(w), Inches(h))


def slide_title(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG
    rect(slide, 0, 0, 0.16, H, MINT)
    text(slide, 0.9, 0.9, 11, 0.3, "TEK1314 KEAMANAN SIBER  ·  KELOMPOK 12 KELAS B  ·  PRESENTASI AKHIR", size=12, color=MINT, bold=True)
    text(slide, 0.9, 1.5, 11.5, 0.9, "Keamanan Replika SmartCow", size=46, bold=True)
    text(slide, 0.9, 2.45, 11.5, 0.45, "Pengendali Sprinkler Kandang Sapi Perah  ·  Skenario 10: IoT Protocol Guardian", size=20, color=MUTED)
    text(slide, 0.9, 3.15, 11.5, 0.7,
         "Hardening, simulasi serangan, forensik, dan respons insiden NIST SP 800-61r2\npada lab terisolasi 192.168.12.0/24",
         size=16, color=WHITE)
    rect(slide, 0.9, 5.25, 11.6, 0.012, LINE)
    for i, (name, nim, role) in enumerate(MEMBERS):
        x = 0.9 + i * 3.95
        text(slide, x, 5.5, 3.8, 0.35, name, size=17, bold=True)
        text(slide, x, 5.88, 3.8, 0.3, f"{nim}  ·  {role}", size=13, color=MINT)


def slide_journey(prs):
    slide = base(prs, 2, "Ringkasan proyek", "Perjalanan Fase 1 sampai Fase 3")
    phases = [
        ("FASE 1  ·  MINGGU 2-7", "Fondasi lab", [
            "Tiga VM di jaringan Host-Only: Target .5, Attacker .100, Security Onion .200.",
            "Snort, barnyard2, dan Sguil berjalan; alert ICMP dan SSH scan pertama tercatat.",
            "Layanan tak terpakai dimatikan, iptables default DROP.",
            "Luaran: Baseline Security Report.",
        ]),
        ("FASE 2  ·  MINGGU 8-11", "Hardening dan purple team", [
            "Backend SmartCow direplikasi dengan Python: REST API, broker MQTT, simulator sensor, Nginx.",
            "10 kontrol hardening di kategori akses, layanan, dan data.",
            "RT-01 sampai RT-04 melewati lima tahap purple team loop.",
            "Luaran: Vulnerability Assessment Report.",
        ]),
        ("FASE 3  ·  MINGGU 12-15", "Insiden dan pemulihan", [
            "Drill 20 Oktober: token API bocor dipakai memalsukan telemetri dan menyalakan sprinkler.",
            "Forensik PCAP 20 paket dan log aplikasi.",
            "Remediasi: token per peran, validasi laju, rate limit, rule IDS baru.",
            "Luaran: Incident Report NIST SP 800-61r2.",
        ]),
    ]
    for i, (label, title, items) in enumerate(phases):
        x = 0.6 + i * 4.1
        rect(slide, x, 1.5, 3.9, 5.25, PANEL, rounded=True)
        text(slide, x + 0.3, 1.75, 3.3, 0.3, label, size=11, color=MINT, bold=True)
        text(slide, x + 0.3, 2.05, 3.3, 0.45, title, size=20, bold=True)
        bullets(slide, x + 0.3, 2.3, 3.35, 4.3, "", items, size=15.5)


def slide_architecture(prs):
    slide = base(prs, 3, "Ruang lingkup", "Arsitektur Replika dan Lab", "docs/design/topology-akhir-fase2.png, ip_plan.md")
    slide.shapes.add_picture(str(DOCS / "design/topology-akhir-fase2.png"), Inches(0.6), Inches(1.6), Inches(7.2))
    bullets(slide, 8.15, 1.6, 4.6, 5.2, "Dari sistem asli ke replika", [
        "Sistem asli: ESP32 dengan 6 sensor suhu DS18B20 dan 4 DHT22, Firebase Realtime Database, sprinkler solenoid 220V lewat relay.",
        "Replika di Target: app.py (REST, 127.0.0.1:9000), broker.py (MQTT), simulator.py, di belakang Nginx port 80.",
        "Firebase Emulator dan Mosquitto tidak bisa dipasang tanpa internet, jadi keduanya ditiru dengan Python.",
        "Semua data dummy; perangkat mitra dan Firebase produksi tidak disentuh.",
    ], size=15)


def slide_results(prs):
    slide = base(prs, 4, "Purple team loop", "Hasil Sebelum dan Sesudah Hardening", "docs/purple-team-log.md, docs/redteam/evidence/")
    table(slide, 0.6, 1.5, 12.13, [1.45, 2.15, 2.0, 2.35, 2.13, 2.05],
          ["Skenario", "Serangan", "Sebelum", "Kontrol", "Sesudah", "Deteksi"],
          [
              ["RT-01\nPemetaan port", "nmap -sT -sV dari .100", "22, 80, 1883 terbuka", "B2 API di loopback, B3 versi Nginx disembunyikan, B4 1883 ditutup", "Hanya 22 dan 80 terbuka; 1883 dan 9000 filtered", "ET SCAN Nmap"],
              ["RT-02\nLogin SSH", "ssh_try.py ke sec_admin dan root", "sec_admin berhasil login dengan kata sandi", "A2 kunci Ed25519, A3 MaxStartups 3:50:10 dan hashlimit", "Kedua akun ditolak Permission denied (publickey)", "ET SCAN Potential SSH Scan"],
              ["RT-03\nInjeksi REST dan MQTT", "PUT kelembapan 150%, publish ke topik kontrol", "Data palsu tersimpan, perintah sprinkler diterima", "C1 validasi rentang dan ACL topik, C2 rotasi token", "REST 401 dan 400, MQTT CONNACK 5", "SMARTCOW-HTTP (CID 6125, 6352)"],
              ["RT-04\nReplay pesan", "Byte MQTT yang sama dikirim dua kali", "Kedua kiriman diterima (rc=0)", "Anti-replay stempel waktu, jendela 120 detik", "Replay ditolak (rc=4), tercatat di broker.log", "SMARTCOW-MQTT untuk topik kontrol (CID 6127, 6356)"],
          ], size=12, row_h=1.15)


def slide_evidence(prs, n, rows):
    labels = dict.fromkeys(label.split("\n")[0] for label, _, _ in rows)
    sources = dict.fromkeys(EVIDENCE[f"{key}-{side}"][0].split("/")[0] + "/evidence/"
                            for _, key, _ in rows for side in ("before", "after") if f"{key}-{side}" in EVIDENCE)
    slide = base(prs, n, "Purple team loop", "Bukti " + " dan ".join(labels), ", ".join("docs/" + s for s in sources))
    for col, (label, color) in enumerate((("SEBELUM", RED), ("SESUDAH", GREEN))):
        text(slide, 2.55 + col * 5.2, 1.4, 5.0, 0.3, label, size=12, color=color, bold=True, align=PP_ALIGN.CENTER)
    y = 1.8
    for label, key, height in rows:
        rect(slide, 0.6, y, W - 1.2, height, PANEL, rounded=True)
        text(slide, 0.8, y + height / 2 - 0.35, 1.6, 0.7, label, size=14, bold=True, color=MINT)
        if f"{key}-before" in EVIDENCE:
            place(slide, f"{key}-before", 2.55, y + 0.12, 5.0, height - 0.24)
        else:
            text(slide, 2.55, y + height / 2 - 0.2, 5.0, 0.4, "Hanya diuji sesudah hardening", size=11, color=MUTED, align=PP_ALIGN.CENTER)
        place(slide, f"{key}-after", 7.75, y + 0.12, 5.0, height - 0.24)
        y += height + 0.12


def slide_conclusion(prs):
    two_columns(prs, 12, "Evaluasi akhir", "Kesimpulan dan Rekomendasi",
                ("Kesimpulan", [
                    "Satu token bocor cukup untuk memalsukan data sensor sekaligus mengendalikan sprinkler.",
                    "Firewall, autentikasi kunci, ACL topik, dan validasi input menahan keempat skenario Red Team.",
                    "Di samping IDS, integritas data dan log aplikasi juga perlu dipantau.",
                    "Token per peran, validasi laju, dan rate limit sudah diuji di replika.",
                ]),
                ("Rekomendasi untuk sistem asli", [
                    "Pindahkan secret dari firmware ESP32 ke backend dan rotasi berkala.",
                    "Aktifkan TLS untuk REST dan MQTT.",
                    "Simpan token di secret store, bukan satu berkas .env.",
                    "Setel rule IDS agar penulisan sah dari sensor tidak ikut memicu alert.",
                ]))


def slide_obstacles(prs):
    slide = base(prs, 11, "Refleksi", "Kendala dan Solusi", "LOGBOOK.md, docs/blueteam/perbaikan-jaringan.md")
    table(slide, 0.6, 1.5, 12.13, [3.8, 3.9, 4.43],
          ["Kendala", "Penyebab", "Solusi"],
          [
              ["Firebase Emulator dan Mosquitto tidak bisa dipasang", "Lab tidak punya akses internet", "Backend dan broker ditulis ulang dengan pustaka standar Python"],
              ["IP Attacker berubah ke .3 setelah reboot", "rc.local menulis Netplan DHCP setiap boot", "Netplan statis .100, pool DHCP VirtualBox dipersempit ke .150-.199"],
              ["Sguil kosong walau serangan berjalan", "IDS_ENGINE_ENABLED=no, mode promiscuous belum allow", "Engine dinyalakan, adapter disetel allow, sensor dijalankan ulang"],
          ], size=15, row_h=1.1)


def slide_closing(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG
    rect(slide, 0, 0, 0.16, H, MINT)
    text(slide, 0.9, 2.3, 11.5, 1.1, "Terima Kasih", size=60, bold=True)
    text(slide, 0.9, 3.55, 11.5, 0.4, "Kelompok 12 Kelas B  ·  TEK1314 Keamanan Siber", size=20, color=MUTED)
    text(slide, 0.9, 4.6, 11.5, 0.3, "REPOSITORI", size=12, color=MINT, bold=True)
    box = text(slide, 0.9, 4.95, 11.5, 0.45, REPO_URL.removeprefix("https://"), size=20, color=WHITE)
    run = box.text_frame.paragraphs[0].runs[0]
    run.hyperlink.address = REPO_URL
    run.font.color.rgb = MINT
    run.font.underline = True


def build(pptx_path):
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    prs.core_properties.title = "Keamanan Replika SmartCow - Presentasi Akhir Kelompok 12"
    prs.core_properties.author = "Kelompok 12 Kelas B TEK1314"
    slide_title(prs)
    slide_journey(prs)
    slide_architecture(prs)
    slide_results(prs)
    slide_evidence(prs, 5, [("RT-01\nPemetaan port", "rt01", 1.35), ("RT-01\nBanner Nginx", "rt01banner", 0.85),
                            ("RT-02\nLogin SSH", "rt02", 1.0), ("RT-02\nKoneksi paralel", "rt02parallel", 1.54)])
    slide_evidence(prs, 6, [("RT-03\nInjeksi REST", "rt03", 1.95), ("RT-03\nPublish MQTT", "rt03mqtt", 1.1), ("RT-04\nReplay MQTT", "rt04", 1.81)])
    two_columns(prs, 7, "Insiden 20 Oktober", "Serangan dengan Token API yang Bocor",
                ("Kronologi", [
                    "Insiden terjadi 20 Oktober 2026 pukul 17.14-17.17 WIB. Uji ulang dan video demo direkam 29 November 2026.",
                    "Aplikasi memakai satu token statis untuk telemetri dan kontrol; token itu bocor.",
                    "PUT telemetri dari .100: suhu 41 °C, kelembapan 90%, dijawab 200 OK.",
                    "PUT kontrol manualSsr: on, updatedBy: attacker, dijawab 200 OK.",
                    "Publish MQTT tanpa kredensial ditolak CONNACK 5.",
                ]),
                ("Dampak", [
                    "Sprinkler tetap menyala karena simulator tidak menimpa blok control.",
                    "Telemetri palsu tertimpa data simulator dalam sekitar 2 detik, jadi jejaknya cepat hilang.",
                    "Pada sistem nyata: pompa menyala tanpa kendali, air terbuang, kandang terlalu lembap.",
                ]),
                "docs/forensics/evidence/, docs/incident-response-report.md")
    two_columns(prs, 8, "Deteksi dan analisis", "Deteksi dan Forensik",
                ("Deteksi", [
                    "20 Oktober, beberapa menit setelah serangan, Blue Team memeriksa state.json: sprinkler tercatat dinyalakan oleh updatedBy: attacker (17.15.42 WIB).",
                    "Hari itu juga token lama dicabut; percobaan ulang penyerang pukul 17.17 ditolak 401.",
                    "Setelah perbaikan, serangan yang sama diuji ulang dan terdeteksi Sguil: alert CID 6352, 6356, serta 6600 sampai 6613.",
                ]),
                ("Forensik PCAP", [
                    "20 paket TCP, 2.722 byte; hash SHA-256 dicatat di manifest.",
                    "Paket #4: PUT telemetri palsu (t1-t6 = 41, h1-h4 = 90).",
                    "Paket #14: PUT kontrol manualSsr: on.",
                    "Paket #6 dan #16: server menjawab 200 OK.",
                    "Log aplikasi hanya mencatat 127.0.0.1 karena request lewat Nginx.",
                ]),
                "docs/forensics/analisis-forensik-pcap-dan-log.md")
    two_columns(prs, 9, "Penahanan, eradikasi, remediasi", "Menutup Celah yang Dipakai Penyerang",
                ("Penahanan dan eradikasi", [
                    "IP 192.168.12.100 diblokir di iptables.",
                    "Token lama dicabut, token baru diterbitkan.",
                    "Izin .env, mqtt.env, dan mqtt_users.json diubah ke 600.",
                    "Uji blokir: dari .100 HTTP 000 dan ping 100% loss; setelah aturan dihapus kembali 200.",
                ]),
                ("Remediasi di replika", [
                    "Token sensor dan operator dipisah; salah peran ditolak 403.",
                    "app.py membaca X-Real-IP sehingga log mencatat IP asli.",
                    "Lonjakan suhu +12 °C dalam 33 ms ditolak 400.",
                    "Nginx limit_req: 58 dari 120 request beruntun dibalas 429.",
                    "Rule Snort sid 1000004 dan 1000005 mendeteksi PUT ke path perangkat tanpa bergantung isi payload.",
                ]),
                "docs/blueteam/remediasi.md, docs/blueteam/evidence/remediasi/", size=16)
    two_columns(prs, 10, "Pemulihan", "Pemulihan dan Uji Ulang",
                ("Pemulihan", [
                    "state.json dipulihkan dari cadangan; blok control kembali dengan updatedBy: admin_kel12.",
                    "Hash blok control sama dengan cadangan (739eedf3...f58b55).",
                    "Skrip backup memakai checksum dan manifest; arsip dipindah ke /var/lib/smartcow/backup milik root.",
                    "Telemetri normal mengalir lagi dan dashboard menjawab 200.",
                ]),
                ("Uji ulang", [
                    "Token lama: 401 untuk telemetri dan kontrol.",
                    "MQTT tanpa kredensial: CONNACK 5.",
                    "Nilai di luar rentang 400, salah peran 403, banjir request 429.",
                    "Dari jaringan hanya port 22 dan 80 yang terbuka.",
                    "Unit test di repositori lulus: 7 untuk aplikasi, 8 untuk anti-replay broker.",
                ]),
                "docs/blueteam/evidence/verifikasi-ulang/, scripts/smartcow-lab/", size=16)
    slide_obstacles(prs)
    slide_conclusion(prs)
    slide_closing(prs)
    theme = prs.slide_masters[0].part.part_related_by(RT.THEME)
    theme._blob = re.sub(rb"<a:hlink>.*?</a:hlink>", b'<a:hlink><a:srgbClr val="BDE9D1"/></a:hlink>', theme.blob, flags=re.S)
    prs.save(pptx_path)


def export_pdf(pptx_path, pdf_path):
    import win32com.client

    app = win32com.client.Dispatch("PowerPoint.Application")
    deck = app.Presentations.Open(str(Path(pptx_path).resolve()), True, False, False)
    try:
        deck.SaveAs(str(Path(pdf_path).resolve()), 32)
    finally:
        deck.Close()
        app.Quit()


if __name__ == "__main__":
    pptx_out, pdf_out = sys.argv[1], sys.argv[2]
    build(pptx_out)
    export_pdf(pptx_out, pdf_out)
