# 01 — Process description & functional specification

## 1. Scope
End-of-line packaging cell in a beef processing plant (boxed beef and case-ready packs):

```
Box infeed ─► Weigh belt (checkweigher) ─► Metal detector ─► Label print & apply ─► Palletizing
                     │ reject W                   │ reject MD (locked bin)
```

| Station | Equipment (typical in Canadian plants) | Interface to PLC |
|---|---|---|
| Infeed conveyor | AC motor + VFD (PowerFlex 525 / Danfoss FC302 / Siemens G120) | EtherNet/IP or Profinet, hardwired E-stop |
| Checkweigher / weigh belt | Load cells + weight indicator (Rice Lake, Mettler Toledo, Avery Weigh-Tronix) | EtherNet/IP, Modbus TCP or Modbus RTU / serial ASCII |
| Metal detector | Fortress, Mettler Toledo Safeline, Eriez, Loma | Hardwired 24 VDC: detect, healthy (NC), fault |
| Reject devices | Pneumatic pusher / air blast / drop-flap | 24 VDC solenoid + confirm photo-eye + air switch |
| Label print & apply | Zebra / Sato print engine with applicator | TCP raw socket (ZPL), port 9100, + I/O handshake |
| SCADA / historian | Ignition, FactoryTalk View SE, Wonderware/AVEVA | EtherNet/IP, Modbus TCP, OPC UA, SQL |

## 1b. Engineering documents in this repository
| Document | File |
|---|---|
| Control narrative | [11-control-narrative.md](11-control-narrative.md) |
| P&ID reject air | [PID-001](../drawings/PID-001_reject_air.svg) |
| P&ID hot water skid 82 °C | [PID-002](../drawings/PID-002_hot_water_skid.svg) |
| Shutdown key / cause & effect | [12-cause-and-effect.md](12-cause-and-effect.md) |
| Single line diagram | [SLD-001](../drawings/SLD-001_single_line.svg) |
| Network architecture | [NET-001](../drawings/NET-001_network.svg), [14-network-design.md](14-network-design.md) |
| Command sequences (PackML) | [13-command-sequences-packml.md](13-command-sequences-packml.md) |
| HMI | [15-hmi.md](15-hmi.md) |

## 2. Operating modes
The line follows the PackML state model (see doc 13): Stopped → Resetting → Idle → Starting → Execute, with Hold, Suspend, Stop and Abort.
- **Execute** requires all permissives (E-stop chain, drives ready, metal detector healthy, air OK, bin not full).
- **Aborted** is latched; metal detector faults need a keyed Clear (QA/maintenance).

## 3. Sequence per box
1. Photo-eye detects box fully on weigh belt; the PLC collects indicator samples.
2. Weight is accepted only when **stable** (N samples within a band).
3. Box leaves the weigh belt → decision: ACCEPT / UNDER / OVER / UNSTABLE.
4. Non-accepted boxes are rejected by the weight reject.
5. Box passes the metal detector. On detection, the PLC tracks the box with the conveyor encoder and fires the metal reject at the right position.
6. The reject must be **confirmed** by the bin chute photo-eye inside a window, otherwise the line stops (contaminated product may have passed).
7. Accepted boxes are labelled: GS1-128 barcode with GTIN, **actual net weight** (catch weight), pack date and serial. Data is logged to the historian for traceability.

## 4. Weighing modes
| Mode | Used for | Rule |
|---|---|---|
| CATCH | Boxed beef (variable weight) | Accept between min and max; print actual net weight |
| FIXED | Case-ready retail packs | Reject below nominal − tolerance. Tolerance comes from the Measurement Canada tables for the declared quantity, not chosen by the programmer |

## 5. Standards and regulations this design takes into account
- **CFIA – Safe Food for Canadians Regulations**: metal detection as a Critical Control Point in the Preventive Control Plan; records of verification tests and corrective actions.
- **Measurement Canada – Weights and Measures Act**: a scale used to determine price or labelled quantity must be an approved, inspected device; the PLC never "corrects" a legal-for-trade weight.
- **GS1 Canada**: GS1-128 with Application Identifiers (01), (3102), (13), (21).
- **ISA-18.2**: alarm management life cycle.
- **CSA Z432** (safeguarding of machinery), **CSA Z460** (lockout), **CSA C22.1** (Canadian Electrical Code), Alberta OHS Code.
- **IEC 61131-3**: PLC programming languages.

> Values in this repository are illustrative. Real thresholds, test-piece sizes and tolerances come from the plant's HACCP plan, the equipment manufacturer and Measurement Canada.
