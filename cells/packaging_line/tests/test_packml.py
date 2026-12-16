"""FAT for the command-driven sequence (PackML)."""
from line_sim.packml import Cmd, PackMLLine, State

OK = [True] * 4


def run(line, n, cmd=Cmd.NONE, fault=False, fb=None, blocked=False):
    fb = fb if fb is not None else list(line.run_cmd)   # drives follow their run command
    line.step_scan(cmd, fault, fb, blocked)
    for _ in range(n - 1):
        line.step_scan(Cmd.NONE, fault, list(line.run_cmd) if fb is None else fb, blocked)
    return line.state


def to_execute(line):
    run(line, 1, Cmd.RESET)
    run(line, 15)
    assert line.state == State.IDLE
    line.step_scan(Cmd.START, False, list(line.run_cmd))
    for _ in range(80):
        line.step_scan(Cmd.NONE, False, list(line.run_cmd))
    assert line.state == State.EXECUTE


def test_start_requires_reset_first():
    line = PackMLLine()
    run(line, 5, Cmd.START)
    assert line.state == State.STOPPED


def test_starting_sequence_order_downstream_first():
    line = PackMLLine()
    run(line, 1, Cmd.RESET); run(line, 15)
    line.step_scan(Cmd.START, False, [False] * 4)
    order = []
    for _ in range(80):
        before = list(line.run_cmd)
        line.step_scan(Cmd.NONE, False, list(line.run_cmd))
        for i, (b, a) in enumerate(zip(before, line.run_cmd)):
            if a and not b:
                order.append(i)
    assert order == [0, 1, 2, 3] and line.state == State.EXECUTE


def test_missing_feedback_during_starting_aborts():
    line = PackMLLine()
    run(line, 1, Cmd.RESET); run(line, 15)
    line.step_scan(Cmd.START, False, [False] * 4)
    for _ in range(60):
        line.step_scan(Cmd.NONE, False, [True, False, False, False])   # MD conveyor never runs
    assert line.state == State.ABORTED and "MD_CONV" in line.abort_reason


def test_fault_in_execute_aborts_and_needs_clear_then_reset():
    line = PackMLLine(); to_execute(line)
    run(line, 2, fault=True)
    assert line.state == State.ABORTED and line.run_cmd == [False] * 4
    run(line, 3, Cmd.CLEAR, fault=True)
    assert line.state == State.ABORTED            # cannot clear while fault present
    run(line, 3, Cmd.CLEAR)
    assert line.state == State.STOPPED


def test_stopping_stops_infeed_first():
    line = PackMLLine(); to_execute(line)
    line.step_scan(Cmd.STOP, False, OK)
    line.step_scan(Cmd.NONE, False, OK)
    assert line.run_cmd == [True, True, True, False]
    for _ in range(50):
        line.step_scan(Cmd.NONE, False, OK)
    assert line.state == State.STOPPED and line.run_cmd == [False] * 4


def test_hold_and_unhold():
    line = PackMLLine(); to_execute(line)
    line.step_scan(Cmd.HOLD, False, OK)
    for _ in range(50):
        line.step_scan(Cmd.NONE, False, list(line.run_cmd))
    assert line.state == State.HELD
    line.step_scan(Cmd.UNHOLD, False, list(line.run_cmd))
    for _ in range(80):
        line.step_scan(Cmd.NONE, False, list(line.run_cmd))
    assert line.state == State.EXECUTE


def test_blocked_downstream_suspends_then_resumes():
    line = PackMLLine(); to_execute(line)
    line.step_scan(Cmd.NONE, False, OK, blocked=True)
    assert line.state == State.SUSPENDED and not line.run_cmd[3]
    line.step_scan(Cmd.NONE, False, OK, blocked=False)
    assert line.state == State.EXECUTE and line.run_cmd[3]
