"""Soft-PLC simulator of the packaging line, exposed as a Modbus TCP server.

Run:  python -m line_sim.plc_sim --port 5020
Then connect the SCADA client, Ignition, Modbus Poll or Wireshark to it.
(Port 502 is the Modbus standard; 5020 avoids needing admin rights.)

Options to inject faults for troubleshooting practice:
  --contamination 0.05   share of packs carrying metal
  --reject-fail 0.2      share of rejects the confirm sensor misses (-> line stop)
"""
from __future__ import annotations

import argparse
import asyncio
import random
from datetime import date

from pymodbus.datastore import (ModbusSequentialDataBlock, ModbusServerContext,
                                ModbusSlaveContext)
from pymodbus.server import StartAsyncTcpServer

from . import register_map as rm
from .packml import Cmd, PackMLLine, State
from .model import (MetalDetectorReject, MDState, ProductRecipe, StabilityFilter,
                    WeighMode, WeighResult, classify, gs1_128_label)

RECIPES = {
    1: ProductRecipe("1001", "AAA Striploin boxed", "0062000012345", WeighMode.CATCH,
                     tare_g=850, min_g=18_000, max_g=32_000),
    2: ProductRecipe("2001", "Lean ground beef 1 kg", "0062000067890", WeighMode.FIXED,
                     tare_g=25, nominal_g=1_000, tolerance_g=15),
}


class Line:
    SCAN_MS = 100

    def __init__(self, ctx: ModbusServerContext, contamination: float, reject_fail: float):
        self.ctx = ctx
        self.contamination = contamination
        self.reject_fail = reject_fail
        self.seq = PackMLLine(step_delay_scans=10, feedback_timeout_scans=30, empty_line_scans=30)
        self.motor_fb = [False] * 4
        self.blocked_ticks = 0
        self.recipe_no = 1
        self.md = MetalDetectorReject(distance_pulses=40, confirm_window_pulses=15)
        self.stab = StabilityFilter(band_g=20, samples=5)
        self.counts = {"acc": 0, "rw": 0, "rm": 0}
        self.serial = 0
        self.unstable_streak = 0
        self.alarms = 0
        self.heartbeat = 0
        self.ticks_to_next_box = 10
        self.confirm_due_in: int | None = None

    # -- Modbus helpers ----------------------------------------------------
    def _get(self, addr: int) -> int:
        return self.ctx[0].getValues(3, addr, 1)[0]

    def _set(self, addr: int, *values: int) -> None:
        self.ctx[0].setValues(3, addr, list(values))

    # -- one PLC scan --------------------------------------------------------
    @property
    def running(self) -> bool:
        return self.seq.state in (State.EXECUTE, State.SUSPENDED, State.STOPPING, State.HOLDING)

    def scan(self) -> None:
        self.heartbeat = (self.heartbeat + 1) & 0xFFFF
        cmd_word = self._get(rm.CMD_WORD)
        self._set(rm.CMD_WORD, 0)                       # commands are one-shot
        cmd = Cmd.NONE
        for bit, c in ((rm.CMD_ABORT, Cmd.ABORT), (rm.CMD_STOP, Cmd.STOP), (rm.CMD_HOLD, Cmd.HOLD),
                       (rm.CMD_UNHOLD, Cmd.UNHOLD), (rm.CMD_CLEAR, Cmd.CLEAR),
                       (rm.CMD_RESET, Cmd.RESET), (rm.CMD_START, Cmd.START)):
            if cmd_word & bit:
                cmd = c
                break
        if cmd == Cmd.CLEAR and self.md.state == MDState.FAULT:
            self.md.reset()                             # keyed clear of the CCP fault
            self.alarms &= ~0b11
        sel = self._get(rm.RECIPE_SELECT)
        if sel in RECIPES and self.seq.state in (State.STOPPED, State.IDLE):
            self.recipe_no = sel

        # downstream palletizer: occasionally full for a few seconds
        if self.seq.state == State.EXECUTE and random.random() < 0.004:
            self.blocked_ticks = 30
        blocked = self.blocked_ticks > 0
        self.blocked_ticks = max(0, self.blocked_ticks - 1)

        fault = self.md.state == MDState.FAULT
        state = self.seq.step_scan(cmd, fault, list(self.motor_fb), blocked)
        self.motor_fb = list(self.seq.run_cmd)          # drives follow their run command
        self.alarms = self.alarms | 0b1000000 if blocked else self.alarms & ~0b1000000
        if state == State.ABORTED and not fault and self.seq.abort_reason:
            self.alarms |= 0b10000000
        if state != State.ABORTED:
            self.alarms &= ~0b10000000

        detect = False
        confirm = False
        if self.seq.run_cmd[2] and self.seq.run_cmd[3]:  # boxes flow while belt + infeed run
            self.ticks_to_next_box -= 1
            if self.ticks_to_next_box <= 0:
                self.ticks_to_next_box = random.randint(8, 14)
                detect = self._weigh_box()
        if self.seq.run_cmd[1]:
            if self.confirm_due_in is not None:
                self.confirm_due_in -= 1
                if self.confirm_due_in <= 0:
                    confirm = random.random() > self.reject_fail
                    self.confirm_due_in = None
            fire = self.md.step(pulses=1, detect=detect, reject_confirm=confirm, md_healthy=True)
            if fire:
                self.counts["rm"] += 1
                self.confirm_due_in = 3
            if self.md.state == MDState.FAULT:
                self.alarms |= 0b10 if "not confirmed" in self.md.fault_text else 0b01

        line_state = 2 if state in (State.ABORTING, State.ABORTED) else int(self.running)
        motor_bits = sum(1 << i for i, on in enumerate(self.motor_fb) if on)
        self._set(rm.HEARTBEAT, self.heartbeat)
        self._set(rm.LINE_STATE, line_state)
        self._set(rm.ALARM_WORD, self.alarms)
        self._set(rm.RECIPE_ACTIVE, self.recipe_no)
        self._set(rm.CNT_ACCEPT, self.counts["acc"] & 0xFFFF, self.counts["rw"] & 0xFFFF,
                  self.counts["rm"] & 0xFFFF, int(self.md.state))
        self._set(rm.SPEED_BPM_X10, 545 if state == State.EXECUTE else 0)
        self._set(rm.PACKML_STATE, int(state), self.seq.step, motor_bits)

    def _weigh_box(self) -> bool:
        r = RECIPES[self.recipe_no]
        if r.mode == WeighMode.CATCH:
            true_net = random.randint(r.min_g - 1500, r.max_g + 800)
        else:
            true_net = int(random.gauss(r.nominal_g + 5, 10))
        self.stab.reset()
        stable = False
        for _ in range(8):                    # scale samples while the box sits on the weigh belt
            stable = self.stab.update(true_net + r.tare_g + random.randint(-6, 6))
        if random.random() < 0.03:
            stable = False                    # vibration / box touching a guide rail
        result = classify(true_net, stable, r)
        self.unstable_streak = self.unstable_streak + 1 if result == WeighResult.UNSTABLE else 0
        self.alarms = self.alarms | 0b100 if self.unstable_streak >= 3 else self.alarms & ~0b100
        if result == WeighResult.ACCEPT:
            self.counts["acc"] += 1
            self.serial += 1
            label = gs1_128_label(r.gtin, true_net, date.today(), f"{self.serial:06d}")
            self._set(rm.LAST_SERIAL, self.serial & 0xFFFF)
            print(f"LABEL {label['hri']}")
        else:
            self.counts["rw"] += 1
        self._set(rm.LAST_RESULT, int(result))
        self._set(rm.LAST_NET_HI, *rm.split32(true_net))
        return random.random() < self.contamination


async def run(port: int, contamination: float, reject_fail: float) -> None:
    store = ModbusSlaveContext(hr=ModbusSequentialDataBlock(0, [0] * (rm.SIZE + 1)), zero_mode=True)
    ctx = ModbusServerContext(slaves=store, single=True)
    line = Line(ctx, contamination, reject_fail)
    line._set(rm.RECIPE_SELECT, 1)

    async def loop():
        while True:
            line.scan()
            await asyncio.sleep(Line.SCAN_MS / 1000)

    asyncio.create_task(loop())
    print(f"PLC simulator listening on Modbus TCP port {port} (unit id 1)")
    await StartAsyncTcpServer(context=ctx, address=("0.0.0.0", port))


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=5020)
    p.add_argument("--contamination", type=float, default=0.03)
    p.add_argument("--reject-fail", type=float, default=0.0)
    a = p.parse_args()
    asyncio.run(run(a.port, a.contamination, a.reject_fail))


if __name__ == "__main__":
    main()
