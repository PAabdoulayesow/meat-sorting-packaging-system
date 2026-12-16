"""Synthetic test images for the vision systems (no real plant images are used).

ribeye_image(): face of a rib/loin cut seen by the grading camera:
    fat cover (cream), ribeye muscle (red) with marbling flecks (white).
box_top_image(): top view of a box with its label, for label verification.
"""
from __future__ import annotations

import cv2
import numpy as np

PX_PER_CM = 20.0          # camera calibration (from a calibration target at commissioning)


def ribeye_image(marbling: float, rea_cm2: float = 85.0, seed: int = 0) -> np.ndarray:
    """marbling: fraction of ribeye surface covered by intramuscular fat (0..0.15)."""
    rng = np.random.default_rng(seed)
    img = np.full((480, 640, 3), (60, 55, 50), np.uint8)               # cooler background (BGR)
    cx, cy = 320 + int(rng.integers(-20, 20)), 240 + int(rng.integers(-15, 15))
    # fat cover + other muscles around the ribeye
    cv2.ellipse(img, (cx, cy), (230, 170), 0, 0, 360, (185, 215, 235), -1)
    cv2.ellipse(img, (cx + 185, cy + 95), (40, 30), 20, 0, 360, (40, 40, 150), -1)
    # ribeye: area = pi*a*b
    area_px = rea_cm2 * PX_PER_CM ** 2
    ratio = rng.uniform(1.3, 1.5)
    b = int(np.sqrt(area_px / (np.pi * ratio)))
    a = int(b * ratio)
    angle = float(rng.uniform(-15, 15))
    mask = np.zeros(img.shape[:2], np.uint8)
    cv2.ellipse(mask, (cx - 20, cy - 10), (a, b), angle, 0, 360, 255, -1)
    img[mask > 0] = (35, 30, 165)
    # marbling flecks until the target fraction is reached
    ys, xs = np.nonzero(mask)
    target = marbling * len(xs)
    fat = np.zeros_like(mask)
    while np.count_nonzero(fat & mask) < target:
        i = rng.integers(len(xs))
        cv2.ellipse(fat, (int(xs[i]), int(ys[i])), (int(rng.integers(2, 6)), int(rng.integers(1, 3))),
                    float(rng.uniform(0, 180)), 0, 360, 255, -1)
    img[(fat > 0) & (mask > 0)] = (200, 225, 240)
    noise = rng.normal(0, 6, img.shape).astype(np.int16)
    return np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)


def box_top_image(label: bool = True, angle_deg: float = 0.0, offset_px: int = 0,
                  barcode: bool = True, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    img = np.full((400, 600, 3), (70, 120, 160), np.uint8)              # cardboard (BGR)
    img = np.clip(img.astype(np.int16) + rng.normal(0, 5, img.shape), 0, 255).astype(np.uint8)
    if label:
        lab = np.full((160, 240, 3), 245, np.uint8)
        cv2.putText(lab, "AAA STRIPLOIN", (12, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
        cv2.putText(lab, "NET 27.35 kg", (12, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
        if barcode:
            x = 15
            while x < 225:
                w = int(rng.integers(1, 5))
                cv2.rectangle(lab, (x, 80), (x + w, 140), (0, 0, 0), -1)
                x += w + int(rng.integers(2, 5))
        canvas = np.zeros_like(img)
        mask = np.zeros(img.shape[:2], np.uint8)
        x0, y0 = 180 + offset_px, 120
        canvas[y0:y0 + 160, x0:x0 + 240] = lab
        mask[y0:y0 + 160, x0:x0 + 240] = 255
        M = cv2.getRotationMatrix2D((x0 + 120, y0 + 80), angle_deg, 1.0)
        canvas = cv2.warpAffine(canvas, M, (600, 400))
        mask = cv2.warpAffine(mask, M, (600, 400))
        img[mask > 128] = canvas[mask > 128]
    return img
