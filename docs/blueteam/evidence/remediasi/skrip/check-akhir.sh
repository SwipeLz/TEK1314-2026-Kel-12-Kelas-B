#!/bin/bash
# Pemeriksaan status akhir setelah remediasi Fase 3 - 12 November 2026.
echo "== 1. Status dan enable unit =="
systemctl is-active smartcow-api smartcow-sim nginx
systemctl is-enabled smartcow-api smartcow-sim nginx 2>/dev/null
echo
echo "== 2. Uji sintaks/konfigurasi =="
nginx -t 2>&1 | tail -1
python3 -m py_compile /home/smartcow-lab/app.py && echo "app.py compile-ok"
python3 -m py_compile /home/smartcow-lab/simulator.py && echo "simulator.py compile-ok"
echo
echo "== 3. Fungsi layanan =="
curl -s -o /dev/null -w "dashboard=%{http_code}\n" http://192.168.12.5/
curl -s -o /dev/null -w "health=%{http_code}\n" http://127.0.0.1:9000/health
echo -n "baris telemetri simulator sejak 17.20 = "; grep -acE "^2026-11-12T17:2[0-9].* telemetry ditulis" /home/smartcow-lab/logs/access.log
echo -n "penolakan laju hari ini = "; grep -ac "ditolak (laju)" /home/smartcow-lab/logs/access.log
echo -n "penolakan peran hari ini = "; grep -ac "forbidden" /home/smartcow-lab/logs/access.log
echo
echo "== 4. Keadaan kontrol dan telemetri sekarang =="
grep -aE '"(mode|updatedBy|t1|ts)"' /home/smartcow-lab/data/state.json | head -8
echo
echo "== 5. Hash berkas aktif (persistensi di disk) =="
sha256sum /etc/nginx/nginx.conf /home/smartcow-lab/app.py /home/smartcow-lab/simulator.py
echo
echo "== 6. Simulator menulis setelah remediasi (contoh 3 baris terakhir) =="
grep -aE "^2026-11-12T17:2[0-9].* telemetry ditulis" /home/smartcow-lab/logs/access.log | tail -3
echo
echo "== 7. Tidak ada galat unit sejak deploy =="
journalctl -u smartcow-api -u smartcow-sim --since "2026-11-12 17:17:00" -p err --no-pager | tail -3
echo "(akhir log)"
