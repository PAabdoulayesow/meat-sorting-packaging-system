# 08 — Troubleshooting guide (fault scenarios)

Method used for every case: **Observe → Isolate (half-split) → Measure → Fix → Verify → Document (RCA if repeat).**
Each scenario can be reproduced with the simulator or by forcing inputs in the PLC simulator.

### T1 — Line stops: REJECT_NOT_CONFIRMED
- **Check**: was product actually rejected? Look in the bin. Air pressure at the regulator. Solenoid LED on fire. Confirm photo-eye alignment / dirt (very common after washdown).
- **Measure**: PLC input LED of the photo-eye when a hand blocks it; online, watch `fbMD.iFireN` and positions.
- **Typical root causes**: dirty lens, pusher speed too slow for line speed, wrong `diDistance` after a conveyor change, worn cylinder seals.
- **Reproduce**: `python -m line_sim.plc_sim --reject-fail 1.0`.

### T2 — Many UNSTABLE rejects
- Box touching side guides, belt tension/tracking, vibration from a nearby machine, load cell moisture after washdown, loose junction box.
- Check indicator raw counts with an empty belt — drift means load cell or cable.

### T3 — Weight reads wrong but stable
- Zero not done, debris under belt, wrong tare in recipe, recipe not switched. Verify with certified test weight before touching calibration.

### T4 — VFD fault / conveyor won't start
- Read the fault code on the keypad first (overcurrent, overvoltage, ground fault, motor overload). Check jam, mechanical binding, motor insulation (megger, **with LOTO and drive disconnected**). Check `I_VFD_Running` feedback supervision latch.

### T5 — SCADA shows COMM_STALE
- Link/activity LEDs on PLC and switch port. Ping the PLC. PLC in Program mode? IP conflict (new device with same IP)? Wireshark on a mirrored port: are requests answered?

### T6 — 4–20 mA signal reads 0 / bad quality
- Measure loop current in series. 0 mA = open loop (cable, fuse, power supply). < 3.8 mA or > 20.5 mA = transmitter fault indication (NAMUR NE43). Check 24 V supply and polarity.

### T7 — Encoder count wrong (rejects at wrong place)
- Encoder coupling slip, shield grounding, wrong HSC configuration. Compare pulses per metre with a measured travel.

### T8 — Modbus value is garbage
- Byte/word order on 32-bit, 0 vs 1-based offset, wrong unit ID, wrong function code (input vs holding register).

### T9 — Metal detector false rejects
- Product effect (wet / salty / temperature change), electrical noise from VFD cables near the aperture, metal moving near the head (loose guard). Re-learn product, check installation clearance.

### T10 — Printer prints but barcode does not scan
- Printhead dirty/worn (white lines), wrong darkness/speed, label stock. Verify GS1 data string (`(3102)` weight format, check digit) with a verifier.

### T11 — Line stays in STARTING then aborts
- HMI Sequence screen shows the step and abort code (10–13 = which drive). Check that drive: keypad fault, STO (safety) not released, network status LED, run-feedback mapping.

### T12 — Hot water below 82 °C (TIC-201 deviation)
- Compare TT-201 and TT-202. Check TV-201 actually moves with the output (stroke test 0/50/100 %), steam pressure, steam trap on condensate (blocked trap floods the coil), XV-202 open. Sterilizer temperature is a HACCP limit: inform QA.

## RCA template (5 Whys)
| Why | Answer |
|---|---|
| Line stopped | Reject not confirmed |
| Why not confirmed | Photo-eye did not see pack |
| Why | Lens covered with water film |
| Why | Sensor mounted lens-up under spray after washdown |
| Why | No washdown-orientation rule in installation standard |
| **Action** | Remount lens-down, add hood, add to PM daily check and installation standard |
