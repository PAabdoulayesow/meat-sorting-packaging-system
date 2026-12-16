# 04 — Architecture de communication

## 1. Schéma réseau

Plan complet : [`drawings/NET-001_network.svg`](../drawings/NET-001_network.svg). Justification de la conception : [14-conception-reseau.md](14-conception-reseau.md).

```mermaid
flowchart TB
    subgraph L3["Niveau 3 – Usine / informatique (VLAN 30)"]
        SQL[(Historique SQL)]
        MES[MES / ERP - ordres de production]
    end
    subgraph L2["Niveau 2 – Supervision (VLAN 20, 192.168.20.0/24)"]
        SCADA[Serveur SCADA Ignition<br/>192.168.20.10]
        HMI[IHM de ligne PanelView / KTP<br/>192.168.10.20]
    end
    subgraph L1["Niveau 1 – Commande (VLAN 10, 192.168.10.0/24)"]
        SW{{Commutateur industriel administrable<br/>Stratix / Scalance / Moxa}}
        PLC[Automate de ligne<br/>192.168.10.10]
        VFD[Variateur entrée<br/>192.168.10.31]
        IND[Indicateur de poids<br/>192.168.10.40]
        PRN[Imprimante étiquettes<br/>192.168.10.50]
    end
    MD[Détecteur de métaux] -- câblé 24 VCC --> PLC
    PLC --- SW
    VFD --- SW
    IND --- SW
    PRN --- SW
    HMI --- SW
    SW -- pare-feu / routé --- SCADA
    SCADA -- SQL --> SQL
    MES -- OPC UA / SQL --> SCADA
```

## 2. Quel protocole pour quelle liaison

| Liaison | Protocole | Port | Pourquoi |
|---|---|---|---|
| Automate ↔ variateur | EtherNet/IP (Rockwell) / Profinet (Siemens) / Modbus TCP | 44818 + 2222 UDP / Profinet RT / 502 | E/S cycliques, rapides et déterministes |
| Automate ↔ indicateur de poids | EtherNet/IP ou Modbus TCP ; Modbus RTU (RS-485) ou ASCII série sur les anciens | 502 / série | La plupart des indicateurs ont des cartes optionnelles |
| Automate ↔ détecteur de métaux | **Câblé** 24 VCC | — | Les signaux d'un CCP ne doivent pas dépendre d'un réseau |
| Automate → imprimante | Socket TCP brut, ZPL | 9100 | Langage de l'imprimante |
| SCADA ↔ automate | Pilote EtherNet/IP, Modbus TCP ou OPC UA | 44818 / 502 / 4840 | Lecture des tags pour écrans, alarmes, historique |
| SCADA ↔ historique | SQL (ODBC/JDBC) | 1433 (SQL Server) | Rapports, traçabilité |
| SLC 500 / PLC-5 anciens | DH+, DH-485, DF1 série | — | Passerelle ControlLogix ou convertisseur de protocole |

## 3. Couche physique
- **RJ45 Cat5e/Cat6 blindé (STP)** dans les armoires ; câble de qualité industrielle dans les chemins de câbles.
- **M12 codage D** (100 Mbit) ou RJ45 IP69K en zone de lavage — un RJ45 standard n'est pas étanche.
- 100 m maximum par segment cuivre ; fibre entre bâtiments ou près de gros variateurs/moteurs.
- Topologie en étoile pour une ligne simple ; **Device Level Ring (DLR)** ou MRP (Profinet) pour la redondance.
- RS-485 (Modbus RTU) : paire torsadée, en chaîne (pas en étoile), terminaison 120 Ω aux deux extrémités, fil de référence commun.
- Fonctions de commutateur à connaître : VLAN, IGMP snooping (nécessaire pour le multicast EtherNet/IP), recopie de port (pour Wireshark).

## 4. Plan d'adressage IP
| Plage | Usage |
|---|---|
| 192.168.10.1 | Passerelle / pare-feu |
| .10–.19 | Automates |
| .20–.29 | IHM |
| .30–.39 | Variateurs |
| .40–.49 | Balances / indicateurs |
| .50–.59 | Imprimantes, vision, lecteurs de codes-barres |
| .100–.199 | Portables de maintenance (statique, documenté) |

Toujours documenter IP, masque, adresse MAC et micrologiciel de chaque appareil dans le registre des équipements (doc 07).

## 5. Table des registres Modbus TCP (simulateur / Micro850 / CODESYS)
Esclave 1. Adresse de registre de maintien en base 0 (« 4xxxx » Modbus = adresse + 40001).

| HR | 4xxxx | Tag | L/É | Description |
|---|---|---|---|---|
| 0 | 40001 | HEARTBEAT | L | +1 à chaque cycle ; le SCADA lève COMM_STALE s'il est figé |
| 1 | 40002 | LINE_STATE | L | 0 arrêt, 1 marche, 2 défaut |
| 2 | 40003 | ALARM_WORD | L | bit 0 défaut DM, 1 rejet non confirmé, 2 pesée instable, 3 bac plein, 4 AU, 5 test DM en retard, 6 aval bloqué, 7 séquence interrompue |
| 3 | 40004 | LAST_RESULT | L | 1 acceptée, 2 sous-poids, 3 sur-poids, 4 instable |
| 4–5 | 40005–6 | LAST_NET | L | poids net en g, 32 bits, mot fort en premier |
| 6 | 40007 | RECIPE_ACTIVE | L | |
| 7 | 40008 | CNT_ACCEPT | L | |
| 8 | 40009 | CNT_REJ_WEIGHT | L | |
| 9 | 40010 | CNT_REJ_METAL | L | |
| 10 | 40011 | MD_STATE | L | 0 marche, 1 rejet en attente, 2 défaut |
| 11 | 40012 | LAST_SERIAL | L | n° de série de l'étiquette |
| 12 | 40013 | SPEED_BPM_X10 | L | boîtes/min × 10 |
| 13 | 40014 | PACKML_STATE | L | numéro d'état PackML (doc 13) |
| 14 | 40015 | SEQ_STEP | L | étape dans Starting/Unholding (0–4) |
| 15 | 40016 | MOTOR_BITS | L | bit0 étiqueteuse, bit1 convoyeur DM, bit2 bande de pesage, bit3 entrée |
| 20 | 40021 | CMD_WORD | É | bit 0 démarrer, 1 arrêter, 2 réarmer, 3 pause, 4 reprise, 5 abort, 6 acquitter (impulsion, effacée par l'automate) |
| 21 | 40022 | RECIPE_SELECT | É | acceptée seulement à l'arrêt |

**Pièges fréquents** (bons sujets d'entrevue) : décalage de 1 entre adressage base 0 et base 1 ; ordre des mots (big/little endian) sur les valeurs 32 bits ; mauvais numéro d'esclave ; interrogation trop rapide ; écriture dans un registre que l'automate écrase à chaque cycle.

## 6. Exercice de capture (Wireshark)
1. Lancer le simulateur sur le port 502 (`--port 502`, droits administrateur) ou décoder le port 5020 comme Modbus/TCP (*Analyze → Decode As*).
2. Filtre `mbtcp`. Repérer le code fonction 03 (lecture de registres de maintien) et 06 (écriture d'un registre).
3. Capturer une écriture `CMD_WORD = 4` (réarmer) puis `= 1` (démarrer) et la lecture suivante `PACKML_STATE = 6` → `media/wireshark_modbus.png`.

## 7. Cybersécurité de base (ISA/CEI 62443)
Réseau de commande isolé du réseau bureautique ; pas d'accès direct à Internet ; SCADA dans sa propre zone derrière un pare-feu ; accès à distance seulement par une passerelle contrôlée ; mots de passe par défaut changés ; commutateur de l'automate en RUN (pas REM) en production ; sauvegarde de chaque version de programme.
