echo "== Aturan deteksi kustom di sensor =="
grep -h "sid:100000[23]" /etc/nsm/rules/local.rules /etc/nsm/*/rules/local.rules 2>/dev/null | head -4
echo
echo "== Alert SMARTCOW pada jendela verifikasi 12 Nov 2026 (timestamp DB = UTC, WIB = UTC+7) =="
mysql --defaults-file=/etc/mysql/debian.cnf securityonion_db -e "SELECT e.sid,e.cid,e.status,e.signature_id,e.signature,e.timestamp,INET_NTOA(e.src_ip) src,INET_NTOA(e.dst_ip) dst,e.dst_port FROM event e WHERE e.signature LIKE 'SMARTCOW%' AND e.timestamp >= '2026-11-12 07:20:00' ORDER BY e.timestamp;"
echo
echo "== Jumlah event 12 Nov 2026 dan event terakhir =="
mysql --defaults-file=/etc/mysql/debian.cnf securityonion_db -e "SELECT COUNT(*) n, MIN(timestamp) pertama, MAX(timestamp) terakhir FROM event WHERE timestamp >= '2026-11-12 00:00:00';"
