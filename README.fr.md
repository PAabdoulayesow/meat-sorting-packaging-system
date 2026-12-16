# Ligne automatisée de tri et d'emballage de viande

[English](README.md) | **Français**

Automatisation d'une ligne de transformation de la viande, du convoyeur de désossage jusqu'aux palettes expédiées : **classement par vision industrielle** des pièces (persillé / structure de la viande), tri par qualité, analyse des parures aux rayons X et basculeur **hydraulique**, **cellule d'emballage** (trieuse pondérale, détecteur de métaux CCP, étiquettes GS1-128, caméra de vérification d'étiquette), tri **pneumatique** des boîtes, palettisation robotisée avec étiquettes SSCC, et **traçabilité MES/SQL** de la carcasse au client.

> **Projet industriel (industry-sponsored) — Université de Poitiers (2014–2016).** Client : transformateur de viande (confidentiel).
> Réimplémenté et documenté en 2026, mis à jour selon les exigences canadiennes (ACIA, Mesures Canada, GS1 Canada, CSA). Valeurs et données indicatives ; aucune donnée client publiée.

![Schéma de procédé](docs/drawings/PFD-001_process_flow.png)

## Points forts
| Compétence | Où |
|---|---|
| Vision industrielle : classement (surface + persillé), vérification d'étiquette, échange automate ↔ caméra | `vision/`, `plc/FB_VisionHandshake.st`, [docs](docs/fr/02-systemes-vision.md) |
| Programmation automate Allen-Bradley (CompactLogix, Micro850) et Omron (NX1P2) — CEI 61131-3 | `plc/`, `cells/packaging_line/plc/` |
| Tri suivi au codeur avec déviateurs pneumatiques et confirmation | `plc/FB_Sorter.st`, `plant_sim/sortation.py` |
| Séquence du basculeur hydraulique avec verrouillages de sécurité | `plc/FB_ComboDumper.st`, `plant_sim/dumper.py` |
| Cellule d'emballage : pesage, CCP détection de métaux, séquences PackML, IHM, Modbus TCP, SCADA | [`cells/packaging_line`](cells/packaging_line/README.fr.md) |
| Réseau de l'usine (EtherNet/IP, Modbus TCP, VLAN, zones CEI 62443) | [NET-100](docs/drawings/NET-100_plant_network.png), [docs](docs/fr/03-communication-tracabilite.md) |
| Traçabilité MES / SQL, exercice de rappel, GS1 GTIN + SSCC | `plant_sim/`, [DFD-001](docs/drawings/DFD-001_traceability.png) |
| Documents d'ingénierie : P&ID, unifilaire, causes-effets, description de commande | `cells/packaging_line/docs/` |
| Essais : 46 essais FAT automatiques | `tests/`, `cells/packaging_line/tests/` |

## Tableau de bord de production (journée simulée, 40 carcasses)
![Tableau de bord](media/dashboard_fr.png)

## Lancer le projet (Python 3.10+)
```bash
pip install -r requirements.txt
python -m pytest -v                                      # essais système (24)
python -m plant_sim.plant --carcasses 40 --db plant.db   # simule une journée de production dans la base MES
python -m plant_sim.trace --db plant.db --box 000031     # traçabilité : boîte -> lot -> carcasses -> boucles
python -m dashboard.build --db plant.db                  # dashboard/out/dashboard_fr.html et _en.html
```
Cellule d'emballage (IHM + automate logiciel Modbus TCP) : voir [`cells/packaging_line`](cells/packaging_line/README.fr.md).

## Documentation
| | Français | English |
|---|---|---|
| Présentation du système | [01](docs/fr/01-presentation-systeme.md) | [01](docs/en/01-system-overview.md) |
| Systèmes de vision | [02](docs/fr/02-systemes-vision.md) | [02](docs/en/02-vision-systems.md) |
| Communication et traçabilité | [03](docs/fr/03-communication-tracabilite.md) | [03](docs/en/03-communication-traceability.md) |
| Tri, palettisation, fluides | [04](docs/fr/04-tri-palettisation-fluides.md) | [04](docs/en/04-sortation-palletizing-fluid-power.md) |
| Essais | [05](docs/fr/05-essais.md) | [05](docs/en/05-tests.md) |
| Cellule d'emballage (16 documents) | [cells/packaging_line/docs/fr](cells/packaging_line/docs/fr) | [cells/packaging_line/docs/en](cells/packaging_line/docs/en) |

## Auteur
Papa Abdoulaye Sow — technicien en maintenance industrielle et automatisme, Calgary (Alberta).
