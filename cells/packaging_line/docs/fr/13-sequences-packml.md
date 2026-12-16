# 13 — Séquences pilotées par commandes (PackML)

La ligne n'est pas seulement « démarrée » : l'IHM/SCADA envoie des **commandes**, l'automate est maître de l'**état**, et les états actifs exécutent des **séquences par étapes**. C'est le modèle d'états PackML (ISA-TR88.00.02), très utilisé par les fabricants de machines d'emballage et les usines alimentaires pour que toutes les machines se comportent de la même façon.

Code : `plc/structured_text/FB_PackML_Line.st` (automate), `line_sim/packml.py` (modèle de référence), essais `tests/test_packml.py`.

## 1. Commandes
| N° | Commande | Bouton IHM | Bit de CMD_WORD |
|---|---|---|---|
| 1 | Reset | Réarmer | bit 2 |
| 2 | Start | Démarrer | bit 0 |
| 3 | Stop | Arrêter | bit 1 |
| 4 | Hold | Pause | bit 3 |
| 5 | Unhold | Reprendre | bit 4 |
| 8 | Abort | Abandon (Abort) | bit 5 |
| 9 | Clear | Acquitter défaut (clé) | bit 6 |

## 2. États utilisés
| N° | État | Type | Ce qui se passe |
|---|---|---|---|
| 2 | Stopped | attente | Tous les variateurs arrêtés |
| 15 | Resetting | actif | Poussoirs en position initiale, zéro balance, vérification des conditions |
| 4 | Idle | attente | Prêt à démarrer |
| 3 | Starting | actif | Variateurs un par un, de l'aval vers l'amont, retour de marche vérifié |
| 6 | Execute | attente | Production |
| 5 | Suspended | attente | Manque / blocage par une condition externe, reprise automatique |
| 10 / 11 / 12 | Holding / Held / Unholding | actif / attente / actif | Pause opérateur |
| 7 | Stopping | actif | Entrée d'abord, vidage de la ligne, puis tout s'arrête |
| 8 / 9 | Aborting / Aborted | actif / attente | Arrêt immédiat sur défaut |
| 1 | Clearing | actif | Effacement des défauts mémorisés |

## 3. Diagramme d'états
```mermaid
stateDiagram-v2
    [*] --> Stopped
    Stopped --> Resetting: Réarmer
    Resetting --> Idle: SC
    Idle --> Starting: Démarrer
    Starting --> Execute: SC (4 variateurs en marche)
    Execute --> Suspended: palettiseur plein
    Suspended --> Execute: dégagé
    Execute --> Holding: Pause
    Holding --> Held: SC
    Held --> Unholding: Reprendre
    Unholding --> Execute: SC
    Execute --> Stopping: Arrêter
    Idle --> Stopping: Arrêter
    Stopping --> Stopped: SC (ligne vide)
    Execute --> Aborting: défaut / Abort
    Starting --> Aborting: pas de retour
    Aborting --> Aborted: SC
    Aborted --> Clearing: Acquitter (défaut disparu)
    Clearing --> Stopped: SC
```
SC = State Complete (état terminé). Abort est accepté depuis tous les états sauf Aborting/Aborted/Clearing.

## 4. Séquence de démarrage (tableau des étapes)
| Étape | Action | Passage à l'étape suivante | Délai dépassé → |
|---|---|---|---|
| 0 | Marche LB-01 | LB-01 en marche ET 1 s écoulée | 3 s → ABORT code 10 |
| 1 | Marche convoyeur MD-01 | MD-01 en marche ET 1 s | 3 s → ABORT 11 |
| 2 | Marche bande CW-01 | CW-01 en marche ET 1 s | 3 s → ABORT 12 |
| 3 | Marche entrée CV-01 | CV-01 en marche ET 1 s | 3 s → ABORT 13 |
| 4 | — | → EXECUTE | |

Pourquoi l'aval d'abord : une boîte lâchée par l'entrée ne doit jamais arriver sur un convoyeur arrêté (bourrage, poids faux, boîte coincée dans l'ouverture du détecteur).

## 5. Règles de conception appliquées
- Les commandes sont des **impulsions** : l'automate remet CMD_WORD à 0 à chaque cycle, un bouton IHM bloqué ne peut pas redéclencher.
- Une commande non valide dans l'état actuel est **ignorée** (et grisée sur l'IHM).
- **L'état et l'étape sont publiés** (HR13, HR14) : la maintenance voit exactement où une séquence s'est arrêtée.
- Chaque dépassement de délai donne un **code d'interruption** qui nomme l'équipement — dépannage plus rapide.
- Abort a priorité sur toutes les autres commandes.
