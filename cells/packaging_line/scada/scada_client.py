"""Minimal SCADA / historian client.

Polls the line PLC over Modbus TCP, raises and clears alarms (ISA-18.2 style
states), logs every box and every alarm into SQLite, and accepts operator
commands from the keyboard.

Run (second terminal, simulator already running):
    python -m scada.scada_client --host 127.0.0.1 --port 5020

Keys (letter + Enter): r reset, s start, t stop, h hold, u unhold, a abort, c clear, q quit
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

from pymodbus.client import ModbusTcpClient

from line_sim import register_map as rm

ROOT = Path(__file__).resolve().parent.parent
RESULT_TXT = {0: "-", 1: "ACCEPT", 2: "UNDER", 3: "OVER", 4: "UNSTABLE"}
STATE_TXT = {0: "STOPPED", 1: "RUNNING", 2: "FAULTED"}
PACKML_TXT = {1: "CLEARING", 2: "STOPPED", 3: "STARTING", 4: "IDLE", 5: "SUSPENDED", 6: "EXECUTE",
              7: "STOPPING", 8: "ABORTING", 9: "ABORTED", 10: "HOLDING", 11: "HELD", 12: "UNHOLDING",
              15: "RESETTING"}


def open_db(path: Path) -> sqlite3.Connection:
    db = sqlite3.connect(path, check_same_thread=False)
    db.executescript((ROOT / "sql" / "schema.sql").read_text())
    return db


class Scada:
    def __init__(self, host: str, port: int, db_path: Path):
        self.client = ModbusTcpClient(host, port=port, timeout=1)
        self.db = open_db(db_path)
        self.prev_alarms = 0
        self.prev_heartbeat = None
        self.stale_polls = 0
        self.prev_counts = None
        self.lock = threading.Lock()

    def write_cmd(self, bit: int) -> None:
        with self.lock:
            self.client.write_register(rm.CMD_WORD, bit, slave=1)

    def poll(self) -> None:
        with self.lock:
            rr = self.client.read_holding_registers(0, 22, slave=1)
        if rr.isError():
            print("COMM ERROR", rr)
            return
        r = rr.registers
        now = datetime.now().isoformat(timespec="seconds")

        # communication watchdog: heartbeat must change
        if r[rm.HEARTBEAT] == self.prev_heartbeat:
            self.stale_polls += 1
            if self.stale_polls == 5:
                self._alarm(now, "COMM_STALE", "PLC heartbeat frozen", "HIGH", "ACTIVE")
        else:
            if self.stale_polls >= 5:
                self._alarm(now, "COMM_STALE", "PLC heartbeat frozen", "HIGH", "CLEARED")
            self.stale_polls = 0
        self.prev_heartbeat = r[rm.HEARTBEAT]

        # alarm edges
        alarms = r[rm.ALARM_WORD]
        for bit, (tag, text, prio) in rm.ALARM_BITS.items():
            was, now_on = self.prev_alarms >> bit & 1, alarms >> bit & 1
            if now_on and not was:
                self._alarm(now, tag, text, prio, "ACTIVE")
            elif was and not now_on:
                self._alarm(now, tag, text, prio, "CLEARED")
        self.prev_alarms = alarms

        # production log: a counter change means a new box was decided
        counts = (r[rm.CNT_ACCEPT], r[rm.CNT_REJ_WEIGHT], r[rm.CNT_REJ_METAL])
        if self.prev_counts is not None and counts[:2] != self.prev_counts[:2]:
            net = rm.join32(r[rm.LAST_NET_HI], r[rm.LAST_NET_LO])
            self.db.execute(
                "INSERT INTO box_log(ts, recipe, result, net_g, serial) VALUES (?,?,?,?,?)",
                (now, r[rm.RECIPE_ACTIVE], RESULT_TXT[r[rm.LAST_RESULT]], net, r[rm.LAST_SERIAL]))
        if self.prev_counts is not None and counts[2] != self.prev_counts[2]:
            self.db.execute("INSERT INTO metal_reject(ts, recipe) VALUES (?,?)",
                            (now, r[rm.RECIPE_ACTIVE]))
        self.prev_counts = counts
        self.db.commit()

        net = rm.join32(r[rm.LAST_NET_HI], r[rm.LAST_NET_LO])
        sys.stdout.write(
            f"\r{PACKML_TXT.get(r[rm.PACKML_STATE], '?'):9} recipe {r[rm.RECIPE_ACTIVE]} | "
            f"last {RESULT_TXT.get(r[rm.LAST_RESULT], '?'):8} {net / 1000:7.2f} kg | "
            f"OK {counts[0]:5} rejW {counts[1]:4} rejMD {counts[2]:3} | alarms 0x{alarms:02X}   ")
        sys.stdout.flush()

    def _alarm(self, ts: str, tag: str, text: str, prio: str, state: str) -> None:
        self.db.execute("INSERT INTO alarm_log(ts, tag, message, priority, state) VALUES (?,?,?,?,?)",
                        (ts, tag, text, prio, state))
        print(f"\n[{ts}] ALARM {state:7} {prio:8} {tag}: {text}")


def keyboard(scada: Scada, stop: threading.Event) -> None:
    keys = {"s": rm.CMD_START, "t": rm.CMD_STOP, "r": rm.CMD_RESET, "h": rm.CMD_HOLD,
            "u": rm.CMD_UNHOLD, "a": rm.CMD_ABORT, "c": rm.CMD_CLEAR}
    for line in sys.stdin:
        k = line.strip().lower()
        if k == "q":
            stop.set()
            return
        if k in keys:
            scada.write_cmd(keys[k])


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=5020)
    p.add_argument("--db", default=str(ROOT / "line_history.db"))
    p.add_argument("--seconds", type=float, default=0, help="auto-stop after N s (0 = run until q)")
    p.add_argument("--autostart", action="store_true")
    a = p.parse_args()
    scada = Scada(a.host, a.port, Path(a.db))
    if not scada.client.connect():
        sys.exit(f"Cannot connect to {a.host}:{a.port}")
    stop = threading.Event()
    threading.Thread(target=keyboard, args=(scada, stop), daemon=True).start()
    if a.autostart:                      # PackML: Reset -> Idle -> Start
        scada.write_cmd(rm.CMD_RESET)
        time.sleep(2)
        scada.write_cmd(rm.CMD_START)
    t0 = time.time()
    while not stop.is_set() and (a.seconds == 0 or time.time() - t0 < a.seconds):
        scada.poll()
        time.sleep(0.5)
    print()


if __name__ == "__main__":
    main()
