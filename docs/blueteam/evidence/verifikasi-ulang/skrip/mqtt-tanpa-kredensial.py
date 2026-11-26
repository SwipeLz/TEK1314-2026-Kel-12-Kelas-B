#!/usr/bin/env python3
"""Percobaan MQTT tanpa kredensial: CONNECT + PUBLISH topik kontrol, lalu baca CONNACK."""
import socket, struct, time

HOST, PORT = "192.168.12.5", 1883
TOPIC = b"cow-sprinkler-01/control"


def s(x):
    return struct.pack("!H", len(x)) + x


def main():
    sk = socket.create_connection((HOST, PORT), timeout=8)
    sk.settimeout(1.0)
    body = s(b"MQTT") + bytes([4, 0x02]) + struct.pack("!H", 30) + s(b"kel12-probe")
    sk.sendall(bytes([0x10, len(body)]) + body)
    out = b""
    end = time.time() + 3
    while time.time() < end:
        try:
            d = sk.recv(64)
            if not d:
                break
            out += d
        except socket.timeout:
            continue
    print("CONNACK mentah =", out.hex() or "(kosong)")
    if len(out) >= 4:
        print("CONNACK return code =", out[3])
    try:
        sk.sendall(bytes([0x30, len(s(TOPIC)) + 2]) + s(TOPIC) + b"{}")
        print("PUBLISH topik kontrol terkirim tanpa kredensial (ditolak server bila koneksi diputus)")
    except OSError as exc:
        print("PUBLISH gagal:", exc)
    sk.close()


if __name__ == "__main__":
    main()
