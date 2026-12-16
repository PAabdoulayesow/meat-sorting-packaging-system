# 03 — Communication et traçabilité

## Réseau — [NET-100](../drawings/NET-100_plant_network.svg)
Un VLAN par zone, commutateur cœur niveau 3 avec listes d'accès, niveau 3 (MES, SCADA, SQL, PC de vision) derrière un pare-feu (zones et conduits ISA/CEI 62443). Les arrêts de sécurité sont câblés par zone ; les verrouillages entre zones (ex. tri plein → arrêt de l'entrée emballage) passent par des tags produits/consommés.

| Liaison | Protocole |
|---|---|
| Automate ↔ variateurs, lecteur, îlot de vannes, robot | EtherNet/IP (E/S implicites) |
| Omron NX1P ↔ CompactLogix | Tag data links EtherNet/IP |
| Automate ↔ balances | Modbus TCP / EtherNet/IP |
| Automate → imprimantes | TCP 9100 (ZPL) |
| Postes → MES | Messages d'événements (JSON), insertions SQL |
| SCADA ↔ automates | Pilote EtherNet/IP, Modbus TCP, OPC UA |

## Format des messages (poste → MES)
```json
{"ts":"2026-12-16T09:41:12","area":"Packaging","equipment":"PK1-CW-01","type":"BoxWeighed","ref":"000125","payload":{"net_g":19024,"lot":"L261216-AA"}}
```
Types : PieceGraded, GradeLane, ComboAnalysed, BoxWeighed, MetalCheck, LabelCheck, BoxDiverted, NoRead, PalletLabelled, BlendPlan.

## Modèle de traçabilité — [DFD-001](../drawings/DFD-001_traceability.svg)
`carcass_in → cut_grading → prod_lot ↔ lot_carcass → box → pallet` (schéma : `plant_sim/schema.sql`).
Traçabilité par lot : un lot = jour de production + qualité ; une boîte renvoie à toutes les carcasses de son lot, une carcasse à toutes les boîtes de ses lots.

```bash
python -m plant_sim.plant --carcasses 40 --db plant.db
python -m plant_sim.trace --db plant.db --box 000031          # amont : boîte -> carcasses -> boucles
python -m plant_sim.trace --db plant.db --carcass C2612160007 # aval : carcasse -> boîtes -> palettes -> clients
```

## Identifiants GS1
Boîte : (01) GTIN-14 à mesure variable (indicateur 9) · (3102) kg net · (13) date d'emballage · (10) lot · (21) série.
Palette : (00) SSCC-18 · (37) nombre de boîtes · (3102) kg net. Clés de contrôle calculées dans `plant_sim/gs1.py`.
