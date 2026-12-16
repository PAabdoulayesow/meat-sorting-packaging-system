# 06 — Gestion des alarmes (ISA-18.2)

## 1. Principe
Une alarme n'existe que si l'opérateur **doit agir**. Chaque alarme a une cause, une conséquence, une réponse attendue et une priorité fondée sur la gravité et le temps disponible pour réagir.

## 2. Base de données des alarmes
| Tag | Priorité | Cause | Conséquence si ignorée | Action opérateur / maintenance |
|---|---|---|---|---|
| REJECT_NOT_CONFIRMED | Critique | Poussoir bloqué, air bas, cellule sale, distance de rejet fausse | Boîte contaminée chez le client | Ligne arrêtée. Appeler l'AQ ; retenir le produit depuis le dernier rejet réussi ; inspecter l'éjecteur ; acquittement à clé |
| ESTOP | Critique | AU enclenché ou défaut du relais de sécurité | Ligne arrêtée | Trouver qui/pourquoi, vérifier la zone, réarmer le relais de sécurité |
| MD_FAULT | Haute | Alimentation du détecteur, fil NF coupé, défaut interne | Plus de protection métal | Ligne arrêtée. Lire le code sur l'afficheur, vérifier câblage et alimentation |
| MD_TEST_DUE | Haute | Test de vérification non fait à temps | CCP non vérifié | Faire le test et l'enregistrer |
| COMM_STALE | Haute | Heartbeat de l'automate figé : câble, commutateur, automate en mode programme | Le SCADA affiche des données fausses | Vérifier les voyants de lien, le port du commutateur, le mode de l'automate |
| SEQ_ABORT | Haute | Variateur sans retour de marche pendant Starting, retour perdu en Execute, Abort opérateur | Ligne arrêtée | Lire le code d'interruption sur l'écran Séquence, vérifier le clavier du variateur, Acquitter puis Réarmer |
| Déclenchement TSHH-202 | Critique | Eau ≥ 95 °C : TV-201 bloquée ouverte, TT-201 en défaut bas | Risque de brûlure, vapeur isolée | Vérifier la position de TV-201, comparer TT-201 et TT-202, réarmer sous 90 °C |
| Écart TIC-201 | Haute | Eau pas à 82 °C pendant 5 min | Stérilisateurs de couteaux inefficaces (HACCP) | Vérifier vapeur, TV-201, purgeur ; prévenir l'AQ |
| DOWNSTREAM_BLOCKED | Basse | Palettiseur plein | Ligne suspendue automatiquement | Dégager le palettiseur |
| REJECT_BIN_FULL | Moyenne | Bac plein | La ligne va s'arrêter | Vider le bac (l'AQ examine le contenu) |
| WEIGH_UNSTABLE | Moyenne | 3 pesées instables de suite : vibration, boîte contre un guide, tension de bande, cellule de charge | Bon produit rejeté | Vérifier guides et bande, faire le zéro, vérifier la cellule |

## 3. États d'une alarme
Normale → **Active non acquittée** (clignote) → Active acquittée (fixe) → Retour à la normale. Les alarmes mémorisées (CCP) demandent un réarmement après acquittement.

## 4. Objectifs de performance (lignes directrices ISA-18.2)
- Environ 1 alarme toutes les 10 minutes par opérateur en marche stable est gérable ; beaucoup plus signifie avalanche d'alarmes.
- Répartition des priorités : peu de critiques, quelques hautes, la plupart moyennes/basses.
- Revoir chaque semaine la requête des « mauvais acteurs » dans `sql/reports.sql` ; une alarme qui papillote reçoit une hystérésis ou une temporisation, une alarme inutile est supprimée par une gestion du changement.

## 5. Dans Ignition et dans l'IHM du dépôt
Configurer les alarmes sur les tags (bits de ALARM_WORD) : priorité, chemin d'affichage, mode d'acquittement, champ de notes avec l'action opérateur ci-dessus. L'IHM web (`hmi/`, doc 15) applique les mêmes états.
