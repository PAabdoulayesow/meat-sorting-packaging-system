# 04 — Tri, palettisation, pneumatique et hydraulique

## Tri — `plc/FB_Sorter.st`, `plant_sim/sortation.py`
- SRT-SCN-01 lit l'étiquette ; la table de routage donne la voie (RIBEYE 1, STRIPLOIN 2, CHUCK/ROUND 3, BRISKET 4).
- La boîte est suivie au codeur du convoyeur (mm) dans une file FIFO de 16 places.
- Le déviateur n agit (impulsion 400 ms) quand la boîte atteint sa position ± 50 mm.
- La cellule de la voie doit confirmer dans les 400 mm, sinon alarme MISSORT.
- Non-lecture ou produit inconnu → aucun déviateur → voie de fin pour relecture manuelle. Une boîte n'est jamais déviée au hasard.

## Pneumatique
| Organe | Distributeur | Comportement en cas de défaut |
|---|---|---|
| Déviateurs SRT-DV-01..04 | 5/2 monostable, rappel ressort, sur îlot | Perte d'air ou de tension → déviateur rentré → la boîte continue tout droit |
| Éjecteurs PK1-RJ-01 | 5/2 monostable | Pressostat dans les conditions de marche ; air bas = arrêt ligne |
| Poussoir FAB-SRT-01 | 5/2 monostable + limiteurs de débit | Course amortie, capteur de confirmation |
| Préhenseur PAL-ROB-01 | Générateur de vide | Vacuostat confirme la prise avant le mouvement |
Consignation : vanne de purge cadenassable sur chaque alimentation d'air (vider l'air piégé avant intervention).

## Hydraulique — basculeur TRM-DMP-01 (`plc/FB_ComboDumper.st`, Omron NX1P2)
Séquence : repos → serrage → levée → vidage (3 s) → descente → desserrage.
Verrouillages : protecteur fermé, bac présent, centrale en marche, pression ≥ 100 bar pour démarrer ; pression de serrage ≥ 80 bar en position haute ; délai de 15 s par étape. Toute perte → distributeurs au centre (4/3 centre fermé), charge tenue par la valve d'équilibrage, redémarrage seulement par réarmement (le bac redescend d'abord).
Cadenassage : arrêter la centrale, poser la charge sur sa butée ou la caler, purger l'accumulateur et la pression, vérifier zéro au manomètre.

## Mélange des parures — `plant_sim/blend.py`
Carré de Pearson : kg de parures grasses et maigres pour atteindre un CL visé à partir des mesures aux rayons X (ex. 50 CL + 90 CL → 81 CL).
