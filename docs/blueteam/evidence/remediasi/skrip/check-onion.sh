#!/bin/bash
# Status akhir sensor IDS setelah aturan baru - 12 November 2026.
echo "== 1. Versi dan proses =="
snort -V 2>&1 | grep Version
echo -n "proses snort (user sguil) = "; pgrep -u sguil -c snort
echo -n "proses barnyard2 (user sguil) = "; pgrep -u sguil -c barnyard2
echo
echo "== 2. Aturan aktif di berkas =="
grep -E "sid:100000[1-5]" /etc/nsm/rules/downloaded.rules
echo
echo "== 3. Aturan termuat oleh snort (validasi konfigurasi) =="
snort -T -c /etc/nsm/seconion-import/snort.conf -i eth0 -l /tmp 2>&1 | grep -E "Snort successfully validated|ERROR" | tail -2
echo
echo "== 4. Alert SMARTCOW sejak 17.00 WIB (10.00 UTC) =="
mysql --defaults-file=/etc/mysql/debian.cnf securityonion_db -e "SELECT count(*) jumlah, min(timestamp) pertama, max(timestamp) terakhir FROM event WHERE signature_id IN (1000002,1000003,1000004,1000005) AND timestamp >= '2026-11-12 10:00:00';"
echo
echo "== 5. Tiga alert terakhir (nama pesan dari sid-msg.map) =="
mysql --defaults-file=/etc/mysql/debian.cnf securityonion_db -e "SELECT cid, signature_id, signature, INET_NTOA(src_ip) src, timestamp FROM event WHERE signature_id=1000004 ORDER BY timestamp DESC LIMIT 3;"
echo
echo "== 6. Statistik snort terakhir =="
ls -t /nsm/sensor_data/seconion-import/snort-1*.stats 2>/dev/null | head -1
