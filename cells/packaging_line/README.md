# Meat Packaging Line — Checkweighing, Metal Detection CCP, PackML Sequences, HMI & SCADA

**English** | [Français](README.fr.md)

**PK1 packaging cell** of the [Automated Meat Sorting & Packaging Line](../../README.md): checkweigher → metal detector (CCP) → GS1-128 label, plus the 82 °C sanitation hot water skid — engineering documents, PLC code, PackML sequences, Modbus TCP, HMI, SCADA and maintenance.

> Industry-sponsored project — Université de Poitiers (2014–2016). Re-implemented and documented in 2026 to Canadian standards; values and data are illustrative (no client data).

![HMI overview](media/hmi_overview_en.png)

## What this project shows
| Skill | Where |
|---|---|
| Reading and producing engineering input documents: control narrative, P&IDs (ISA-5.1), shutdown key / C&E, single line diagram | `docs/en/11`, `docs/en/12`, `docs/en/16`, `docs/drawings/` |
| Command-driven sequences (PackML / ISA-TR88): commands, states, step tables, abort codes | `plc/structured_text/FB_PackML_Line.st`, `docs/en/13` |
| Network & architecture design: Purdue / IEC 62443 zones, VLANs, port map, cable schedule, traffic estimate | `docs/drawings/NET-001`, `docs/en/04`, `docs/en/14` |
| HMI (ISA-101): overview, alarms, PackML sequence, **live Modbus register table**, trend — EN/FR | `hmi/hmi.html`, `docs/en/15`, `media/` |
| PLC programming IEC 61131-3 (ST + ladder), Rockwell CCW/Studio 5000, Siemens TIA, Schneider, CODESYS | `plc/`, `docs/en/02` |
| Checkweighing (catch weight / fixed weight) and GS1-128 traceability | `FB_Checkweigher.st`, `line_sim/model.py` |
| Food safety automation: metal detector CCP, fail-safe reject verification | `FB_MetalDetectReject.st`, `docs/en/05` |
| Process control: PI temperature loop with anti-windup, level control, latched trips | `FB_HotWaterSkid.st`, P&ID-002 |
| SCADA / historian: Modbus TCP polling, comm watchdog, ISA-18.2 alarms, SQL reports | `scada/`, `sql/`, `docs/en/06`, `docs/en/10` |
| Maintenance: criticality, PM plan, calibration, LOTO, 12 troubleshooting scenarios, RCA | `docs/en/07`, `docs/en/08` |
| Testing: virtual FAT, 22 automated tests | `tests/`, `docs/en/09` |

## Engineering drawings
| P&ID-001 Reject air | P&ID-002 Hot water skid |
|---|---|
| ![](docs/drawings/PID-001_reject_air.png) | ![](docs/drawings/PID-002_hot_water_skid.png) |
| **SLD-001 Single line diagram** | **NET-001 Network architecture** |
| ![](docs/drawings/SLD-001_single_line.png) | ![](docs/drawings/NET-001_network.png) |

## HMI screens
| Alarms (fault: metal reject not confirmed) | PackML sequence (Starting, step 3) |
|---|---|
| ![](media/hmi_alarms_en.png) | ![](media/hmi_sequence_starting_en.png) |
| **Live Modbus TCP register table** | **Weight trend with recipe limits** |
| ![](media/hmi_registers_en.png) | ![](media/hmi_trend_en.png) |

## Run it (Python 3.10+)
```bash
pip install -r requirements.txt
python -m pytest -v                                   # virtual FAT (22 tests)
python -m line_sim.plc_sim --port 5020                # terminal 1: soft PLC, Modbus TCP server
python -m scada.hmi_bridge --plc-port 5020            # terminal 2: HMI → http://localhost:8080
python -m scada.scada_client --port 5020 --autostart  # optional: SCADA/historian client
```
On the HMI: **Reset → Start**. Fault injection for troubleshooting practice:
`python -m line_sim.plc_sim --port 5020 --contamination 0.2 --reject-fail 1.0`

## Repository layout
```
docs/en/  docs/fr/      16 documents each, English and French
docs/drawings/          P&ID-001, P&ID-002, SLD-001, NET-001 (SVG + PNG)
plc/structured_text/    FB_Checkweigher, FB_MetalDetectReject, FB_PackML_Line, FB_HotWaterSkid, PRG_Line
plc/ladder_rungs.md     permissives, seal-in, feedback supervision
hmi/hmi.html            web HMI (DEMO or LIVE Modbus TCP), EN/FR
line_sim/               reference model, PackML model, Modbus TCP PLC simulator, register map
scada/                  HMI bridge (HTTP ↔ Modbus TCP), SCADA/historian client
sql/                    historian schema and shift reports
tests/                  22 automated FAT tests
media/                  HMI screenshots
```

## Standards referenced
CFIA SFCR, Measurement Canada, GS1 Canada, ISA-5.1, ISA-18.2, ISA-101, ISA-TR88 (PackML), ISA/IEC 62443, IEC 61131-3, NAMUR NE43, CSA Z432, CSA Z460, CSA Z462, CSA C22.1.

## Author
Papa Abdoulaye Sow — Industrial Maintenance & Automation Technician, Calgary, AB.
