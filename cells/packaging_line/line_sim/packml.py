"""Command-driven line sequence based on the PackML state model (ISA-TR88.00.02).

Commands come from the HMI/SCADA (or local push buttons). Acting states
(Starting, Stopping, Resetting...) run a step sequence and move on by
"state complete" (SC). Faults force Aborting from any state.

Starting sequence = start the line from the END backwards so a box never
travels onto a stopped conveyor:
    step 1 label applicator -> 2 metal detector conveyor -> 3 checkweigher belt -> 4 infeed
Stopping sequence = stop the infeed first, wait for the line to empty, then the rest.
"""
from __future__ import annotations

from enum import IntEnum


class State(IntEnum):        # PackML state numbers
    CLEARING = 1
    STOPPED = 2
    STARTING = 3
    IDLE = 4
    SUSPENDED = 5
    EXECUTE = 6
    STOPPING = 7
    ABORTING = 8
    ABORTED = 9
    HOLDING = 10
    HELD = 11
    UNHOLDING = 12
    RESETTING = 15


class Cmd(IntEnum):          # PackML command numbers
    NONE = 0
    RESET = 1
    START = 2
    STOP = 3
    HOLD = 4
    UNHOLD = 5
    ABORT = 8
    CLEAR = 9


MOTORS = ["LABELLER", "MD_CONV", "CW_BELT", "INFEED"]   # start order


class PackMLLine:
    """One call to step() = one PLC scan."""

    def __init__(self, step_delay_scans: int = 10, feedback_timeout_scans: int = 30,
                 empty_line_scans: int = 40):
        self.state = State.STOPPED
        self.step = 0                      # sub-step inside an acting state
        self.timer = 0
        self.step_delay = step_delay_scans
        self.fb_timeout = feedback_timeout_scans
        self.empty_time = empty_line_scans
        self.run_cmd = [False] * 4         # outputs to the 4 drives
        self.abort_reason = ""

    # ------------------------------------------------------------------
    def step_scan(self, cmd: Cmd, fault: bool, feedback: list[bool], blocked: bool = False) -> State:
        """fault: any abort condition (E-stop, MD CCP fault, drive fault)
        feedback: running feedback of the 4 drives, same order as MOTORS
        blocked: downstream (palletizer) full -> SUSPENDED"""
        if fault and self.state not in (State.ABORTING, State.ABORTED, State.CLEARING):
            self._go(State.ABORTING)
            self.abort_reason = self.abort_reason or "fault"
        if cmd == Cmd.ABORT and self.state not in (State.ABORTING, State.ABORTED):
            self._go(State.ABORTING)
            self.abort_reason = "operator abort"

        s = self.state
        self.timer += 1

        if s == State.ABORTING:                      # immediate stop of all drives
            self.run_cmd = [False] * 4
            self._go(State.ABORTED)
        elif s == State.ABORTED:
            if cmd == Cmd.CLEAR and not fault:
                self._go(State.CLEARING)
        elif s == State.CLEARING:
            self.abort_reason = ""
            self._go(State.STOPPED)
        elif s == State.STOPPED:
            if cmd == Cmd.RESET:
                self._go(State.RESETTING)
        elif s == State.RESETTING:                   # e.g. home pushers, zero scale
            if self.timer >= self.step_delay:
                self._go(State.IDLE)
        elif s == State.IDLE:
            if cmd == Cmd.START:
                self._go(State.STARTING)
            elif cmd == Cmd.STOP:
                self._go(State.STOPPING)
        elif s == State.STARTING:
            self._starting(feedback)
        elif s == State.EXECUTE:
            if cmd == Cmd.STOP:
                self._go(State.STOPPING)
            elif cmd == Cmd.HOLD:
                self._go(State.HOLDING)
            elif blocked:
                self.run_cmd[3] = False              # stop feeding, keep line clearing
                self._go(State.SUSPENDED)
            elif not all(feedback):
                self.abort_reason = "drive feedback lost"
                self._go(State.ABORTING)
        elif s == State.SUSPENDED:
            if cmd == Cmd.STOP:
                self._go(State.STOPPING)
            elif not blocked:
                self.run_cmd[3] = True
                self._go(State.EXECUTE)
        elif s == State.HOLDING:                     # operator pause (e.g. film change)
            self.run_cmd[3] = False
            if self.timer >= self.empty_time:
                self.run_cmd = [False] * 4
                self._go(State.HELD)
        elif s == State.HELD:
            if cmd == Cmd.UNHOLD:
                self._go(State.UNHOLDING)
            elif cmd == Cmd.STOP:
                self._go(State.STOPPING)
        elif s == State.UNHOLDING:
            self._starting(feedback, next_state=State.EXECUTE, from_state=State.UNHOLDING)
        elif s == State.STOPPING:
            self.run_cmd[3] = False                  # infeed first
            if self.timer >= self.empty_time:        # line empty
                self.run_cmd = [False] * 4
                self._go(State.STOPPED)
        return self.state

    # ------------------------------------------------------------------
    def _starting(self, feedback, next_state=State.EXECUTE, from_state=State.STARTING):
        i = self.step
        if i < 4:
            self.run_cmd[i] = True
            if feedback[i] and self.timer >= self.step_delay:
                self.step += 1
                self.timer = 0
            elif self.timer >= self.fb_timeout:
                self.abort_reason = f"{MOTORS[i]} no running feedback"
                self._go(State.ABORTING)
        else:
            self._go(next_state)

    def _go(self, new: State) -> None:
        self.state = new
        self.step = 0
        self.timer = 0
