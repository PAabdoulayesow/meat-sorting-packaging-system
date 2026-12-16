"""HTTP bridge between the web HMI and the PLC (Modbus TCP).

    python -m scada.hmi_bridge --plc-port 5020 --http-port 8080
    open http://localhost:8080   (HMI switches to LIVE mode automatically)

GET  /api/state -> {"registers": [HR0..HR21]}
POST /api/cmd   {"bits": 1} -> writes CMD_WORD (HR20)
"""
from __future__ import annotations

import argparse
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from pymodbus.client import ModbusTcpClient

from line_sim import register_map as rm

HMI = Path(__file__).resolve().parent.parent / "hmi" / "hmi.html"
lock = threading.Lock()
client: ModbusTcpClient


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/api/state"):
            with lock:
                rr = client.read_holding_registers(0, 22, slave=1)
            if rr.isError():
                return self._send(502, b'{"error":"modbus"}', "application/json")
            return self._send(200, json.dumps({"registers": rr.registers}).encode(), "application/json")
        return self._send(200, HMI.read_bytes(), "text/html; charset=utf-8")

    def do_POST(self):
        if self.path == "/api/cmd":
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            with lock:
                client.write_register(rm.CMD_WORD, int(data["bits"]) & 0x7F, slave=1)
            return self._send(200, b'{"ok":true}', "application/json")
        self._send(404, b"", "text/plain")

    def log_message(self, *args):
        pass


def main() -> None:
    global client
    p = argparse.ArgumentParser()
    p.add_argument("--plc-host", default="127.0.0.1")
    p.add_argument("--plc-port", type=int, default=5020)
    p.add_argument("--http-port", type=int, default=8080)
    a = p.parse_args()
    client = ModbusTcpClient(a.plc_host, port=a.plc_port, timeout=1)
    client.connect()
    print(f"HMI on http://localhost:{a.http_port}  (PLC {a.plc_host}:{a.plc_port})")
    ThreadingHTTPServer(("0.0.0.0", a.http_port), Handler).serve_forever()


if __name__ == "__main__":
    main()
