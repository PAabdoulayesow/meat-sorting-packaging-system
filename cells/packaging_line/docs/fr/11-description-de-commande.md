# 11 — Description de commande (control narrative)

Type de document : document d'entrée d'ingénierie, Rév. A – émis pour revue.
Références : P&ID-001, P&ID-002, SLD-001, NET-001, matrice causes-effets (doc 12), liste d'E/S (doc 03).

## 1. Objet
Décrire en langage clair comment la ligne d'emballage PK1 et le poste d'eau chaude 82 °C sont commandés, pour que le programmeur, le technicien de mise en service, la production et la maintenance aient la même compréhension. Toute modification du code doit pouvoir être reliée à une section de ce document.

## 2. Ligne d'emballage (CV-01, CW-01, MD-01, LB-01)

### 2.1 Modes
| Mode | Sélection | Comportement |
|---|---|---|
| Automatique | IHM, par défaut | Machine d'états PackML (doc 13) |
| Manuel / marche par à-coups | IHM, session maintenance | À-coups de chaque variateur à 20 % de vitesse, éjecteurs testables un par un ; le CCP du rejet métal reste actif |
| Hors service | IHM, superviseur | Équipement retiré de la séquence (ex. étiqueteuse contournée pour étiquetage manuel) — enregistré dans le journal d'audit |

### 2.2 Démarrage (commande DÉMARRER depuis Idle)
1. Vérifier les conditions de marche (colonne « condition de marche » de la matrice causes-effets).
2. Démarrer les variateurs de l'aval vers l'amont : LB-01 → MD-01 → CW-01 → CV-01, à 1 s d'intervalle. Chaque variateur doit confirmer sa marche en 3 s, sinon ABORT avec le nom du variateur.
3. Quand CV-01 tourne, état = EXECUTE.

### 2.3 Fonctionnement normal (EXECUTE)
- **Pesage** : boîte sur la cellule de CW-01 → collecte des mesures de l'indicateur → stable si 5 mesures dans 20 g → classement (recette FIXED ou CATCH) quand la boîte sort.
- **Rejet poids** : les boîtes non acceptées sont éjectées par XY-103 (impulsion de 300 ms).
- **Détection de métaux** : position de la détection mémorisée avec le comptage codeur ; XY-102 agit après `distance` impulsions ; ZS-102 doit voir la boîte dans la `fenêtre de confirmation`, sinon ABORT (CCP).
- **Étiquetage** : boîte acceptée → données GS1-128 (01)(3102)(13)(21) envoyées à LB-01, ordre d'impression.
- **Aval bloqué** : palettiseur plein → l'entrée s'arrête, la ligne se vide → SUSPENDED ; reprise automatique.

### 2.4 Arrêt (commande ARRÊTER)
Le convoyeur d'entrée CV-01 s'arrête d'abord ; les autres continuent 5 s pour vider la ligne ; puis tout s'arrête → STOPPED. Évite de laisser des boîtes dans le détecteur ou sous l'applicateur.

### 2.5 Pause (commande PAUSE / HOLD)
Pause opérateur (changement de rouleau d'étiquettes) : comme l'arrêt mais se termine en HELD ; REPRISE redémarre avec la séquence de démarrage.

### 2.6 Interruption (Abort)
Toute cause « déclenchement » de la matrice → tous les variateurs coupés immédiatement (sans rampe) ; l'air des éjecteurs reste disponible jusqu'à ce que XV-101 soit fermée lors du cadenassage. Redémarrage : ACQUITTER (à clé pour les défauts CCP) puis RÉARMER puis DÉMARRER.

### 2.7 Recettes
Changement de recette seulement en STOPPED ou IDLE. Une recette contient : mode, tare, nominal/tolérance ou min/max, GTIN, numéro de réglage produit du détecteur.

## 3. Poste d'eau chaude 82 °C (P&ID-002)

### 3.1 Régulation de température TIC-201
- Mesure : TT-201. Consigne : 82 °C (réglable 80–85 °C, superviseur seulement).
- Sortie : TV-201, 4–20 mA, fermée par manque d'air. Régulation PI, Kp 2 %/°C, Ti 120 s (valeurs initiales, à ajuster à la mise en service — essai indiciel documenté).
- Anti-saturation : intégrale bornée 0–100 %, remise à zéro quand XV-202 est fermée.
- TT-201 en mauvaise qualité (NAMUR NE43) → TV-201 à 0 %, alarme.
- Écart > 5 °C pendant 5 min → alarme HAUTE : l'eau des stérilisateurs est sous la limite critique HACCP, l'AQ est prévenue.

### 3.2 Régulation de niveau LIC-203
Remplissage tout-ou-rien par LV-203 : ouverture sous 60 %, fermeture au-dessus de 80 %.

### 3.3 Protections (clés d'arrêt)
- **TSHH-202** (capteur indépendant) ≥ 95 °C → fermeture de XV-202, TV-201 à 0 %, mémorisé.
- **LSLL-203** ≤ 10 % → arrêt de P-201, fermeture de XV-202 (réchauffeur vide / marche à sec), mémorisé.
- Réarmement seulement depuis l'IHM, une fois la cause disparue (< 90 °C, > 20 %).

### 3.4 Pompe P-201
Tourne quand le poste est en service et sans déclenchement LSLL ; retour de marche attendu en 5 s.

## 4. Interfaces
| De → Vers | Données | Support |
|---|---|---|
| Indicateur de poids → automate | poids brut, bit de stabilité | EtherNet/IP / Modbus TCP |
| Automate ↔ IHM/SCADA | états, compteurs, alarmes, commandes | Table Modbus TCP (doc 04) / tags EtherNet/IP |
| Automate → LB-01 | données GS1, ordre d'impression | TCP 9100 + sortie TOR |
| SCADA → SQL | journal des boîtes, alarmes, tests DM, étalonnages | SQL |

## 5. Points ouverts (à fermer aux essais de réception)
Distance et fenêtre de rejet mesurées sur place ; réglage du PID ; taille des échantillons de test selon le plan HACCP ; liste des signaux d'échange avec le palettiseur.
