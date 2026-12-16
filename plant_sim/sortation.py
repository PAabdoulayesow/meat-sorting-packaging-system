"""SRT-CV-01 box sortation: scanner read -> tracked on encoder -> pneumatic diverter.

Mirrors plc/FB_Sorter.st. Positions in mm from the scanner (SRT-SCN-01).
 - Each read box gets a destination lane from the routing table (product -> lane).
 - Diverter n fires when the box leading edge reaches its position (window +- 50 mm).
 - The lane photo-eye must confirm within `confirm_mm` of travel, else MISSORT alarm.
 - No-read or unknown product -> no diverter fires -> box goes to the end
   (recirculation / manual lane 5). Fail-safe: a box is never diverted on a guess.
"""
from __future__ import annotations

from dataclasses import dataclass, field

DIVERTER_MM = {1: 2000, 2: 3500, 3: 5000, 4: 6500}
END_LANE = 5


@dataclass
class Tracked:
    box_id: str
    lane: int
    pos_mm: float = 0.0
    fired: bool = False
    fired_at: float = 0.0


@dataclass
class Sorter:
    routing: dict[str, int]
    window_mm: float = 50.0
    confirm_mm: float = 400.0
    boxes: list[Tracked] = field(default_factory=list)
    sorted: dict[str, int] = field(default_factory=dict)
    alarms: list[str] = field(default_factory=list)

    def scan(self, box_id: str | None, product: str | None) -> int:
        lane = self.routing.get(product, END_LANE) if box_id else END_LANE
        self.boxes.append(Tracked(box_id or "NOREAD", lane))
        return lane

    def step(self, travel_mm: float, lane_eyes: dict[int, bool] | None = None) -> list[int]:
        """Advance the belt; returns diverters to fire this scan. lane_eyes = confirm photo-eyes."""
        lane_eyes = lane_eyes or {}
        fire = []
        for b in self.boxes:
            b.pos_mm += travel_mm
            if b.lane in DIVERTER_MM and not b.fired and abs(b.pos_mm - DIVERTER_MM[b.lane]) <= self.window_mm:
                b.fired, b.fired_at = True, b.pos_mm
                fire.append(b.lane)
        for b in list(self.boxes):
            if b.fired and lane_eyes.get(b.lane):
                self.sorted[b.box_id] = b.lane
                self.boxes.remove(b)
                lane_eyes[b.lane] = False                    # one confirmation per box
            elif b.fired and b.pos_mm - b.fired_at > self.confirm_mm:
                self.alarms.append(f"MISSORT {b.box_id} lane {b.lane}")
                self.boxes.remove(b)
            elif not b.fired and b.pos_mm > max(DIVERTER_MM.values()) + 1000:
                self.sorted[b.box_id] = END_LANE
                self.boxes.remove(b)
        return fire
