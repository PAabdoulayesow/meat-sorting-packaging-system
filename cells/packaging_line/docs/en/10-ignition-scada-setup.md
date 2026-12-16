# 10 — Connecting Ignition SCADA to the line (real-time screens and alarms)

1. Install Ignition (trial or Maker Edition) on your PC, open the Gateway at `http://localhost:8088`.
2. Start the PLC simulator: `python -m line_sim.plc_sim --port 5020`.
3. Gateway → *Config → OPC UA → Device Connections → Create new Device → Modbus TCP*.
   Name `PackLine`, hostname `127.0.0.1`, port `5020`. Check *Zero-based addressing* so addresses match `register_map.py`.
4. Designer → Tag Browser → OPC tags. Address syntax `[PackLine]1.HR0` style (unit 1, holding register 0) — create tags:
   Heartbeat `HR0`, LineState `HR1`, AlarmWord `HR2`, LastResult `HR3`, NetHi `HR4`, NetLo `HR5`, counters `HR7–HR9`, Cmd `HR20`.
   (Ignition's Modbus address format is described in its manual: check the exact syntax for your version.)
5. Expression tag `NetKg = ({NetHi} * 65536 + {NetLo}) / 1000.0`.
6. Alarms: on `AlarmWord`, add bit-state alarms for bits 0–5 with priorities from `docs/06-alarm-management.md`.
7. Perspective view **Line overview**: conveyor graphic, stack light bound to LineState, last weight, counters, PackML buttons writing to Cmd (Reset 4, Start 1, Stop 2, Hold 8, Unhold 16, Abort 32, Clear 64 — Reset before Start), alarm status table, PackML state from HR13.
   A ready-made web HMI with the same screens is in `hmi/` (doc 15).
8. Tag history on NetKg and counters → *Power Chart* trend.
9. Screenshots for the README: `media/scada_overview.png`, `media/alarm_table.png`, `media/trend.png`.

Fault demo for a video: restart the simulator with `--reject-fail 1.0`, show the critical alarm, acknowledge, reset.
