set -e
BK=/home/smartcow-lab/data.prev-20261112-111559/state.json
ST=/home/smartcow-lab/data/state.json
T=$(grep -E '^SMARTCOW_TOKEN=' /home/smartcow-lab/.env | cut -d= -f2-)
echo "== 1. Hash state.json sebelum uji =="
sha256sum "$ST"
echo
echo "== 2. Tulis kontrol lewat token sah dengan penanda penyerang (simulasi perubahan tidak sah) =="
curl -s -o /dev/null -w "   HTTP %{http_code}\n" -X PUT "http://127.0.0.1/devices/cow-sprinkler-01/control?auth=$T" -H 'Content-Type: application/json' -d '{"mode":"manual","manualSsr":"on","updatedBy":"attacker-uji-12nov"}'
sha256sum "$ST"
grep -E '"updatedBy"|"manualSsr"|"mode"' "$ST" | head -3
echo
echo "== 3. Restore dari cadangan 12 Nov 11:15 =="
sha256sum "$BK"
install -o smartcow -g smartcow -m 600 "$BK" "$ST"
sha256sum "$ST"
echo
echo "== 4. Isi state setelah restore =="
grep -E '"updatedBy"|"manualSsr"|"mode"' "$ST" | head -3
echo
echo "== 5. Baca lewat API (kontrol) =="
curl -s "http://127.0.0.1/devices/cow-sprinkler-01/control" | head -20
