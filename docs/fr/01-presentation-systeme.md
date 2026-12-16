# 01 — Présentation du système

Projet industriel (industry-sponsored) — Université de Poitiers (2014–2016). Client : transformateur de viande (confidentiel). Réimplémenté et documenté en 2026 selon les normes canadiennes ; valeurs indicatives.

## 1. Objectif
Automatiser le flux des pièces (faux-filet, contre-filet) et des coupes primaires, de la ligne de désossage jusqu'aux palettes expédiées : classer chaque pièce par caméra, former les lots de production par qualité, emballer et étiqueter les boîtes au poids réel, vérifier la salubrité (CCP détection de métaux) et la qualité des étiquettes, trier les boîtes par produit, palettiser, et assurer la traçabilité complète de la carcasse au client.

## 2. Schéma de procédé — [PFD-001](../drawings/PFD-001_process_flow.svg)
| Étape | Équipement (repères : `assets/plant_assets.csv`) | Fonction | Fluide |
|---|---|---|---|
| 1 | Interface carcasses | ID carcasse + boucle d'oreille reçus du système d'abattage | |
| 2 | FAB-CV-01 / FAB-VFD-01 | Convoyeur de la ligne de désossage | |
| 3 | FAB-VIS-01 | Caméra de classement : surface du muscle + persillé → qualité | |
| 4 | FAB-SRT-01 | Poussoir de tri → une voie = un lot de production | Pneumatique |
| 5 | TRM-SC-03 / TRM-XR-01 | Bacs de parures pesés, maigre chimique (CL) mesuré aux rayons X | |
| 6 | TRM-DMP-01 | Basculeur hydraulique → hachage / mélange au CL visé | Hydraulique |
| 7 | Cellule PK1 ([cells/packaging_line](../../cells/packaging_line/README.fr.md)) | Trieuse pondérale, détecteur de métaux (CCP), étiquette GS1-128 | Éjecteurs pneumatiques |
| 8 | PK1-VIS-01 | Caméra de vérification d'étiquette → conforme ou ré-étiquetage | |
| 9 | SRT-CV-01, SRT-SCN-01, SRT-DV-01..04 | Lecture et déviation des boîtes vers les voies produits | Déviateurs pneumatiques |
| 10 | PAL-ROB-01, PAL-SW-01, PAL-LB-02 | Palettisation, banderolage, étiquette palette SSCC | Préhenseur à vide |
| 11 | MES / SQL | Lots, boîtes, palettes, clients, événements | |

## 3. Automates
| Zone | Automate | Réseau |
|---|---|---|
| Découpe | CompactLogix (FAB-PLC-01) | EtherNet/IP, anneau DLR |
| Parures | Omron NX1P2 (TRM-PLC-01) | Tag data links EtherNet/IP, balance Modbus TCP |
| Emballage | Micro850 (PK1-PLC-01) | EtherNet/IP, Modbus TCP vers le SCADA |
| Tri | CompactLogix (SRT-PLC-01) | Lecteur et îlot de distribution EtherNet/IP |
| Palettisation | CompactLogix + contrôleur robot | EtherNet/IP, automate de sécurité |

## 4. Organisation du dépôt
| Dossier | Contenu |
|---|---|
| `vision/` | Classement (persillé) et vérification d'étiquette + images de test synthétiques |
| `plant_sim/` | Simulation complète, schéma MES/SQL, modèle de tri, basculeur hydraulique, mélange des parures, GS1, requêtes de traçabilité |
| `plc/` | FB_Sorter (CompactLogix), FB_ComboDumper (Omron), FB_VisionHandshake |
| `cells/packaging_line/` | Cellule d'emballage : code automate, PackML, IHM, Modbus TCP, P&ID, unifilaire, causes-effets, maintenance |
| `dashboard/` | Tableau de bord production et traçabilité (FR/EN) |
| `docs/drawings/` | PFD-001, NET-100, DFD-001 |
