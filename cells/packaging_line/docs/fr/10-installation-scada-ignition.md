# 10 — Connecter le SCADA Ignition à la ligne (écrans temps réel et alarmes)

1. Installer Ignition (essai ou Maker Edition) sur ton PC, ouvrir la passerelle sur `http://localhost:8088`.
2. Lancer le simulateur d'automate : `python -m line_sim.plc_sim --port 5020`.
3. Passerelle → *Config → OPC UA → Device Connections → Create new Device → Modbus TCP*.
   Nom `PackLine`, hôte `127.0.0.1`, port `5020`. Cocher *Zero-based addressing* pour que les adresses correspondent à `register_map.py`.
4. Designer → Tag Browser → tags OPC. Syntaxe d'adresse de type `[PackLine]1.HR0` (esclave 1, registre de maintien 0). Créer les tags :
   Heartbeat `HR0`, LineState `HR1`, AlarmWord `HR2`, LastResult `HR3`, NetHi `HR4`, NetLo `HR5`, compteurs `HR7–HR9`, PackML `HR13`, Cmd `HR20`.
   (Le format d'adresse Modbus d'Ignition est décrit dans son manuel : vérifie la syntaxe exacte de ta version.)
5. Tag expression `NetKg = ({NetHi} * 65536 + {NetLo}) / 1000.0`.
6. Alarmes : sur `AlarmWord`, ajouter des alarmes sur l'état des bits 0 à 7 avec les priorités du doc 06.
7. Vue Perspective **Vue de ligne** : convoyeurs, colonne lumineuse liée à LineState, dernier poids, compteurs, boutons PackML qui écrivent dans Cmd (Réarmer 4, Démarrer 1, Arrêter 2, Pause 8, Reprise 16, Abort 32, Acquitter 64 — Réarmer avant Démarrer), tableau d'alarmes, état PackML depuis HR13.
   Une IHM web prête avec les mêmes écrans se trouve dans `hmi/` (doc 15).
8. Historisation sur NetKg et les compteurs → courbe *Power Chart*.
9. Captures pour le README : `media/scada_overview.png`, `media/alarm_table.png`, `media/trend.png`.

Démonstration de panne pour une vidéo : relancer le simulateur avec `--reject-fail 1.0`, montrer l'alarme critique, acquitter, faire Acquitter défaut puis Réarmer.
