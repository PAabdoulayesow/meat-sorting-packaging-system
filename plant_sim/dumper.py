"""TRM-DMP-01 hydraulic combo bin dumper — sequence and interlocks (mirrors plc/FB_ComboDumper.st).

Hydraulics (see repo 2, HYD-201): HPU pump + relief valve, 4/3 closed-centre valve for the
lift cylinder with counterbalance valve (load holds if a hose bursts or power is lost),
4/3 valve for the clamp, pressure transmitter on the clamp line.

Steps: 0 IDLE -> 1 CLAMP -> 2 RAISE -> 3 DUMP (hold at top) -> 4 LOWER -> 5 UNCLAMP -> 0
Any interlock lost during motion -> 9 STOPPED: all valves to centre (load held), restart only by reset.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class DumperInputs:
    start: bool = False
    reset: bool = False
    guard_closed: bool = True        # light curtain / gate switch through safety relay
    bin_present: bool = True
    hpu_running: bool = True
    system_bar: float = 140.0        # PT on HPU outlet
    clamp_bar: float = 0.0           # PT on clamp line
    ls_down: bool = True
    ls_up: bool = False


@dataclass
class DumperOutputs:
    clamp_close: bool = False
    clamp_open: bool = False
    lift_up: bool = False
    lift_down: bool = False


class ComboDumper:
    MIN_SYSTEM_BAR = 100.0
    MIN_CLAMP_BAR = 80.0
    DUMP_SCANS = 30            # hold at top (3 s at 100 ms)
    STEP_TIMEOUT = 150         # 15 s

    def __init__(self):
        self.step = 0
        self.t = 0
        self.fault = ""

    def scan(self, i: DumperInputs) -> DumperOutputs:
        o = DumperOutputs()
        self.t += 1
        moving = self.step in (1, 2, 3, 4, 5)
        if moving and (not i.guard_closed or not i.hpu_running or i.system_bar < self.MIN_SYSTEM_BAR):
            self._stop("guard open" if not i.guard_closed else "HPU / pressure lost")
        if moving and self.step in (2, 3, 4) and i.clamp_bar < self.MIN_CLAMP_BAR:
            self._stop("clamp pressure lost - bin may slip")
        if moving and self.t > self.STEP_TIMEOUT:
            self._stop(f"step {self.step} timeout")

        if self.step == 0:
            if i.start and i.guard_closed and i.bin_present and i.hpu_running and i.ls_down \
                    and i.system_bar >= self.MIN_SYSTEM_BAR:
                self._go(1)
        elif self.step == 1:
            o.clamp_close = True
            if i.clamp_bar >= self.MIN_CLAMP_BAR:
                self._go(2)
        elif self.step == 2:
            o.clamp_close = True                          # keep clamp pressurised
            o.lift_up = True
            if i.ls_up:
                self._go(3)
        elif self.step == 3:
            o.clamp_close = True
            if self.t >= self.DUMP_SCANS:
                self._go(4)
        elif self.step == 4:
            o.clamp_close = True
            o.lift_down = True
            if i.ls_down:
                self._go(5)
        elif self.step == 5:
            o.clamp_open = True
            if i.clamp_bar < 5:
                self._go(0)
        elif self.step == 9:
            if i.reset and i.guard_closed and i.hpu_running:
                self.fault = ""
                self._go(0 if i.ls_down else 4)            # resume lowering if stopped in the air
        return o

    def _go(self, s: int) -> None:
        self.step, self.t = s, 0

    def _stop(self, why: str) -> None:
        self.fault = why
        self._go(9)
