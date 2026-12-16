# 12 — Clés d'arrêt / matrice causes-effets

Comment la lire : chaque **ligne** est une cause (une condition d'entrée). Chaque **colonne** est un effet. Un **X** signifie que la cause produit cet effet. **L** = mémorisé (réarmement nécessaire). **P** = aussi une condition de démarrage (la ligne ne peut pas démarrer tant que la cause est présente).

| # | Cause | Tag | Seuil | Arrêt de tous les variateurs (ABORT) | Arrêt de l'entrée seule | XY-102/103 bloqués | Fermeture XV-202 (vapeur) | Arrêt P-201 | Alarme IHM | Réarmement |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Arrêt d'urgence enclenché | AU-xx par relais de sécurité | — | X (STO, câblé) L P | | | | | CRITIQUE | Réarmement relais de sécurité + Acquitter |
| 2 | Détecteur de métaux en défaut | MD-01 bon fonctionnement (NF) | ouvert | X L P | | | | | HAUTE | Acquitter à clé |
| 3 | Air des éjecteurs bas | PAL-101 | < 450 kPa | X L P | | X | | | HAUTE | Acquitter |
| 4 | Rejet métal non confirmé | ZS-102 | fenêtre dépassée | X L | | | | | CRITIQUE | Acquitter à clé (AQ) |
| 5 | Bac de rejet plein | LS-104 | actif | X P | | | | | MOYENNE | Vider le bac |
| 6 | Défaut variateur / pas de retour de marche | VFD-xx | 3 s | X L | | | | | HAUTE | Acquitter |
| 7 | Palettiseur plein | échange | actif | | X (SUSPENDED, reprise auto) | | | | BASSE | auto |
| 8 | Eau chaude très haute | TSHH-202 | ≥ 95 °C | | | | X L | | CRITIQUE | < 90 °C + réarmement |
| 9 | Niveau réservoir très bas | LSLL-203 | ≤ 10 % | | | | X L | X L | HAUTE | > 20 % + réarmement |
| 10 | TT-201 mauvaise qualité | TT-201 | < 3,8 / > 20,5 mA | | | | TV-201 → 0 % | | HAUTE | auto quand bon |
| 11 | Heartbeat automate ↔ SCADA figé | HR0 | 2,5 s | | | | | | HAUTE (côté SCADA) | auto |

Notes
1. La ligne 1 est une **fonction de sécurité** (CSA Z432 / ISO 13849, niveau de performance issu de l'appréciation du risque). L'automate *lit* seulement l'état du relais de sécurité ; il ne réalise pas l'arrêt.
2. Les lignes 2 à 4 protègent le **CCP de détection de métaux**. Leur réarmement est restreint car redémarrer peut libérer un produit contaminé.
3. Les lignes 8 et 9 sont des protections de procédé, pas un système instrumenté de sécurité certifié (SIS). Si l'appréciation du risque exige une fonction SIL, elle doit passer sur un automate / relais de sécurité selon la CEI 61511.

## Fiche d'essai (FAT-24)
| Ligne | Comment simulé | Attendu | Résultat | Initiales |
|---|---|---|---|---|
| 1 | Appuyer sur l'AU | Tous les variateurs coupés, ABORTED | | |
| 2 | Ouvrir le fil NF au bornier | ABORTED, acquittement à clé nécessaire | | |
| 3 | Forcer PT-101 à 400 kPa | ABORTED, alarme PAL | | |
| 4 | `--reject-fail 1.0` dans le simulateur | ABORTED, alarme critique | | |
| … | … | … | | |
