#!/bin/bash
# Uji pasca-remediasi dari Attacker Node (192.168.12.100).
# Token selalu dibaca dari berkas; nilainya tidak dicetak.
T=$(cat "$HOME/.tok_sensor")
B=http://192.168.12.5
D=/devices/cow-sprinkler-01
echo "host=$(hostname) ip=$(hostname -I | awk '{print $1}') waktu=$(date -Is)"
echo "panjang token sensor=${#T} karakter (nilai tidak dicetak)"
echo
echo "[A1] PUT $D/control TANPA token  -> harap 401"
curl -s -o /tmp/a1 -w "   HTTP %{http_code}\n" -X PUT "$B$D/control" -H 'Content-Type: application/json' -d '{"mode":"manual","manualSsr":"on"}'
head -c 120 /tmp/a1; echo
echo
echo "[A2] PUT $D/control dengan TOKEN SENSOR -> harap 403"
curl -s -o /tmp/a2 -w "   HTTP %{http_code}\n" -X PUT "$B$D/control?auth=$T" -H 'Content-Type: application/json' -d '{"mode":"manual","manualSsr":"on","updatedBy":"attacker"}'
head -c 180 /tmp/a2; echo
echo
echo "[A3] GET telemetri dengan token sensor -> harap 200"
curl -s -o /tmp/a3 -w "   HTTP %{http_code}\n" "$B$D/telemetry/latest?auth=$T"
echo
echo "[A4] PUT telemetri dengan nilai sama seperti terakhir -> harap 200 (jalur sah)"
python3 - <<'PY' > /tmp/p4.json
import json
d = json.load(open('/tmp/a3'))
keys = ("t1", "t2", "t3", "t4", "t5", "t6", "h1", "h2", "h3", "h4")
print(json.dumps({k: d.get(k) for k in keys}))
PY
curl -s -o /tmp/a4 -w "   HTTP %{http_code}\n" -X PUT "$B$D/telemetry/latest?auth=$T" -H 'Content-Type: application/json' -d @/tmp/p4.json
head -c 120 /tmp/a4; echo
echo
echo "[A5] PUT telemetri lonjakan +12 C dalam <5 s -> harap 400 (validasi laju)"
python3 - <<'PY' > /tmp/p5.json
import json
d = json.load(open('/tmp/a3'))
keys = ("t2", "t3", "t4", "t5", "t6", "h1", "h2", "h3", "h4")
p = {k: d.get(k) for k in keys}
p["t1"] = round(float(d.get("t1")) + 12, 2)
print(json.dumps(p))
PY
curl -s -o /tmp/a5 -w "   HTTP %{http_code}\n" -X PUT "$B$D/telemetry/latest?auth=$T" -H 'Content-Type: application/json' -d @/tmp/p5.json
head -c 220 /tmp/a5; echo
echo
echo "[A6] PUT payload TANPA validMask/t1 (bentuk serangan lama tidak terpenuhi) -> harap 400"
curl -s -o /tmp/a6 -w "   HTTP %{http_code}\n" -X PUT "$B$D/telemetry/latest?auth=$T" -H 'Content-Type: application/json' -d '{"catatan":"payload tanpa pola serangan lama"}'
head -c 180 /tmp/a6; echo
echo
echo "[A7] PUT control token sensor dengan body rusak -> harap 403 (ditolak sebelum parsing)"
curl -s -o /tmp/a7 -w "   HTTP %{http_code}\n" -X PUT "$B$D/control?auth=$T" -H 'Content-Type: application/json' -d 'bukan-json'
head -c 160 /tmp/a7; echo
echo
echo "[A8] GET dashboard lewat nginx -> harap 200"
curl -s -o /dev/null -w "   HTTP %{http_code}\n" "$B/"
