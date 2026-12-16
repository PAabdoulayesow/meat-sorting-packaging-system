# 03 — Communication and traceability

## Network — [NET-100](../drawings/NET-100_plant_network.svg)
One VLAN per area, core L3 switch with access lists, Level 3 (MES, SCADA, SQL, vision PCs) behind a firewall (ISA/IEC 62443 zones and conduits). Safety stops are hardwired per zone; area interlocks (e.g. sorter full → packaging infeed stop) use produced/consumed tags.

| Link | Protocol |
|---|---|
| PLC ↔ drives, scanner, valve island, robot | EtherNet/IP (implicit I/O) |
| Omron NX1P ↔ CompactLogix | EtherNet/IP tag data links |
| PLC ↔ scales | Modbus TCP / EtherNet/IP |
| PLC → label printers | TCP 9100 (ZPL) |
| Stations → MES | Event messages (JSON), SQL inserts |
| SCADA ↔ PLCs | EtherNet/IP driver, Modbus TCP, OPC UA |

## Message format (station → MES)
```json
{"ts":"2026-12-16T09:41:12","area":"Packaging","equipment":"PK1-CW-01","type":"BoxWeighed","ref":"000125","payload":{"net_g":19024,"lot":"L261216-AA"}}
```
Event types: PieceGraded, GradeLane, ComboAnalysed, BoxWeighed, MetalCheck, LabelCheck, BoxDiverted, NoRead, PalletLabelled, BlendPlan.

## Traceability model — [DFD-001](../drawings/DFD-001_traceability.svg)
`carcass_in → cut_grading → prod_lot ↔ lot_carcass → box → pallet` (schema: `plant_sim/schema.sql`).
Lot-based: one lot = production day + grade, so one box links to all carcasses of its lot and one carcass links to every box of its lots.

```bash
python -m plant_sim.plant --carcasses 40 --db plant.db
python -m plant_sim.trace --db plant.db --box 000031          # backward: box -> carcasses -> ear tags
python -m plant_sim.trace --db plant.db --carcass C2612160007 # forward: carcass -> boxes -> pallets -> customers
```

## GS1 identifiers
Box: (01) GTIN-14 variable measure (indicator 9) · (3102) net kg · (13) pack date · (10) lot · (21) serial.
Pallet: (00) SSCC-18 · (37) box count · (3102) net kg. Check digits computed in `plant_sim/gs1.py`.
