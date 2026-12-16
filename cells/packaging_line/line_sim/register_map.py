"""Modbus TCP register map shared by the PLC simulator and the SCADA client.

Addresses are 0-based holding registers (function codes 03 / 06 / 16).
In Ignition or Modbus Poll with 1-based addressing, add 1 (HR 0 -> 40001).
The same map is documented in docs/04-communication-architecture.md.
"""

HEARTBEAT = 0          # increments every PLC scan cycle (comm watchdog)
LINE_STATE = 1         # 0 stopped, 1 running, 2 faulted
ALARM_WORD = 2         # bit field, see ALARM_BITS
LAST_RESULT = 3        # WeighResult enum
LAST_NET_HI = 4        # last net weight in grams, 32-bit split (high word)
LAST_NET_LO = 5        # (low word)
RECIPE_ACTIVE = 6
CNT_ACCEPT = 7
CNT_REJ_WEIGHT = 8
CNT_REJ_METAL = 9
MD_STATE = 10          # MDState enum
LAST_SERIAL = 11       # last box serial number
SPEED_BPM_X10 = 12     # boxes per minute x 10
PACKML_STATE = 13      # PackML state number (see line_sim/packml.py)
SEQ_STEP = 14          # step inside an acting state (Starting 0..4)
MOTOR_BITS = 15        # bit0 labeller, bit1 MD conveyor, bit2 checkweigher belt, bit3 infeed (running feedback)

CMD_WORD = 20          # written by SCADA/HMI: bit0 start, bit1 stop, bit2 reset, bit3 hold,
                       # bit4 unhold, bit5 abort, bit6 clear (one-shot, PLC clears it)
RECIPE_SELECT = 21     # written by SCADA

SIZE = 32

ALARM_BITS = {
    0: ("MD_FAULT", "Metal detector fault / healthy signal lost", "HIGH"),
    1: ("REJECT_NOT_CONFIRMED", "Metal reject not confirmed - line stopped", "CRITICAL"),
    2: ("WEIGH_UNSTABLE", "Checkweigher reading unstable (3 in a row)", "MEDIUM"),
    3: ("REJECT_BIN_FULL", "Reject bin full", "MEDIUM"),
    4: ("ESTOP", "Emergency stop pressed", "CRITICAL"),
    5: ("MD_TEST_DUE", "Metal detector verification test overdue", "HIGH"),
    6: ("DOWNSTREAM_BLOCKED", "Palletizer full - line suspended", "LOW"),
    7: ("SEQ_ABORT", "Sequence aborted (drive feedback / operator)", "HIGH"),
}

CMD_START = 0x0001
CMD_STOP = 0x0002
CMD_RESET = 0x0004
CMD_HOLD = 0x0008
CMD_UNHOLD = 0x0010
CMD_ABORT = 0x0020
CMD_CLEAR = 0x0040


def split32(value: int) -> tuple[int, int]:
    value &= 0xFFFFFFFF
    return value >> 16, value & 0xFFFF


def join32(hi: int, lo: int) -> int:
    return (hi << 16) | lo
