# 13 — Command-driven sequences (PackML)

The line is commanded, not just "started": the HMI/SCADA sends **commands**, the PLC owns the **state**, and acting states run **step sequences**. This follows the PackML state model (ISA-TR88.00.02), widely used by packaging OEMs and food plants so that every machine behaves the same way.

Code: `plc/structured_text/FB_PackML_Line.st` (PLC), `line_sim/packml.py` (reference model), tests `tests/test_packml.py`.

## 1. Commands
| No. | Command | HMI button | CMD_WORD bit |
|---|---|---|---|
| 1 | Reset | Reset | bit 2 |
| 2 | Start | Start | bit 0 |
| 3 | Stop | Stop | bit 1 |
| 4 | Hold | Hold | bit 3 |
| 5 | Unhold | Unhold | bit 4 |
| 8 | Abort | Abort | bit 5 |
| 9 | Clear | Clear (key) | bit 6 |

## 2. States used
| No. | State | Type | What happens |
|---|---|---|---|
| 2 | Stopped | wait | All drives off |
| 15 | Resetting | acting | Home pushers, zero scale, check permissives |
| 4 | Idle | wait | Ready to start |
| 3 | Starting | acting | Drives one by one, downstream first, feedback checked |
| 6 | Execute | wait | Production |
| 5 | Suspended | wait | Starved/blocked by external condition, auto-resume |
| 10 / 11 / 12 | Holding / Held / Unholding | acting / wait / acting | Operator pause |
| 7 | Stopping | acting | Infeed first, empty line, then all off |
| 8 / 9 | Aborting / Aborted | acting / wait | Immediate stop on fault |
| 1 | Clearing | acting | Clear latched faults |

## 3. State diagram
```mermaid
stateDiagram-v2
    [*] --> Stopped
    Stopped --> Resetting: Reset
    Resetting --> Idle: SC
    Idle --> Starting: Start
    Starting --> Execute: SC (4 drives running)
    Execute --> Suspended: palletizer full
    Suspended --> Execute: cleared
    Execute --> Holding: Hold
    Holding --> Held: SC
    Held --> Unholding: Unhold
    Unholding --> Execute: SC
    Execute --> Stopping: Stop
    Idle --> Stopping: Stop
    Stopping --> Stopped: SC (line empty)
    Execute --> Aborting: fault / Abort
    Starting --> Aborting: no feedback
    Aborting --> Aborted: SC
    Aborted --> Clearing: Clear (fault gone)
    Clearing --> Stopped: SC
```
SC = State Complete. Abort is accepted from every state except Aborting/Aborted/Clearing.

## 4. Starting sequence (step table)
| Step | Action | Transition to next step | Timeout → |
|---|---|---|---|
| 0 | Run LB-01 | LB-01 running AND 1 s elapsed | 3 s → ABORT code 10 |
| 1 | Run MD-01 conveyor | MD-01 running AND 1 s | 3 s → ABORT 11 |
| 2 | Run CW-01 belt | CW-01 running AND 1 s | 3 s → ABORT 12 |
| 3 | Run CV-01 infeed | CV-01 running AND 1 s | 3 s → ABORT 13 |
| 4 | — | → EXECUTE | |

Why downstream first: a box released by the infeed must never travel onto a stopped conveyor (jam, wrong weight, box stuck in the detector aperture).

## 5. Design rules applied
- Commands are **one-shot**: the PLC clears CMD_WORD each scan, so a stuck HMI button cannot re-trigger.
- Commands not valid in the current state are **ignored** (and greyed out on the HMI).
- **State and step are published** (HR13, HR14) so maintenance sees exactly where a sequence stopped.
- Every timeout produces an **abort code** naming the equipment — faster troubleshooting.
- Abort has priority over every other command.
