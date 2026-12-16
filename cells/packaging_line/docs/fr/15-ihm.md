# 15 — IHM

Fichier : `hmi/hmi.html` (une page web, rien à installer). Deux modes :
- **DEMO** : ouverte directement (ou via GitHub Pages) — la page simule elle-même la ligne.
- **LIVE** : servie par `scada/hmi_bridge.py`, qui lit et écrit l'automate en **Modbus TCP**.

```bash
python -m line_sim.plc_sim --port 5020             # automate logiciel
python -m scada.hmi_bridge --plc-port 5020         # IHM sur http://localhost:8080
```
Choix de langue EN/FR dans l'en-tête (ou `?lang=fr`).

## Règles de conception (IHM haute performance ISA-101)
- Fond gris, foncé = en marche, blanc = arrêté. **Couleur seulement pour l'anormal** (rouge critique, orange haute, jaune moyenne, bleu basse).
- Priorité d'alarme indiquée par une forme + une lettre, pas seulement par la couleur (opérateurs daltoniens).
- Commandes grisées quand elles ne sont pas valides dans l'état PackML actuel.
- Les tableaux de valeurs affichent le registre brut **et** la valeur physique : la maintenance voit exactement ce qui passe sur le réseau.

## Écrans
| Écran | Contenu | Capture |
|---|---|---|
| Vue générale | Synoptique, poids, résultat, colonne lumineuse, compteurs, commandes PackML | ![](../../media/hmi_overview_fr.png) |
| Défaut | Rejet métal non confirmé → Aborted, bac de rejet rouge, voyant rouge | ![](../../media/hmi_fault_overview_fr.png) |
| Alarmes | Alarmes actives (non acquittées clignotantes), acquittement, journal | ![](../../media/hmi_alarms_fr.png) |
| Séquence | Modèle d'états PackML avec l'état courant, étape de démarrage, retours de marche | ![](../../media/hmi_sequence_fr.png) |
| Registres | Table des registres Modbus TCP en temps réel : HR, 4xxxx, tag, L/É, brut, valeur physique | ![](../../media/hmi_registers_fr.png) |
| Tendance | Poids net par boîte avec limites de recette ; points hors limites en rouge | ![](../../media/hmi_trend_fr.png) |

## Table des registres
Le tableau de l'écran Registres est le même que le doc 04 §5. Pour le vérifier de façon indépendante, lire les mêmes adresses avec QModMaster/Modbus Poll et comparer — c'est un contrôle standard de mise en service.

## Portage vers une vraie IHM
| Plateforme | Comment |
|---|---|
| PanelView 800 (CCW) | Mêmes écrans, tags issus des variables du Micro850 |
| FactoryTalk View ME/SE | Objets globaux pour les variateurs, bandeau d'alarmes depuis les bits d'ALARM_WORD |
| Siemens WinCC (TIA) | Faceplates, classes d'alarmes = priorités |
| Ignition Perspective | doc 10 |
