# 01 — Description du procédé et spécification fonctionnelle

## 1. Périmètre
Cellule d'emballage en fin de ligne dans une usine de transformation de bœuf (bœuf en boîtes et emballages prêts pour le détail) :

```
Entrée boîtes ─► Bande de pesage (trieuse pondérale) ─► Détecteur de métaux ─► Impression/pose étiquette ─► Palettisation
                         │ rejet poids                        │ rejet métal (bac verrouillé)
```

| Poste | Équipement (courant dans les usines canadiennes) | Interface avec l'automate |
|---|---|---|
| Convoyeur d'entrée | Moteur CA + variateur (PowerFlex 525 / Danfoss FC302 / Siemens G120) | EtherNet/IP ou Profinet, arrêt d'urgence câblé |
| Trieuse pondérale | Cellules de charge + indicateur de poids (Rice Lake, Mettler Toledo, Avery Weigh-Tronix) | EtherNet/IP, Modbus TCP ou Modbus RTU / ASCII série |
| Détecteur de métaux | Fortress, Mettler Toledo Safeline, Eriez, Loma | Câblé 24 VCC : détection, bon fonctionnement (NF), défaut |
| Éjecteurs | Poussoir pneumatique / soufflage / trappe | Électrovanne 24 VCC + cellule de confirmation + pressostat |
| Impression et pose d'étiquette | Moteur d'impression Zebra / Sato avec applicateur | Socket TCP brut (ZPL), port 9100, + échange d'E/S |
| SCADA / historique | Ignition, FactoryTalk View SE, Wonderware/AVEVA | EtherNet/IP, Modbus TCP, OPC UA, SQL |

## 1b. Documents d'ingénierie du dépôt
| Document | Fichier |
|---|---|
| Description de commande (control narrative) | [11-description-de-commande.md](11-description-de-commande.md) |
| P&ID air des éjecteurs | [PID-001](../drawings/PID-001_reject_air.svg) |
| P&ID poste d'eau chaude 82 °C | [PID-002](../drawings/PID-002_hot_water_skid.svg) |
| Matrice causes-effets (clés d'arrêt) | [12-matrice-causes-effets.md](12-matrice-causes-effets.md) |
| Schéma unifilaire | [SLD-001](../drawings/SLD-001_single_line.svg) |
| Architecture réseau | [NET-001](../drawings/NET-001_network.svg), [14-conception-reseau.md](14-conception-reseau.md) |
| Séquences pilotées par commandes (PackML) | [13-sequences-packml.md](13-sequences-packml.md) |
| IHM | [15-ihm.md](15-ihm.md) |

## 2. Modes de fonctionnement
La ligne suit le modèle d'états PackML (doc 13) : Stopped → Resetting → Idle → Starting → Execute, avec Hold, Suspend, Stop et Abort.
- **Execute** exige toutes les conditions de marche (chaîne d'arrêt d'urgence, variateurs prêts, détecteur de métaux en bon état, air OK, bac non plein).
- **Aborted** est mémorisé ; un défaut du détecteur de métaux exige un acquittement à clé (Assurance qualité / maintenance).

## 3. Séquence pour chaque boîte
1. La cellule détecte la boîte entièrement sur la bande de pesage ; l'automate collecte les mesures de l'indicateur.
2. Le poids n'est retenu que s'il est **stable** (N mesures dans une bande).
3. La boîte quitte la bande → décision : ACCEPTÉE / SOUS-POIDS / SUR-POIDS / INSTABLE.
4. Les boîtes non acceptées sont éjectées par l'éjecteur poids.
5. La boîte passe le détecteur de métaux. En cas de détection, l'automate suit la boîte avec le codeur du convoyeur et déclenche l'éjecteur métal à la bonne position.
6. Le rejet doit être **confirmé** par la cellule de la goulotte dans une fenêtre, sinon la ligne s'arrête (un produit contaminé a pu passer).
7. Les boîtes acceptées sont étiquetées : code GS1-128 avec GTIN, **poids net réel** (poids variable), date d'emballage et numéro de série. Les données sont enregistrées pour la traçabilité.

## 4. Modes de pesage
| Mode | Utilisé pour | Règle |
|---|---|---|
| CATCH (poids variable) | Bœuf en boîtes | Accepté entre min et max ; on imprime le poids net réel |
| FIXED (poids fixe) | Emballages détail | Rejet sous nominal − tolérance. La tolérance vient des tableaux de Mesures Canada pour la quantité déclarée, pas du programmeur |

## 5. Normes et règlements pris en compte
- **ACIA – Règlement sur la salubrité des aliments au Canada** : la détection de métaux est un point critique (CCP) du plan de contrôle préventif ; registres des tests de vérification et des mesures correctives.
- **Mesures Canada – Loi sur les poids et mesures** : une balance servant à fixer un prix ou une quantité étiquetée doit être un appareil approuvé et inspecté ; l'automate ne « corrige » jamais un poids légal.
- **GS1 Canada** : GS1-128 avec identificateurs d'application (01), (3102), (13), (21).
- **ISA-18.2** : cycle de vie de la gestion des alarmes.
- **CSA Z432** (protection des machines), **CSA Z460** (cadenassage), **CSA C22.1** (Code canadien de l'électricité), Code SST de l'Alberta.
- **CEI 61131-3** : langages de programmation des automates.

> Les valeurs de ce dépôt sont indicatives. Les seuils réels, tailles d'échantillons de test et tolérances viennent du plan HACCP de l'usine, du fabricant et de Mesures Canada.
