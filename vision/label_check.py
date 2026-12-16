"""PK1-VIS-01 label verification camera.

Checks on every box after the label applicator:
 - label present (bright rectangle of expected size)
 - label skew within tolerance
 - label position inside the allowed window (scanner and customer readability)
 - barcode zone has enough bar/space transitions (print quality proxy; a real system
   decodes and grades the barcode to ISO/IEC 15416 with a verifier-grade reader)
Result is returned to the PLC as PASS/FAIL + reason code -> reject or re-label.
"""
from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

MAX_SKEW_DEG = 5.0
WINDOW_X = (150, 420)      # allowed label centre x range (px)
MIN_TRANSITIONS = 40


@dataclass
class LabelResult:
    passed: bool
    code: int          # 0 OK, 1 no label, 2 skew, 3 position, 4 barcode quality
    reason: str
    angle: float = 0.0
    center: tuple[int, int] = (0, 0)
    box: np.ndarray | None = None


def inspect(img: np.ndarray) -> LabelResult:
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, white = cv2.threshold(gray, 220, 255, cv2.THRESH_BINARY)
    white = cv2.morphologyEx(white, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    contours, _ = cv2.findContours(white, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contours = [c for c in contours if 20_000 < cv2.contourArea(c) < 60_000]
    if not contours:
        return LabelResult(False, 1, "no label")
    c = max(contours, key=cv2.contourArea)
    (cx, cy), (w, h), ang = cv2.minAreaRect(c)
    # minAreaRect angle convention -> skew relative to horizontal
    skew = ang if w >= h else ang - 90
    skew = (skew + 45) % 90 - 45
    box = cv2.boxPoints(((cx, cy), (w, h), ang)).astype(np.int32)
    base = dict(angle=round(float(skew), 1), center=(int(cx), int(cy)), box=box)
    if abs(skew) > MAX_SKEW_DEG:
        return LabelResult(False, 2, f"skew {skew:.1f} deg", **base)
    if not WINDOW_X[0] <= cx <= WINDOW_X[1]:
        return LabelResult(False, 3, "label outside window", **base)
    # barcode zone: lower part of the label, scan line through its middle
    row = int(cy + 0.15 * h)
    x0, x1 = int(cx - 0.4 * w), int(cx + 0.4 * w)
    line = gray[row, max(x0, 0):min(x1, gray.shape[1])] < 100
    transitions = int(np.count_nonzero(np.diff(line.astype(np.int8))))
    if transitions < MIN_TRANSITIONS:
        return LabelResult(False, 4, f"barcode weak ({transitions} transitions)", **base)
    return LabelResult(True, 0, "OK", **base)


def annotate(img: np.ndarray, r: LabelResult) -> np.ndarray:
    out = img.copy()
    if r.box is not None:
        cv2.polylines(out, [r.box], True, (0, 200, 0) if r.passed else (0, 0, 255), 3)
    cv2.rectangle(out, (0, 0), (600, 32), (30, 30, 30), -1)
    cv2.putText(out, ("PASS" if r.passed else "FAIL") + f"  code {r.code}: {r.reason}", (10, 22),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA)
    return out
