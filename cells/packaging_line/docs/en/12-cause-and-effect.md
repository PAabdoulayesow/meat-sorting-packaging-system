# 12 — Shutdown key / Cause & Effect matrix

How to read it: each **row** is a cause (an input condition). Each **column** is an effect. An **X** means the cause produces that effect. **L** = latched (needs reset). **P** = also a start permissive (line cannot start while the cause is present).

| # | Cause | Tag | Setpoint | All drives stop (ABORT) | Infeed stop only | XY-102/103 blocked | XV-202 close (steam) | P-201 stop | HMI alarm | Reset |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Emergency stop pressed | ES-xx via safety relay | — | X (STO, hardwired) L P | | | | | CRITICAL | Safety relay reset + Clear |
| 2 | Metal detector unhealthy | MD-01 healthy (NC) | open | X L P | | | | | HIGH | Keyed Clear |
| 3 | Reject air low | PAL-101 | < 450 kPa | X L P | | X | | | HIGH | Clear |
| 4 | Metal reject not confirmed | ZS-102 | window exceeded | X L | | | | | CRITICAL | Keyed Clear (QA) |
| 5 | Reject bin full | LS-104 | on | X P | | | | | MEDIUM | Empty bin |
| 6 | Drive fault / no running feedback | VFD-xx | 3 s | X L | | | | | HIGH | Clear |
| 7 | Palletizer full | handshake | on | | X (SUSPENDED, auto-resume) | | | | LOW | auto |
| 8 | Hot water high-high | TSHH-202 | ≥ 95 °C | | | | X L | | CRITICAL | < 90 °C + reset |
| 9 | Tank level low-low | LSLL-203 | ≤ 10 % | | | | X L | X L | HIGH | > 20 % + reset |
| 10 | TT-201 bad quality | TT-201 | < 3.8 / > 20.5 mA | | | | TV-201 → 0 % | | HIGH | auto when good |
| 11 | PLC ↔ SCADA heartbeat frozen | HR0 | 2.5 s | | | | | | HIGH (SCADA side) | auto |

Notes
1. Row 1 is a **safety function** (CSA Z432 / ISO 13849 performance level from the risk assessment). The PLC only *reads* the safety relay status; it does not perform the stop.
2. Rows 2–4 protect the **metal detection CCP**. Their reset is restricted because restarting may release contaminated product.
3. Rows 8–9 are process protections, not a certified safety instrumented system (SIS). If the risk assessment requires a SIL-rated function, it must move to a safety PLC / relay per IEC 61511.

## Test record (FAT-24)
| Row | Simulated how | Expected | Result | Initials |
|---|---|---|---|---|
| 1 | Press E-stop | All drives off, ABORTED | | |
| 2 | Open NC wire at terminal | ABORTED, keyed Clear needed | | |
| 3 | Force PT-101 to 400 kPa | ABORTED, PAL alarm | | |
| 4 | `--reject-fail 1.0` in simulator | ABORTED, critical alarm | | |
| … | … | … | | |
