# 05 — Tests (virtual FAT)

`python -m pytest -v` → 24 system tests + 22 packaging-cell tests (`cells/packaging_line`).

| Area | Tests |
|---|---|
| Cut grading vision | Marbling classes A/AA/AAA/Prime, area accuracy ±3 %, empty image rejected |
| Label vision | Codes 0–4 (OK, no label, skew, position, barcode) |
| Sortation | Correct lane, no-read and unknown product to end lane, missing confirmation → MISSORT |
| Hydraulic dumper | Full cycle, no start without guard/bin/pressure, guard opened during lift → stop and hold, clamp pressure loss → stop |
| Blending / GS1 | Pearson square, SSCC and GTIN check digits |
| Traceability | Every shipped box on a pallet and traceable, metal rejects never shipped, forward trace finds customers |
