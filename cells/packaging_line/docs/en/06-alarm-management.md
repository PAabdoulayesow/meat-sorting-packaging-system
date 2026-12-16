# 06 — Alarm management (ISA-18.2)

## 1. Philosophy
An alarm exists only if the operator **must take an action**. Each alarm has a cause, consequence, operator response and a priority based on severity and time to respond.

## 2. Master alarm database
| Tag | Priority | Cause | Consequence if ignored | Operator / maintenance action |
|---|---|---|---|---|
| REJECT_NOT_CONFIRMED | Critical | Pusher failed, air low, photo-eye dirty, wrong reject distance | Contaminated pack may reach customer | Line stopped. Call QA; hold product since last good reject; inspect reject; keyed reset |
| ESTOP | Critical | E-stop pressed or safety relay fault | Line stopped | Find who/why, check area safe, reset safety relay |
| MD_FAULT | High | Detector power, NC wire broken, detector internal fault | No metal protection | Line stopped. Check detector display code, wiring, power |
| MD_TEST_DUE | High | Verification test not done in time | CCP not verified | Perform test and record it |
| COMM_STALE | High | PLC heartbeat frozen: cable, switch, PLC in program mode | SCADA shows false data | Check link lights, switch port, PLC mode |
| WEIGH_UNSTABLE | Medium | 3 unstable weights in a row: vibration, box touching rail, belt tension, load cell | Good product rejected | Check guides, belt, zero the scale, check load cell |
| SEQ_ABORT | High | Drive did not confirm running during Starting, drive feedback lost in Execute, operator Abort | Line stopped | Read abort code on HMI Sequence screen, check drive keypad, Clear then Reset |
| TSHH-202 trip | Critical | Hot water ≥ 95 °C: TV-201 stuck open, TT-201 failed low | Scald risk, steam isolated | Check TV-201 position, TT-201 vs TT-202, reset after < 90 °C |
| TIC-201 deviation | High | Water not at 82 °C for 5 min | Knife sterilizers ineffective (HACCP) | Check steam supply, TV-201, trap; QA notified |
| DOWNSTREAM_BLOCKED | Low | Palletizer full | Line suspended automatically | Clear palletizer |
| REJECT_BIN_FULL | Medium | Bin full | Line will stop | Empty bin (QA reviews contents) |

## 3. Alarm states
Normal → **Unacknowledged active** (flashing) → Acknowledged active (steady) → Return to normal. Latched alarms (CCP) require reset after acknowledgement.

## 4. Performance targets (ISA-18.2 guidance)
- About 1 alarm per 10 minutes per operator in steady operation is manageable; much more means alarm flood.
- Priority split roughly: few Critical, some High, most Medium/Low.
- Review the "bad actors" query in `sql/reports.sql` weekly; chattering alarms get a deadband or delay, nuisance alarms are removed through management of change.

## 5. In Ignition and in the repo HMI
Configure alarms on the tags (bit of ALARM_WORD): priority, display path, ack mode, notes field containing the operator action above. Screenshot the alarm status table and journal → `media/`. The web HMI (`hmi/`, doc 15) applies the same states.
