# 07 — Maintenance plan

## 1. Asset register (extract)
| Asset ID | Equipment | Criticality | Key spares on site |
|---|---|---|---|
| PK1-CW-01 | Checkweigher weigh belt + load cells | A (blocks shipping) | Load cell, belt, indicator option card |
| PK1-MD-01 | Metal detector | A (CCP) | Test pieces set, healthy relay, reject solenoid |
| PK1-RJ-01/02 | Reject pushers | A | Solenoid valve, cylinder, confirm photo-eye |
| PK1-CV-01 | Infeed conveyor + VFD | B | VFD (same model, parameters backed up), motor, gearbox, bearings |
| PK1-PLC-01 | Line PLC | A | CPU + I/O card, program backup (latest + previous) |
| PK1-SW-01 | Managed switch | A | Pre-configured spare switch |
| PK1-LB-01 | Label print & apply | B | Printhead, platen roller |
| PK1-HW-01 | Hot water skid 82 °C | A (HACCP sterilizers) | Pt100 probe, TV-201 positioner, pump seal, steam trap |

Criticality A = stops production or affects food safety; B = degraded; C = run-to-failure acceptable.

## 2. Preventive maintenance schedule
| Freq. | Asset | Task | Record |
|---|---|---|---|
| Each shift / per HACCP plan | MD-01 | Verification test Fe / NFe / SS (operator/QA) | md_verification |
| Daily | CW-01 | Zero check, check test weight, clean under weigh belt | Checklist |
| Daily | RJ-01/02 | Function test of reject + confirm sensor, drain air filter | Checklist |
| Weekly | CV-01 | Belt tracking and tension, listen for bearing noise, check guards | Work order |
| Monthly | CW-01 | Linearity check with certified test weights at several loads (as-found / as-left) | scale_calibration |
| Monthly | PLC-01 / VFD | Compare online program with backup, check fault logs, back up VFD parameters | Backup log |
| Monthly | HW-01 | Calibrate TT-201 against reference probe; TV-201 stroke test (0/50/100 %); TSHH-202 trip test | Calibration sheet |
| Quarterly | Panels | Thermographic scan, tighten terminals (with LOTO), clean filters | IR report |
| Quarterly | CV-01 | Vibration measurement on motor/gearbox, grease per OEM | Trend |
| Yearly | CW-01 | Inspection / certification as required for trade use | Certificate |
| Yearly | Network | Review IP list, firmware, switch config backup | Asset register |

## 3. Calibration record example (checkweigher)
| Test mass | As found | As left | Tolerance | Result |
|---|---|---|---|---|
| 5 000 g | 5 006 g | 5 001 g | ± 5 g | Adjusted → PASS |
| 20 000 g | 20 012 g | 20 003 g | ± 10 g | Adjusted → PASS |
| 30 000 g | 30 004 g | 30 004 g | ± 10 g | PASS |

(Tolerances shown are examples; use the manufacturer and Measurement Canada requirements.)

## 4. Safe work
- **Lockout (CSA Z460)**: electrical isolation + **pneumatic dump** (reject cylinders store energy, XV-101) + verify zero energy before work on rejects or conveyors.
- Steam (hot water skid): close HV-200 and XV-202, let cool, drain; never work on a hot pressurised line.
- Washdown: never open panels during sanitation; check enclosure gaskets after.
- Hot work and confined space per plant permits.
- No PLC edits or forces without permission and a backup; document every online change.

## 5. KPIs followed
MTBF, MTTR, PM compliance %, false-reject rate, unplanned downtime minutes per week, repeat failures (top 5) → root cause analysis.
