# 03 — I/O list and wiring

24 VDC, PNP (sourcing) field devices unless noted. Washdown area: IP69K devices,
stainless enclosures, M12 connectors.

## Digital inputs
| Tag | Description | Device | Contact | Fail-safe note |
|---|---|---|---|---|
| I_EStopOK | E-stop chain healthy | Safety relay aux contact | NO (closed when healthy) | Real stop is hardwired through the safety relay (CSA Z432), not the PLC |
| I_StartPB | Start push button | 22 mm PB, green | NO | |
| I_StopPB | Stop push button | 22 mm PB, red | **NC** | Wire break = stop |
| I_DriveFault[0..3] / I_DriveRunning[0..3] | Drive status: labeller, MD conveyor, weigh belt, infeed | EtherNet/IP status word (or relay outputs) | — | Running feedback supervised by the PackML Starting sequence |
| I_PalletizerFull | Downstream blocked | Palletizer handshake | NO | Puts line in SUSPENDED |
| I_PE_WeighIn | Box on weigh belt | Retro-reflective photo-eye | Light-on | |
| I_Encoder | Conveyor position | Encoder A channel → high-speed counter input | Pulse | HSC input, not a standard input |
| I_MD_Detect | Metal detected | Metal detector relay | NO | |
| I_MD_Healthy | Detector healthy | Metal detector relay | **NC** | Wire break = fault = line stop |
| I_AirOK | Reject air pressure OK | Pressure switch | NO | Low air = cannot reject = stop |
| I_RejConfirm_MD | Pack seen in reject bin | Photo-eye across chute | Light-on | |
| I_BinFull | Reject bin full | Diffuse sensor | NO | |
| I_KeyReset | QA/maintenance reset | Key switch | NO | |

## Digital outputs
| Tag | Description | Device |
|---|---|---|
| O_DriveRun[0..3] | Run commands (4 drives) | EtherNet/IP command word |
| O_RejectMD | Metal reject solenoid | 24 VDC valve, 300 ms pulse |
| O_RejectWeight | Weight reject solenoid | 24 VDC valve |
| O_PrintTrigger | Print & apply | Printer applicator I/O |
| O_Beacon_Red/Amber/Green | Stack light | LED tower |

## Hot water skid (P&ID-002)
| Tag | Description | Signal | Range / note |
|---|---|---|---|
| TT-201 | Tank temperature (control) | AI 4–20 mA, RTD Pt100 transmitter | 0–120 °C; < 3.8 or > 20.5 mA = bad quality |
| TT-202 (TSHH) | Independent high-high sensor | AI 4–20 mA | Trip ≥ 95 °C |
| LT-203 | Tank level | AI 4–20 mA, pressure transmitter | 0–100 % |
| PT-101 (PAL) | Reject air pressure | AI 4–20 mA | 0–1000 kPa, alarm < 450 kPa |
| TV-201 | Steam control valve | AO 4–20 mA | Fail-closed (air-to-open) |
| XV-202 | Steam shutdown valve | DO 24 VDC | De-energise to close |
| LV-203 | Cold water fill | DO 24 VDC | |
| XV-101 | Reject air dump valve | DO 24 VDC | De-energise = exhaust (LOTO) |
| P-201 | Pump run / running | Network or DO/DI | |

## Analog / network data
| Tag | Description | Source | Signal |
|---|---|---|---|
| diScaleGross_g | Gross weight | Weight indicator | EtherNet/IP assembly, Modbus TCP register, or serial ASCII continuous output. Analog 4–20 mA is avoided for trade weighing |
| Speed reference | Conveyor speed | VFD | Network word or 0–10 V / 4–20 mA |

## Wiring practice checklist
- Separate 24 VDC control and 120/600 VAC power in panel ducts.
- Fuse or electronic circuit breaker per field-device group.
- Shielded cable for encoder and load cells; shield grounded at one end (panel side).
- Load-cell junction box sealed against washdown; desiccant checked in PM.
- Label every wire with the tag name at both ends.
