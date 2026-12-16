"""FAB-VIS-01 cut grading camera — muscle area and marbling (meat structure) measurement.

Each rib/loin piece passes under the camera on FAB-CV-01; the result decides the
grade lane (pneumatic pusher FAB-SRT-01) and therefore the production lot.

Pipeline (classic machine vision, no deep learning needed):
 1. HSV colour segmentation: lean (red) and fat (low saturation, bright).
 2. Morphological closing so marbling flecks do not split the muscle.
 3. Largest lean contour = main muscle (Longissimus dorsi on rib/loin cuts).
 4. REA = contour area / (px per cm)^2 ; marbling % = fat pixels inside the ribeye / ribeye pixels.
 5. Marbling class -> quality grade proposal sent to the PLC / MES.

The marbling thresholds below are ILLUSTRATIVE. Official Canadian grades (Prime, AAA, AA, A)
are assigned per the Canadian Beef Grading Agency standards, which also use maturity,
fat colour, muscling and fat thickness. A camera system supports the grader; it is
validated against human graders before use.
"""
from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

from .synth import PX_PER_CM

GRADE_THRESHOLDS = [(0.08, "Prime"), (0.04, "AAA"), (0.02, "AA"), (0.0, "A")]


@dataclass
class GradeResult:
    ok: bool
    rea_cm2: float
    marbling_pct: float
    grade: str
    contour: np.ndarray | None
    reason: str = ""


def measure(img: np.ndarray, px_per_cm: float = PX_PER_CM) -> GradeResult:
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    lean = (((h <= 10) | (h >= 170)) & (s > 120) & (v > 80)).astype(np.uint8) * 255
    fat = ((s < 90) & (v > 170)).astype(np.uint8) * 255

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    closed = cv2.morphologyEx(lean, cv2.MORPH_CLOSE, kernel)
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return GradeResult(False, 0, 0, "-", None, "no lean region found")
    c = max(contours, key=cv2.contourArea)
    area_px = cv2.contourArea(c)
    rea = area_px / px_per_cm ** 2
    if not 40 <= rea <= 140:
        return GradeResult(False, rea, 0, "-", c, "REA out of plausible range - check camera position")

    region = np.zeros(img.shape[:2], np.uint8)
    cv2.drawContours(region, [c], -1, 255, -1)
    region = cv2.erode(region, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))  # ignore edge fat
    marbling = np.count_nonzero(fat & region) / max(np.count_nonzero(region), 1)
    grade = next(g for t, g in GRADE_THRESHOLDS if marbling >= t)
    return GradeResult(True, round(rea, 1), round(100 * marbling, 2), grade, c)


def annotate(img: np.ndarray, r: GradeResult) -> np.ndarray:
    out = img.copy()
    if r.contour is not None:
        cv2.drawContours(out, [r.contour], -1, (0, 255, 255), 2)
    txt = f"REA {r.rea_cm2} cm2  marbling {r.marbling_pct}%  -> {r.grade}" if r.ok else f"FAIL: {r.reason}"
    cv2.rectangle(out, (0, 0), (640, 34), (30, 30, 30), -1)
    cv2.putText(out, txt, (10, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 255), 2, cv2.LINE_AA)
    return out
