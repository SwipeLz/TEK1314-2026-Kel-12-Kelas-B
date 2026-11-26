set -x
iptables -I INPUT 1 -s 192.168.12.100 -j DROP
iptables -S | head -4
