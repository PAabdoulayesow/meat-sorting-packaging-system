# 15 — HMI

File: `hmi/hmi.html` (one web page, no install). Runs in two modes:
- **DEMO**: opened directly (or via GitHub Pages) — the page simulates the line itself.
- **LIVE**: served by `scada/hmi_bridge.py`, which reads and writes the PLC over **Modbus TCP**.

```bash
python -m line_sim.plc_sim --port 5020             # soft PLC
python -m scada.hmi_bridge --plc-port 5020         # HMI on http://localhost:8080
```
Language switch EN/FR in the header (or `?lang=fr`).

## Design rules (ISA-101 high-performance HMI)
- Grey background, dark = running, white = stopped. **Colour only for abnormal** (red critical, orange high, yellow medium, blue low).
- Alarm priority shown by shape + letter, not colour alone (colour-blind operators).
- Commands greyed out when not valid in the current PackML state.
- Live value tables show raw register **and** engineering value — maintenance sees exactly what is on the wire.

## Screens
| Screen | Content | Screenshot |
|---|---|---|
| Overview | Line mimic, weight, result, stack light, production counters, PackML commands | ![](../../media/hmi_overview_en.png) |
| Fault | Metal reject not confirmed → Aborted, red reject bin, red beacon | ![](../../media/hmi_fault_overview_en.png) |
| Alarms | Active alarms (unacknowledged blinking), acknowledge, journal | ![](../../media/hmi_alarms_en.png) |
| Sequence | PackML state model with current state, starting step, drive feedback | ![](../../media/hmi_sequence_starting_en.png) |
| Registers | Live Modbus TCP register table: HR, 4xxxx, tag, R/W, raw, engineering value | ![](../../media/hmi_registers_en.png) |
| Trend | Net weight per box with recipe limits; out-of-limit points in red | ![](../../media/hmi_trend_en.png) |

## Register table
The table on the Registers screen is the same as doc 04 §5. To verify it independently, read the same addresses with QModMaster/Modbus Poll and compare — a standard commissioning check.

## Porting to a real HMI
| Platform | How |
|---|---|
| PanelView 800 (CCW) | Same screens, tags from the Micro850 variables |
| FactoryTalk View ME/SE | Global objects for drives, alarm banner from ALARM_WORD bits |
| Siemens WinCC (TIA) | Faceplates, alarm classes = priorities |
| Ignition Perspective | doc 10 |
