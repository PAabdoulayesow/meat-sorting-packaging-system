# 09 — Essais de réception virtuels (FAT)

Essais automatiques : `python -m pytest -v` — 22 essais sur le modèle de référence Python.
Essais manuels : dans l'automate simulé (CCW / CODESYS / PLCSIM) en forçant les entrées. Capturer chaque résultat dans `media/fat/`.

| N° | Essai | Résultat attendu | Auto | Résultat |
|---|---|---|---|---|
| FAT-01 | Poids variable juste sous le min (17 999 g) | SOUS-POIDS, rejet | ✔ | CONFORME |
| FAT-02 | Poids variable aux limites min/max | ACCEPTÉE | ✔ | CONFORME |
| FAT-03 | Poids variable au-dessus du max | SUR-POIDS, rejet | ✔ | CONFORME |
| FAT-04 | Poids fixe sous nominal − tolérance | SOUS-POIDS, rejet | ✔ | CONFORME |
| FAT-05 | Lecture instable | Jamais acceptée | ✔ | CONFORME |
| FAT-06 | Métal détecté | Rejet à la distance suivie | ✔ | CONFORME |
| FAT-07 | Rejet non confirmé | Arrêt ligne + défaut mémorisé | ✔ | CONFORME |
| FAT-08 | Deux boîtes contaminées rapprochées | Les deux rejetées | ✔ | CONFORME |
| FAT-09 | Fil « bon fonctionnement » du DM coupé | Défaut, arrêt ligne | ✔ | CONFORME |
| FAT-10 | Clé de contrôle GS1 et codage (3102) | Chaîne correcte | ✔ | CONFORME |
| FAT-11 | Fil du bouton arrêt coupé (NF) | Démarrage impossible | manuel | |
| FAT-12 | Variateur commandé sans retour pendant 3 s | Interruption avec code | manuel | |
| FAT-13 | Commandes SCADA/IHM | Exécutées une fois, mot de commande remis à 0 | manuel | |
| FAT-14 | Changement de recette en marche | Refusé | manuel | |
| FAT-15 | Câble réseau débranché | COMM_STALE au SCADA en moins de 3 s | manuel | |
| FAT-16 | Pression d'air basse (PAL-101) | Interruption ligne, code défaut DM 2 | manuel | |
| FAT-17 | Démarrer sans Réarmer | Refusé (reste Stopped) | ✔ | CONFORME |
| FAT-18 | Ordre de démarrage | Étiqueteuse → convoyeur DM → bande de pesage → entrée | ✔ | CONFORME |
| FAT-19 | Variateur sans retour pendant Starting | Interruption, le code nomme le variateur | ✔ | CONFORME |
| FAT-20 | Défaut en Execute | Aborted ; Acquitter refusé tant que le défaut est présent | ✔ | CONFORME |
| FAT-21 | Arrêter | L'entrée s'arrête d'abord, le reste quand la ligne est vide | ✔ | CONFORME |
| FAT-22 | Pause / Reprise | Held, puis séquence de démarrage jusqu'à Execute | ✔ | CONFORME |
| FAT-23 | Palettiseur plein | Suspended, reprise automatique | ✔ | CONFORME |
| FAT-24 | Lignes 1 à 9 de la matrice causes-effets | Chaque cause produit tous les effets cochés | manuel | |
| FAT-25 | Boutons de commande de l'IHM | Actifs seulement dans les états valides | manuel | |

Signature : Essayé par ______ Date ______ Témoin ______
