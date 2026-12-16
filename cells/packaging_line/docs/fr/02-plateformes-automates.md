# 02 — Automates rencontrés dans les usines alimentaires canadiennes et comment s'exercer sur chacun

La logique est écrite une fois en texte structuré CEI 61131-3 portable (`plc/structured_text/`) puis portée sur chaque plateforme.

## 1. Ce que l'on trouve sur le terrain

| Plateforme | Où on la voit | Réseau typique | Logiciel |
|---|---|---|---|
| **Rockwell / Allen-Bradley ControlLogix, CompactLogix** | La plupart des usines nord-américaines, lignes principales, utilités | EtherNet/IP (CIP), anneau DLR | Studio 5000 Logix Designer |
| **Allen-Bradley Micro800 (Micro820/850/870)** | Petites machines, skids, convoyeurs | EtherNet/IP, Modbus TCP/RTU | Connected Components Workbench (CCW) — gratuit |
| **Allen-Bradley SLC 500 / PLC-5 (ancien)** | Anciennes lignes encore en service dans les abattoirs | DH+, DH-485, RS-232 (DF1), EtherNet/IP par module | RSLogix 500 / RSLogix 5 |
| **Siemens S7-1200 / S7-1500 (S7-300/400 ancien)** | Machines de fabricants européens (emballage, trancheuses, thermoformeuses) | Profinet, Profibus | TIA Portal + PLCSIM |
| **Omron NX/NJ, CP1** | Machines d'emballage, étiqueteuses, vision | EtherNet/IP, EtherCAT | Sysmac Studio, CX-Programmer |
| **Schneider Modicon M221 / M241 / M580** | Eau potable / eaux usées, utilités, petits fabricants | Modbus TCP/RTU | EcoStruxure Machine Expert |
| **Basés sur CODESYS** (Beckhoff, WAGO, beaucoup de fabricants) | Machines de fabricants | EtherCAT, Modbus, OPC UA | CODESYS |

## 2. Logiciels gratuits (ou en essai) pour tester et faire des captures d'écran

| Outil | Coût | Ce qu'on en fait dans ce projet |
|---|---|---|
| **Rockwell CCW Standard + simulateur Micro800** | Gratuit | Voie principale : projet Micro850, ladder + ST, exécution dans le simulateur, captures en ligne |
| **RSLinx Classic Lite** | Gratuit | Parcourir les équipements EtherNet/IP, comprendre le chemin RSLinx utilisé par Studio 5000 |
| **Schneider EcoStruxure Machine Expert – Basic** | Gratuit | Version M221 en ladder avec simulateur intégré, table Modbus |
| **CODESYS + Control Win** | Gratuit (automate logiciel en mode démo limité dans le temps) | Exécuter le code ST tel quel, esclave Modbus TCP, tendances et visualisation |
| **Siemens TIA Portal + PLCSIM** | Licence d'essai | Version S7-1200 en SCL / CONT, captures de la configuration Profinet |
| **Ignition (Inductive Automation)** | Essai qui se réinitialise / Maker Edition (usage personnel) | Écrans SCADA, alarmes, historique ; connexion au simulateur Python en Modbus TCP |
| **Modbus Poll / QModMaster** | Essai / gratuit | Lire et écrire la table des registres à la main |
| **Wireshark** | Gratuit | Capturer les trames Modbus TCP (port 502) et EtherNet/IP (44818, 2222) |
| **UaExpert** | Gratuit | Parcourir un serveur OPC UA (Ignition ou CODESYS) |

> Vérifie sur le site de chaque éditeur la version actuelle et les conditions de licence avant d'installer.

## 3. Notes de portage

### Rockwell CCW (Micro850) — à faire en premier
- Créer des *User-Defined Function Blocks* en texte structuré ; déclarer entrées/sorties/variables locales dans la grille des variables (CCW n'accepte pas le bloc `VAR` textuel), puis coller le corps.
- Accès au bit `wCmd.0` : utiliser `wCmd AND 1` ou déclarer des BOOL mappés depuis Modbus.
- Table Modbus TCP : *Controller → Modbus Mapping*, affecter `uHeartbeat`, `iLineState`, `wAlarms`… aux registres 400001+ dans le même ordre que `register_map.py`.
- Écrire les échelons de démarrage/arrêt/conditions de marche en **ladder** (voir `plc/ladder_rungs.md`) : la maintenance dépanne en ladder.

### Rockwell Studio 5000 (ControlLogix / CompactLogix)
- Chaque FB devient une **Add-On Instruction (AOI)** en ST ; E/S dans un UDT `UDT_PackLine`.
- Le SCADA lit directement les tags de l'automate en EtherNet/IP : pas besoin de table de registres.
- Indicateur de poids avec option EtherNet/IP : l'ajouter dans l'arborescence d'E/S comme *Generic Ethernet Module* (instances d'assemblage dans le manuel de l'indicateur).

### Siemens TIA Portal
- Les FB deviennent des blocs fonctionnels SCL ; `R_TRIG`, `TP`, `TON` existent comme temporisations CEI (DB d'instance).
- Les noms d'appareils Profinet doivent correspondre à la configuration matérielle ; le Modbus TCP utilise `MB_SERVER`.

### Schneider Machine Expert – Basic (M221)
- Ladder uniquement sur M221 : réécrire la logique en échelons ; les registres %MW sont directement les registres Modbus TCP.

### CODESYS
- Coller les fichiers `.st` sans modification. Ajouter un esclave Modbus TCP, mapper les variables, tester avec le client SCADA Python.

## 4. Systèmes anciens (important en entrevue de maintenance)
Les abattoirs utilisent encore des SLC 500 et PLC-5. Savoir expliquer : l'adressage par fichiers (`N7:0`, `B3:0/1`, `T4:0.DN`), la connexion en ligne avec RSLinx par DH+ ou série, le forçage d'E/S (et pourquoi c'est dangereux), la sauvegarde du programme en ligne avant toute modification, et les chemins de migration vers CompactLogix.
