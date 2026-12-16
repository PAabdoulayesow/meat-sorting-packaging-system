# 01 — System overview

Industry-sponsored project — Université de Poitiers (2014–2016). Client: meat processor (confidential). Re-implemented and documented in 2026 to Canadian standards; values are illustrative.

## 1. Purpose
Automate the flow of rib/loin cuts and primals from the boning line to shipped pallets: grade each piece by camera, form production lots by grade, pack and label boxes with catch weight, verify food safety (metal detection CCP) and label quality, sort boxes by product, palletize, and keep full traceability from carcass to customer.

## 2. Process flow — [PFD-001](../drawings/PFD-001_process_flow.svg)
| Step | Equipment (tags: `assets/plant_assets.csv`) | Function | Fluid power |
|---|---|---|---|
| 1 | Carcass interface | Carcass ID + ear tag received from the slaughter system | |
| 2 | FAB-CV-01 / FAB-VFD-01 | Boning line conveyor | |
| 3 | FAB-VIS-01 | Cut grading camera: muscle area + marbling → grade | |
| 4 | FAB-SRT-01 | Grade pusher → one lane = one production lot | Pneumatic |
| 5 | TRM-SC-03 / TRM-XR-01 | Trim combos weighed, chemical lean (CL) measured by X-ray | |
| 6 | TRM-DMP-01 | Hydraulic combo dumper → grinding / blending to target CL | Hydraulic |
| 7 | PK1 cell ([cells/packaging_line](../../cells/packaging_line/README.md)) | Checkweigher, metal detector CCP, GS1-128 label | Pneumatic rejects |
| 8 | PK1-VIS-01 | Label verification camera → pass or re-label | |
| 9 | SRT-CV-01, SRT-SCN-01, SRT-DV-01..04 | Scan and divert boxes to product lanes | Pneumatic diverters |
| 10 | PAL-ROB-01, PAL-SW-01, PAL-LB-02 | Palletize, stretch-wrap, SSCC pallet label | Vacuum gripper |
| 11 | MES / SQL | Lots, boxes, pallets, customers, events | |

## 3. Control platforms
| Area | PLC | Network |
|---|---|---|
| Fabrication | CompactLogix (FAB-PLC-01) | EtherNet/IP, DLR ring |
| Trim | Omron NX1P2 (TRM-PLC-01) | EtherNet/IP tag data links, Modbus TCP scale |
| Packaging | Micro850 (PK1-PLC-01) | EtherNet/IP, Modbus TCP to SCADA |
| Sortation | CompactLogix (SRT-PLC-01) | EtherNet/IP scanner and valve island |
| Palletizing | CompactLogix + robot controller | EtherNet/IP, safety PLC |

## 4. Repository map
| Folder | Content |
|---|---|
| `vision/` | Cut grading (marbling) and label verification algorithms + synthetic test images |
| `plant_sim/` | End-to-end simulation, MES/SQL schema, sortation model, hydraulic dumper model, trim blending, GS1, traceability queries |
| `plc/` | FB_Sorter (CompactLogix), FB_ComboDumper (Omron), FB_VisionHandshake |
| `cells/packaging_line/` | Packaging cell: PLC code, PackML, HMI, Modbus TCP, P&IDs, SLD, C&E, maintenance |
| `dashboard/` | Production and traceability dashboard (EN/FR) |
| `docs/drawings/` | PFD-001, NET-100, DFD-001 |
