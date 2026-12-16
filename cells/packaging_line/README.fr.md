# Ligne d'emballage de viande — Pesage, détection de métaux (CCP), séquences PackML, IHM et SCADA

[English](README.md) | **Français**

**Cellule d'emballage PK1** de la [ligne automatisée de tri et d'emballage de viande](../../README.fr.md) : trieuse pondérale → détecteur de métaux (CCP) → étiquette GS1-128, plus le poste d'eau chaude de stérilisation 82 °C — documents d'ingénierie, code automate, séquences PackML, Modbus TCP, IHM, SCADA et maintenance.

> Projet industriel (industry-sponsored) — Université de Poitiers (2014–2016). Réimplémenté et documenté en 2026 selon les normes canadiennes ; valeurs et données indicatives (aucune donnée client).

![Vue générale IHM](media/hmi_overview_fr.png)

## Ce que montre ce projet
| Compétence | Où |
|---|---|
| Lire et produire des documents d'entrée d'ingénierie : description de commande, P&ID (ISA-5.1), clés d'arrêt / causes-effets, schéma unifilaire | `docs/fr/11`, `docs/fr/12`, `docs/fr/16`, `docs/drawings/` |
| Séquences pilotées par commandes (PackML / ISA-TR88) : commandes, états, tableaux d'étapes, codes d'interruption | `plc/structured_text/FB_PackML_Line.st`, `docs/fr/13` |
| Conception réseau et architecture : zones Purdue / CEI 62443, VLAN, table des ports, liste des câbles, estimation du trafic | `docs/drawings/NET-001`, `docs/fr/04`, `docs/fr/14` |
| IHM (ISA-101) : vue générale, alarmes, séquence PackML, **table des registres Modbus en temps réel**, tendance — FR/EN | `hmi/hmi.html`, `docs/fr/15`, `media/` |
| Programmation automate CEI 61131-3 (ST + ladder), Rockwell CCW/Studio 5000, Siemens TIA, Schneider, CODESYS | `plc/`, `docs/fr/02` |
| Pesage (poids variable / poids fixe) et traçabilité GS1-128 | `FB_Checkweigher.st`, `line_sim/model.py` |
| Automatisme de salubrité : CCP détecteur de métaux, vérification du rejet à sécurité positive | `FB_MetalDetectReject.st`, `docs/fr/05` |
| Régulation : boucle PI de température avec anti-saturation, niveau, déclenchements mémorisés | `FB_HotWaterSkid.st`, P&ID-002 |
| SCADA / historique : interrogation Modbus TCP, chien de garde, alarmes ISA-18.2, rapports SQL | `scada/`, `sql/`, `docs/fr/06`, `docs/fr/10` |
| Maintenance : criticité, plan préventif, étalonnage, cadenassage, 12 scénarios de panne, analyse des causes | `docs/fr/07`, `docs/fr/08` |
| Essais : FAT virtuels, 22 essais automatiques | `tests/`, `docs/fr/09` |

## Plans d'ingénierie
| P&ID-001 Air des éjecteurs | P&ID-002 Poste d'eau chaude |
|---|---|
| ![](docs/drawings/PID-001_reject_air.png) | ![](docs/drawings/PID-002_hot_water_skid.png) |
| **SLD-001 Schéma unifilaire** | **NET-001 Architecture réseau** |
| ![](docs/drawings/SLD-001_single_line.png) | ![](docs/drawings/NET-001_network.png) |

## Écrans de l'IHM
| Alarmes (défaut : rejet métal non confirmé) | Séquence PackML |
|---|---|
| ![](media/hmi_alarms_fr.png) | ![](media/hmi_sequence_fr.png) |
| **Table des registres Modbus TCP en temps réel** | **Tendance du poids avec limites de recette** |
| ![](media/hmi_registers_fr.png) | ![](media/hmi_trend_fr.png) |

## Lancer le projet (Python 3.10+)
```bash
pip install -r requirements.txt
python -m pytest -v                                   # FAT virtuels (22 essais)
python -m line_sim.plc_sim --port 5020                # terminal 1 : automate logiciel, serveur Modbus TCP
python -m scada.hmi_bridge --plc-port 5020            # terminal 2 : IHM → http://localhost:8080
python -m scada.scada_client --port 5020 --autostart  # facultatif : client SCADA/historique
```
Sur l'IHM : **Réarmer → Démarrer**. Injection de pannes pour s'exercer au dépannage :
`python -m line_sim.plc_sim --port 5020 --contamination 0.2 --reject-fail 1.0`

## Organisation du dépôt
```
docs/en/  docs/fr/      16 documents chacun, anglais et français
docs/drawings/          P&ID-001, P&ID-002, SLD-001, NET-001 (SVG + PNG)
plc/structured_text/    FB_Checkweigher, FB_MetalDetectReject, FB_PackML_Line, FB_HotWaterSkid, PRG_Line
plc/ladder_rungs.md     conditions de marche, auto-maintien, surveillance du retour de marche
hmi/hmi.html            IHM web (DEMO ou LIVE Modbus TCP), FR/EN
line_sim/               modèle de référence, modèle PackML, simulateur d'automate Modbus TCP, table des registres
scada/                  passerelle IHM (HTTP ↔ Modbus TCP), client SCADA/historique
sql/                    schéma de l'historique et rapports de quart
tests/                  22 essais FAT automatiques
media/                  captures d'écran de l'IHM
```

## Normes de référence
ACIA (RSAC), Mesures Canada, GS1 Canada, ISA-5.1, ISA-18.2, ISA-101, ISA-TR88 (PackML), ISA/CEI 62443, CEI 61131-3, NAMUR NE43, CSA Z432, CSA Z460, CSA Z462, CSA C22.1.

## Auteur
Papa Abdoulaye Sow — technicien en maintenance industrielle et automatisme, Calgary (Alberta).
