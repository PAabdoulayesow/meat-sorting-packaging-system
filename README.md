# Automated Meat Sorting & Packaging Line

**English** | [Français](README.fr.md)

Automation of a meat processing line from the boning conveyor to shipped pallets: **machine vision grading** of cuts (marbling / meat structure), grade sorting, X-ray trim analysis and **hydraulic** combo dumping, **packaging cell** (checkweigher, metal detector CCP, GS1-128 labels, label verification camera), **pneumatic** box sortation, robotic palletizing with SSCC labels, and **MES/SQL traceability** from carcass to customer.

> **Industry-sponsored project — Université de Poitiers (2014–2016).** Client: meat processor (confidential).
> Re-implemented and documented in 2026, updated to Canadian requirements (CFIA, Measurement Canada, GS1 Canada, CSA). Values and data are illustrative; no client data is published.

![Process flow](docs/drawings/PFD-001_process_flow.png)

## Highlights
| Skill | Where |
|---|---|
| Machine vision: cut grading (area + marbling), label verification, PLC ↔ camera handshake | `vision/`, `plc/FB_VisionHandshake.st`, [docs](docs/en/02-vision-systems.md) |
| PLC programming on Allen-Bradley (CompactLogix, Micro850) and Omron (NX1P2) — IEC 61131-3 | `plc/`, `cells/packaging_line/plc/` |
| Encoder-tracked sortation with pneumatic diverters and confirmation | `plc/FB_Sorter.st`, `plant_sim/sortation.py` |
| Hydraulic combo dumper sequence with safety interlocks | `plc/FB_ComboDumper.st`, `plant_sim/dumper.py` |
| Packaging cell: checkweigher, metal detection CCP, PackML sequences, HMI, Modbus TCP, SCADA | [`cells/packaging_line`](cells/packaging_line/README.md) |
| Plant network (EtherNet/IP, Modbus TCP, VLANs, IEC 62443 zones) | [NET-100](docs/drawings/NET-100_plant_network.png), [docs](docs/en/03-communication-traceability.md) |
| MES / SQL traceability, recall drill, GS1 GTIN + SSCC | `plant_sim/`, [DFD-001](docs/drawings/DFD-001_traceability.png) |
| Engineering documents: P&IDs, single line diagram, cause & effect, control narrative | `cells/packaging_line/docs/` |
| Tests: 46 automated FAT tests | `tests/`, `cells/packaging_line/tests/` |

## Production dashboard (simulated day, 40 carcasses)
![Dashboard](media/dashboard_en.png)

## Run it (Python 3.10+)
```bash
pip install -r requirements.txt
python -m pytest -v                                      # system tests (24)
python -m plant_sim.plant --carcasses 40 --db plant.db   # simulate a production day into the MES database
python -m plant_sim.trace --db plant.db --box 000031     # traceability: box -> lot -> carcasses -> ear tags
python -m dashboard.build --db plant.db                  # dashboard/out/dashboard_en.html and _fr.html
```
Packaging cell (HMI + Modbus TCP soft PLC): see [`cells/packaging_line`](cells/packaging_line/README.md).

## Documentation
| | English | Français |
|---|---|---|
| System overview | [01](docs/en/01-system-overview.md) | [01](docs/fr/01-presentation-systeme.md) |
| Vision systems | [02](docs/en/02-vision-systems.md) | [02](docs/fr/02-systemes-vision.md) |
| Communication & traceability | [03](docs/en/03-communication-traceability.md) | [03](docs/fr/03-communication-tracabilite.md) |
| Sortation, palletizing, fluid power | [04](docs/en/04-sortation-palletizing-fluid-power.md) | [04](docs/fr/04-tri-palettisation-fluides.md) |
| Tests | [05](docs/en/05-tests.md) | [05](docs/fr/05-essais.md) |
| Packaging cell (16 documents) | [cells/packaging_line/docs/en](cells/packaging_line/docs/en) | [cells/packaging_line/docs/fr](cells/packaging_line/docs/fr) |

## Author
Papa Abdoulaye Sow — Industrial Maintenance & Automation Technician, Calgary, AB.
