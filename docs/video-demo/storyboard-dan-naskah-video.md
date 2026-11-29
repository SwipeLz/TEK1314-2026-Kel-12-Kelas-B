# Storyboard dan Naskah Video Demonstrasi Proyek PBL

Video demo sudah direkam dan tersedia melalui tautan di
[video_demo.md](video_demo.md).

---

## 1. Spesifikasi

- **Judul**: Video Demo PBL Keamanan Siber Kelompok 12 Kelas B, Skenario 10: IoT Protocol Guardian
- **Waktu rekam**: 29 November 2026, pukul 16.24-16.36 WIB, langsung dari ketiga VM
- **Durasi**: 3 menit 45 detik, 15 adegan
- **Format**: MP4, 1920x1080, 30 fps, dengan subtitle
- **VM yang direkam**: Target `192.168.12.5`, Attacker `192.168.12.100`, Security Onion `192.168.12.200`

---

## 2. Susunan Adegan

| # | Waktu | Adegan | VM | Fase |
| --- | --- | --- | --- | --- |
| 1 | 00:00-00:17 | Salam dan identitas kelompok | - | Pembuka |
| 2 | 00:17-00:34 | Arsitektur lab terisolasi | - | Pembuka |
| 3 | 00:34-00:46 | Baseline layanan di Target | Target | Fase 1 |
| 4 | 00:46-00:58 | Kesiapan sensor Sguil | Security Onion | Fase 1 |
| 5 | 00:58-01:12 | RT-01 pemindaian port (Nmap) | Attacker | Fase 2 |
| 6 | 01:12-01:32 | RT-02 percobaan login SSH dan `sshd -T` | Attacker, Target | Fase 2 |
| 7 | 01:32-01:51 | RT-03 injeksi telemetri REST dan MQTT | Attacker | Fase 2-3 |
| 8 | 01:51-02:04 | RT-04 replay MQTT ke broker live | Target | Fase 2 |
| 9 | 02:04-02:19 | Uji rate limit Nginx (120 request) | Attacker | Fase 3 |
| 10 | 02:19-02:32 | Deteksi live di Sguil | Security Onion | Fase 3 |
| 11 | 02:32-02:46 | Bukti historis insiden 20 Oktober | Target | Fase 3 |
| 12 | 02:46-03:00 | Forensik PCAP di Wireshark (Paket #4) | Security Onion | Fase 3 |
| 13 | 03:00-03:14 | Penahanan dan remediasi | Target | Fase 3 |
| 14 | 03:14-03:29 | Verifikasi backup pra-insiden | Target | Fase 3 |
| 15 | 03:29-03:45 | Kesimpulan dan penutup | - | Penutup |

---

## 3. Perintah per Adegan

| # | Perintah atau aksi |
| --- | --- |
| 3 | `systemctl is-active smartcow-api smartcow-broker smartcow-sim nginx` dan `tail -n 5 /home/smartcow-lab/logs/access.log` |
| 4 | Sguil Event Query mulai 16.00 WIB dan Agent Status |
| 5 | `nmap -sT -sV -Pn -p 22,80,1883,9000 192.168.12.5` |
| 6 | `ssh` berbasis kata sandi ke `root` dan `sec_admin`, lalu `sshd -T` di Target |
| 7 | `curl -X PUT` ke `/devices/cow-sprinkler-01/...` dengan token lama, nilai di luar rentang, dan token salah peran; koneksi TCP ke port 1883 |
| 8 | Skrip replay MQTT ke broker live dan `broker.log` |
| 9 | Skrip 120 request GET beruntun ke Target |
| 10 | Sguil Event Query mulai 16.30 WIB |
| 11 | Output serangan dan `state.json` insiden 20 Oktober |
| 12 | `wireshark -r incident-target.pcap`, Paket #4 |
| 13 | `iptables -I INPUT 1 -s 192.168.12.100 -j DROP`, `iptables -S INPUT`, lalu aturan dihapus kembali |
| 14 | `tar -tzvf /var/lib/smartcow/backup/state-20261020-061320.tar.gz` dan pencocokan SHA-256 |

---

## 4. Naskah

| # | Waktu | Naskah |
| --- | --- | --- |
| 1 | 00:00-00:06 | Assalamualaikum warahmatullahi wabarakatuh. Kami Kelompok 12 Kelas B: Thevan, Akhdan, dan Fachri. |
| 1 | 00:08-00:14 | Ini video demo PBL Keamanan Siber replika proyek IoT COSTMOSYS (Cow Stress Monitoring System). |
| 2 | 00:17-00:23 | Lab terisolasi di 192.168.12.0/24 dengan tiga VM: Target .5, Attacker .100, dan Security Onion .200. |
| 2 | 00:25-00:32 | Hanya port 22 dan 80 terbuka ke jaringan; MQTT 1883 ditutup, API 9000 hanya loopback, tanpa menyentuh sistem produksi. |
| 3 | 00:34-00:44 | Baseline di Target (.5): keempat layanan COSTMOSYS aktif, simulator mengirim telemetri dummy tiap 2 detik (HTTP 200). |
| 4 | 00:46-00:55 | Sebelum serangan dimulai, Sguil di Security Onion (.200) difilter mulai 16:00 WIB: belum ada alert serangan dari Attacker .100. |
| 5 | 00:58-01:10 | RT-01 Nmap dari Attacker (.100) ke Target (.5): hanya port 22 dan 80 open; port 1883 dan 9000 filtered. |
| 6 | 01:12-01:20 | RT-02: percobaan login SSH kata sandi untuk root dan sec_admin langsung ditolak Permission denied (publickey). |
| 6 | 01:22-01:29 | Di Target, sshd -T membuktikan PermitRootLogin no, PasswordAuthentication no, dan MaxStartups 3:50:10. |
| 7 | 01:32-01:39 | RT-03 dari Attacker: token lama ditolak 401, kelembapan 150% di luar rentang ditolak 400. |
| 7 | 01:41-01:48 | Salah peran token sensor/operator ditolak 403, dan koneksi TCP ke port MQTT 1883 diblokir firewall. |
| 8 | 01:51-02:02 | RT-04 ke broker MQTT live: tanpa kredensial ditolak CONNACK 5, dan PUBLISH replay identik ditolak langsung di broker.log. |
| 9 | 02:04-02:16 | Uji 120 request GET beruntun dari Attacker: 62 dibalas 401 (tanpa token) dan 58 ditahan rate limit Nginx (limit_req) dengan HTTP 429. |
| 10 | 02:19-02:30 | Setelah serangan, Sguil mencatat alert live 16:30–16:31 WIB: SMARTCOW-HTTP API Write, ET POLICY curl, dan GPL WEB_SERVER 403. |
| 11 | 02:32-02:43 | Rekaman bukti historis insiden 20 Oktober: saat token bocor, penyerang mengubah manualSsr: on (updatedBy: attacker). |
| 12 | 02:46-02:57 | Bukti PCAP insiden 20 Okt (incident-target.pcap) di Wireshark: Paket #4 menampilkan HTTP PUT dari penyerang .100 ke Target .5. |
| 13 | 03:00-03:12 | Penahanan & remediasi Target: blokir iptables .100 (uji & rollback), izin .env 600, serta log access.log mencatat PUT 401 X-Real-IP .100. |
| 14 | 03:14-03:26 | Backup pra-insiden state-20261020-061320.tar.gz dicek SHA-256: hash identik dengan catatan pascainsiden 05-post-incident-state.txt. |
| 15 | 03:29-03:36 | Kontrol hardening, anti-replay MQTT, remediasi Fase 3, dan alert live di Sguil terverifikasi. Bukti lengkap ada di repositori Kelompok 12. |
| 15 | 03:38-03:43 | Terima kasih. Wassalamualaikum warahmatullahi wabarakatuh. |
