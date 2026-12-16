# 09 — Virtual FAT (Factory Acceptance Test)

Automated tests: `python -m pytest -v` — 22 tests on the Python reference model.
Manual tests: performed in the PLC simulator (CCW / CODESYS / PLCSIM) by forcing inputs. Screenshot each result into `media/fat/`.

| ID | Test | Expected result | Auto | Result |
|---|---|---|---|---|
| FAT-01 | Catch weight just below min (17 999 g) | UNDER, reject | ✔ | PASS |
| FAT-02 | Catch weight at min/max limits | ACCEPT | ✔ | PASS |
| FAT-03 | Catch weight above max | OVER, reject | ✔ | PASS |
| FAT-04 | Fixed weight below nominal − tolerance | UNDER, reject | ✔ | PASS |
| FAT-05 | Unstable reading | Never accepted | ✔ | PASS |
| FAT-06 | Metal detected | Reject fires at tracked distance | ✔ | PASS |
| FAT-07 | Reject not confirmed | Line stop + latched fault | ✔ | PASS |
| FAT-08 | Two contaminated packs close together | Both rejected | ✔ | PASS |
| FAT-09 | MD healthy wire broken | Fault, line stop | ✔ | PASS |
| FAT-10 | GS1 check digit and (3102) encoding | Correct string | ✔ | PASS |
| FAT-11 | Stop PB wire broken (NC) | Line cannot start | manual | |
| FAT-12 | VFD run without feedback 3 s | Latched stop | manual | |
| FAT-13 | SCADA start / stop / reset commands | Executed once, CMD word cleared | manual | |
| FAT-14 | Recipe change while running | Refused | manual | |
| FAT-15 | Unplug network cable | SCADA COMM_STALE within 3 s | manual | |
| FAT-16 | Air pressure low (PAL-101) | Line abort, MD fault code 2 | manual | |
| FAT-17 | Start without Reset | Refused (stays Stopped) | ✔ | PASS |
| FAT-18 | Starting order | Labeller → MD conveyor → weigh belt → infeed | ✔ | PASS |
| FAT-19 | Drive no feedback during Starting | Abort, code names the drive | ✔ | PASS |
| FAT-20 | Fault in Execute | Aborted; Clear refused while fault present | ✔ | PASS |
| FAT-21 | Stop | Infeed stops first, rest after line empty | ✔ | PASS |
| FAT-22 | Hold / Unhold | Held, then restart sequence to Execute | ✔ | PASS |
| FAT-23 | Palletizer full | Suspended, auto-resume | ✔ | PASS |
| FAT-24 | C&E matrix rows 1–9 | Each cause gives every marked effect | manual | |
| FAT-25 | HMI command buttons | Enabled only in valid states | manual | |

Sign-off: Tested by ______ Date ______ Witness ______
