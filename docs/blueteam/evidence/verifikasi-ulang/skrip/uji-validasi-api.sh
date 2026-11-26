T=$(grep -E '^SMARTCOW_TOKEN=' /home/smartcow-lab/.env | cut -d= -f2-)
echo "SMARTCOW_VALIDATE=$(grep -E '^SMARTCOW_VALIDATE=' /home/smartcow-lab/.env | cut -d= -f2-)"
echo "token aktif panjang=${#T} karakter (nilai tidak dicetak)"
B=http://127.0.0.1
echo
echo "1) telemetri suhu 150 (di luar rentang -20..70) dengan token sah"
curl -s -o /tmp/v1 -w "   HTTP %{http_code}\n" -X PUT "$B/devices/cow-sprinkler-01/telemetry/latest?auth=$T" -H 'Content-Type: application/json' -d '{"t1":150,"t2":28,"t3":28,"t4":28,"t5":28,"t6":28,"h1":60,"h2":60,"h3":60,"h4":60}'
cat /tmp/v1
echo
echo "2) telemetri normal dengan token sah"
curl -s -o /tmp/v2 -w "   HTTP %{http_code}\n" -X PUT "$B/devices/cow-sprinkler-01/telemetry/latest?auth=$T" -H 'Content-Type: application/json' -d '{"t1":28.1,"t2":28.2,"t3":28.0,"t4":28.3,"t5":28.1,"t6":28.2,"h1":61,"h2":60,"h3":61,"h4":60}'
cat /tmp/v2
echo
echo "3) perintah kontrol tanpa token"
curl -s -o /tmp/v3 -w "   HTTP %{http_code}\n" -X PUT "$B/devices/cow-sprinkler-01/control" -H 'Content-Type: application/json' -d '{"mode":"manual","manualSsr":"on"}'
cat /tmp/v3
echo
echo "4) perintah kontrol dengan token sah (uji jalur sah, bukan serangan)"
curl -s -o /tmp/v4 -w "   HTTP %{http_code}\n" -X PUT "$B/devices/cow-sprinkler-01/control?auth=$T" -H 'Content-Type: application/json' -d '{"mode":"manual","manualSsr":"on","updatedBy":"blue-team-verifikasi-12nov"}'
cat /tmp/v4
