# 04 — Sortation, palletizing and fluid power

## Sortation — `plc/FB_Sorter.st`, `plant_sim/sortation.py`
- SRT-SCN-01 reads the box label; the routing table gives the lane (RIBEYE 1, STRIPLOIN 2, CHUCK/ROUND 3, BRISKET 4).
- The box is tracked on the conveyor encoder (mm) in a 16-slot FIFO.
- Diverter n fires (400 ms pulse) when the box reaches its position ± 50 mm.
- The lane photo-eye must confirm within 400 mm, otherwise MISSORT alarm.
- No-read or unknown product → no diverter → end lane for manual re-scan. A box is never diverted on a guess.

## Pneumatics
| Device | Valve | Fail-safe behaviour |
|---|---|---|
| SRT-DV-01..04 diverters | 5/2 single solenoid, spring return, on a valve island | Air or power loss → diverter retracts → box goes straight on |
| PK1-RJ-01 rejects | 5/2 single solenoid | Air pressure switch in permissives; low air stops the line |
| FAB-SRT-01 grade pusher | 5/2 single solenoid + flow controls | Cushioned stroke, confirm sensor |
| PAL-ROB-01 gripper | Vacuum generator | Vacuum switch confirms grip before move |
Energy isolation: lockable dump valve on each air supply (exhaust trapped air before work).

## Hydraulics — TRM-DMP-01 combo dumper (`plc/FB_ComboDumper.st`, Omron NX1P2)
Sequence: idle → clamp → raise → dump (3 s) → lower → unclamp.
Interlocks: guard closed, bin present, HPU running, system pressure ≥ 100 bar to start; clamp pressure ≥ 80 bar while raised; 15 s step timeout. Any loss → valves to centre (closed-centre 4/3), load held by the counterbalance valve, restart only by reset (lowers the bin first).
LOTO: stop HPU, lower the load to its mechanical stop or block it, bleed accumulator and pressure, verify zero on the gauge.

## Trim blending — `plant_sim/blend.py`
Pearson square: kg of fat trim and lean trim to reach a target CL from the X-ray results (e.g. 50 CL + 90 CL → 81 CL).
