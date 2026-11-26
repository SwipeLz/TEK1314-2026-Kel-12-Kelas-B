ctl() { python3 -c "import json,sys,hashlib;d=json.load(open(sys.argv[1]));print(hashlib.sha256(json.dumps(d.get('control',{}),sort_keys=True).encode()).hexdigest(), json.dumps(d.get('control',{}),sort_keys=True))" "$1"; }
echo "control state aktif :"; ctl /home/smartcow-lab/data/state.json
echo "control cadangan    :"; ctl /home/smartcow-lab/data.prev-20261112-111559/state.json
echo
echo "hash seluruh berkas (berubah tiap 2 detik karena simulator menulis telemetri):"
sha256sum /home/smartcow-lab/data/state.json
