# 02 — Vision systems

## FAB-VIS-01 — cut grading (meat structure)
**Goal:** measure each rib/loin face and assign a grade, which decides the lane (FAB-SRT-01) and the production lot.

| Step | Method (`vision/grading.py`) |
|---|---|
| Acquisition | Colour area camera, diffuse LED lighting, trigger from photo-eye via PLC handshake |
| Segmentation | HSV thresholds: lean (red hue, high saturation) and fat (low saturation, bright) |
| Clean-up | Morphological closing so marbling flecks do not split the muscle |
| Muscle | Largest lean contour; area = pixels / (px per cm)² from a calibration target |
| Marbling | Fat pixels inside the eroded muscle region / region pixels |
| Decision | Marbling class → grade proposal; invalid measurement → manual lane (never guessed) |

Accuracy on the test set: area within ±3 %, grade correct for all synthetic classes (`tests/test_system.py`).
Thresholds are illustrative. Official Canadian grades (Prime, AAA, AA, A) are assigned per Canadian Beef Grading Agency standards using more criteria (maturity, fat colour, muscling); a camera system is validated against human graders before use.

![](../../media/vision_grading_AA.png) ![](../../media/vision_grading_Prime.png)

## PK1-VIS-01 — label verification
Checks after the label applicator: label present, skew ≤ 5°, position inside the window, barcode zone contrast. Result codes 0 OK · 1 no label · 2 skew · 3 position · 4 barcode → reject to re-label. A production system also decodes and grades the barcode (ISO/IEC 15416).

![](../../media/vision_label_pass.png) ![](../../media/vision_label_fail.png)

## PLC ↔ camera handshake — `plc/FB_VisionHandshake.st`
Trigger only when the camera is Ready; accept a result only when ResultValid **and** the echoed PieceID matches; timeout → "no measurement" → manual lane. Typical link: EtherNet/IP implicit messaging (smart camera) or TCP (vision PC).

## Maintenance of vision systems
Daily lens and window cleaning (washdown area), weekly check with a reference target (scale and colour), lighting intensity check, re-validation after any camera move.
