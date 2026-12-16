"""Reference model of the packaging-line control logic.

This Python model mirrors the IEC 61131-3 Structured Text in plc/structured_text/.
It is used to (1) unit-test the logic before it is typed into a PLC and
(2) drive the Modbus TCP line simulator that the SCADA client polls.

Units: weights are integers in grams, times in milliseconds.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import IntEnum


# ---------------------------------------------------------------------------
# 1. Weight stability (a reading is only used once the scale has settled)
# ---------------------------------------------------------------------------
class StabilityFilter:
    """Declares the weight stable after `samples` consecutive readings within `band_g`."""

    def __init__(self, band_g: int = 20, samples: int = 5):
        self.band_g = band_g
        self.samples = samples
        self._window: list[int] = []

    def update(self, gross_g: int) -> bool:
        self._window.append(gross_g)
        if len(self._window) > self.samples:
            self._window.pop(0)
        return (len(self._window) == self.samples
                and max(self._window) - min(self._window) <= self.band_g)

    def reset(self) -> None:
        self._window.clear()


# ---------------------------------------------------------------------------
# 2. Checkweigher classification
# ---------------------------------------------------------------------------
class WeighMode(IntEnum):
    FIXED = 1   # fixed-weight retail packs: compare to nominal
    CATCH = 2   # catch-weight boxes (typical boxed beef): accept a range, print actual weight


class WeighResult(IntEnum):
    NONE = 0
    ACCEPT = 1
    UNDER = 2
    OVER = 3
    UNSTABLE = 4


@dataclass
class ProductRecipe:
    code: str
    description: str
    gtin: str                 # 13 digits without check digit -> GTIN-14 built by make_gtin14
    mode: WeighMode
    tare_g: int
    nominal_g: int = 0        # FIXED mode
    tolerance_g: int = 0      # FIXED mode: max allowed shortfall (set per Measurement Canada table for the product)
    min_g: int = 0            # CATCH mode
    max_g: int = 0            # CATCH mode


def classify(net_g: int, stable: bool, r: ProductRecipe) -> WeighResult:
    if not stable:
        return WeighResult.UNSTABLE
    if r.mode == WeighMode.FIXED:
        if net_g < r.nominal_g - r.tolerance_g:
            return WeighResult.UNDER
        return WeighResult.ACCEPT
    if net_g < r.min_g:
        return WeighResult.UNDER
    if net_g > r.max_g:
        return WeighResult.OVER
    return WeighResult.ACCEPT


# ---------------------------------------------------------------------------
# 3. Metal detector reject with verification (HACCP critical control point)
# ---------------------------------------------------------------------------
class MDState(IntEnum):
    RUN = 0
    REJECT_PENDING = 1
    FAULT = 2


@dataclass
class MetalDetectorReject:
    """Encoder-tracked reject with confirmation.

    - A detection arms a reject that fires when the conveyor has moved
      `distance_pulses` (detector -> reject device).
    - After firing, the reject-confirm photo-eye must see the pack within
      `confirm_window_pulses`, otherwise the line stops (fail-safe).
    - `md_healthy` is a normally-closed signal: wire break = fault = stop.
    """
    distance_pulses: int = 400
    confirm_window_pulses: int = 150
    state: MDState = MDState.RUN
    fault_text: str = ""
    _pending: list[int] = field(default_factory=list)   # positions of contaminated packs
    _awaiting_confirm: list[int] = field(default_factory=list)
    position: int = 0
    rejects_confirmed: int = 0

    def step(self, pulses: int, detect: bool, reject_confirm: bool, md_healthy: bool) -> bool:
        """Advance one scan. Returns True when the reject actuator must fire."""
        if self.state == MDState.FAULT:
            return False
        if not md_healthy:
            self._fault("Metal detector healthy signal lost")
            return False
        self.position += pulses
        if detect:
            self._pending.append(self.position)
        fire = False
        if self._pending and self.position - self._pending[0] >= self.distance_pulses:
            self._pending.pop(0)
            self._awaiting_confirm.append(self.position)
            fire = True
        if reject_confirm and self._awaiting_confirm:
            self._awaiting_confirm.pop(0)
            self.rejects_confirmed += 1
        if self._awaiting_confirm and self.position - self._awaiting_confirm[0] > self.confirm_window_pulses:
            self._fault("Reject not confirmed - contaminated pack may have passed")
            return False
        self.state = MDState.REJECT_PENDING if (self._pending or self._awaiting_confirm) else MDState.RUN
        return fire

    def _fault(self, text: str) -> None:
        self.state = MDState.FAULT
        self.fault_text = text

    def reset(self) -> bool:
        """Reset only allowed by QA/maintenance after the cause is cleared (keyed reset on the real line)."""
        self.state = MDState.RUN
        self.fault_text = ""
        self._pending.clear()
        self._awaiting_confirm.clear()
        return True


# ---------------------------------------------------------------------------
# 4. Traceability: GS1-128 label data for catch-weight boxes
# ---------------------------------------------------------------------------
def gs1_check_digit(digits: str) -> int:
    total = 0
    for i, ch in enumerate(reversed(digits)):
        total += int(ch) * (3 if i % 2 == 0 else 1)
    return (10 - total % 10) % 10


def make_gtin14(gtin13: str) -> str:
    if len(gtin13) != 13 or not gtin13.isdigit():
        raise ValueError("GTIN body must be 13 digits")
    return gtin13 + str(gs1_check_digit(gtin13))


def gs1_128_label(gtin13: str, net_g: int, pack_date: date, serial: str) -> dict:
    """Builds GS1-128 data: (01) GTIN, (3102) net kg 2 decimals, (13) pack date, (21) serial.

    Returns human-readable text and the barcode data string (FNC1 shown as <GS>).
    """
    if not 0 < net_g < 10_000_000:
        raise ValueError("net weight out of range")
    gtin = make_gtin14(gtin13)
    weight = f"{round(net_g / 10):06d}"       # kg with 2 decimals, e.g. 27.35 kg -> 002735
    yymmdd = pack_date.strftime("%y%m%d")
    hri = f"(01){gtin}(3102){weight}(13){yymmdd}(21){serial}"
    data = f"01{gtin}3102{weight}13{yymmdd}21{serial}"   # (21) is last, so no <GS> needed
    return {"hri": hri, "data": data, "gtin14": gtin}


def zpl_label(recipe: ProductRecipe, net_g: int, label: dict, lot: str) -> str:
    """Zebra ZPL II for a 4x6 in box label."""
    return (
        "^XA\n"
        f"^FO40,40^A0N,45,45^FD{recipe.description}^FS\n"
        f"^FO40,100^A0N,35,35^FDNet: {net_g / 1000:.2f} kg^FS\n"
        f"^FO40,150^A0N,30,30^FDLot: {lot}^FS\n"
        f"^FO40,220^BY3^BCN,160,N,N,N^FD>;>8{label['data']}^FS\n"
        f"^FO40,400^A0N,28,28^FD{label['hri']}^FS\n"
        "^XZ\n"
    )
