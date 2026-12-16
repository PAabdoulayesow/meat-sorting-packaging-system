# 11 — Control narrative

Document type: engineering input document, Rev A – Issued for Review.
References: P&ID-001, P&ID-002, SLD-001, NET-001, C&E matrix (doc 12), I/O list (doc 03).

## 1. Purpose
Describes how the PK1 packaging line and the 82 °C hot water skid are controlled, in plain language, so that the programmer, the commissioning technician, operations and maintenance share the same understanding. Any code change must be traceable to a section of this narrative.

## 2. Packaging line (CV-01, CW-01, MD-01, LB-01)

### 2.1 Modes
| Mode | Selection | Behaviour |
|---|---|---|
| Automatic | HMI, default | PackML state machine (doc 13) |
| Manual / jog | HMI, maintenance login | Individual drive jog at 20 % speed, rejects testable one by one; metal reject CCP still active |
| Out of service | HMI, supervisor | Equipment locked out of the sequence (e.g. labeller bypass to manual labelling) — recorded in audit log |

### 2.2 Start-up (command START from Idle)
1. Check permissives (C&E column "Permissive").
2. Start drives downstream first: LB-01 → MD-01 → CW-01 → CV-01, 1 s apart. Each drive must confirm running within 3 s, otherwise ABORT with the drive named.
3. When CV-01 runs, state = EXECUTE.

### 2.3 Normal operation (EXECUTE)
- **Weighing**: box on CW-01 photo-eye → collect indicator samples → stable if 5 samples within 20 g → classify (FIXED or CATCH recipe) when the box leaves.
- **Weight reject**: non-accepted boxes rejected by XY-103 (300 ms pulse).
- **Metal detection**: detection position stored with encoder count; XY-102 fires after `distance` pulses; ZS-102 must see the box within `confirm window`, otherwise ABORT (CCP).
- **Labelling**: accepted box → GS1-128 data (01)(3102)(13)(21) sent to LB-01, print trigger.
- **Downstream blocked**: palletizer full → infeed stops, line empties → SUSPENDED; resumes automatically.

### 2.4 Stop (command STOP)
Infeed CV-01 stops first; other drives keep running 5 s so the line empties; then all stop → STOPPED. Prevents boxes left on the detector or under the label applicator.

### 2.5 Hold (command HOLD)
Operator pause (label roll change): same as stop but ends in HELD; UNHOLD restarts with the start-up sequence.

### 2.6 Abort
Any C&E "trip" cause → all drives off immediately (no ramp), reject air kept until XV-101 is commanded off by LOTO. Restart requires CLEAR (keyed for CCP faults) then RESET then START.

### 2.7 Recipes
Recipe change only in STOPPED or IDLE. Recipe holds: mode, tare, nominal/tolerance or min/max, GTIN, MD product setting number.

## 3. Hot water skid 82 °C (P&ID-002)

### 3.1 Temperature control TIC-201
- PV: TT-201. SP: 82 °C (operator adjustable 80–85 °C, supervisor only).
- Output: TV-201, 4–20 mA, fail-closed. PI control, Kp 2 %/°C, Ti 120 s (initial, to be tuned at commissioning — step test documented).
- Anti-windup: integrator clamped 0–100 %, reset when XV-202 closed.
- TT-201 bad quality (NAMUR NE43) → TV-201 to 0 %, alarm.
- Deviation > 5 °C for 5 min → HIGH alarm: sterilizer water below the HACCP critical limit, QA notified.

### 3.2 Level control LIC-203
On/off fill with LV-203: open below 60 %, close above 80 %.

### 3.3 Protections (shutdown keys)
- **TSHH-202** (independent sensor) ≥ 95 °C → close XV-202, TV-201 0 %, latched.
- **LSLL-203** ≤ 10 % → stop P-201, close XV-202 (empty heater / dry run), latched.
- Reset only from HMI, after the cause is gone (< 90 °C, > 20 %).

### 3.4 Pump P-201
Runs when the skid is enabled and no LSLL trip; running feedback expected within 5 s.

## 4. Interfaces
| From → To | Data | Medium |
|---|---|---|
| Weight indicator → PLC | gross weight, stable bit | EtherNet/IP / Modbus TCP |
| PLC ↔ HMI/SCADA | states, counters, alarms, commands | Modbus TCP map (doc 04) / EtherNet/IP tags |
| PLC → LB-01 | GS1 data, print trigger | TCP 9100 + DO |
| SCADA → SQL | box log, alarms, MD tests, calibrations | SQL |

## 5. Open points (to close at FAT)
Reject distance and window measured on site; PID tuning; MD test-piece sizes from the HACCP plan; palletizer handshake signal list.
