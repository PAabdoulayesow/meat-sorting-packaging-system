# 02 — Systèmes de vision

## FAB-VIS-01 — classement des pièces (structure de la viande)
**But :** mesurer la face de chaque pièce et lui attribuer une qualité, qui décide de la voie (FAB-SRT-01) et du lot de production.

| Étape | Méthode (`vision/grading.py`) |
|---|---|
| Acquisition | Caméra couleur matricielle, éclairage LED diffus, déclenchement par cellule via l'échange avec l'automate |
| Segmentation | Seuils HSV : maigre (teinte rouge, saturation forte) et gras (saturation faible, clair) |
| Nettoyage | Fermeture morphologique pour que le persillé ne coupe pas le muscle |
| Muscle | Plus grand contour maigre ; surface = pixels / (px par cm)² issus d'une mire d'étalonnage |
| Persillé | Pixels de gras dans le muscle érodé / pixels du muscle |
| Décision | Classe de persillé → qualité proposée ; mesure invalide → voie manuelle (jamais devinée) |

Précision sur le jeu d'essai : surface à ±3 %, qualité juste pour toutes les classes synthétiques (`tests/test_system.py`).
Seuils indicatifs. Les qualités officielles canadiennes (Prime, AAA, AA, A) sont attribuées selon les normes de l'Agence canadienne de classement du bœuf, avec d'autres critères (maturité, couleur du gras, conformation) ; une caméra est validée contre des classificateurs humains avant usage.

![](../../media/vision_grading_AA.png) ![](../../media/vision_grading_Prime.png)

## PK1-VIS-01 — vérification d'étiquette
Après l'applicateur : étiquette présente, inclinaison ≤ 5°, position dans la fenêtre, contraste de la zone code-barres. Codes 0 OK · 1 pas d'étiquette · 2 inclinaison · 3 position · 4 code-barres → rejet pour ré-étiquetage. Un système de production décode et note aussi le code-barres (ISO/IEC 15416).

![](../../media/vision_label_pass.png) ![](../../media/vision_label_fail.png)

## Échange automate ↔ caméra — `plc/FB_VisionHandshake.st`
Déclencher seulement si la caméra est prête ; accepter un résultat seulement si ResultValid **et** l'identifiant renvoyé correspond ; dépassement de délai → « pas de mesure » → voie manuelle. Liaison type : messagerie implicite EtherNet/IP (caméra intelligente) ou TCP (PC de vision).

## Maintenance des systèmes de vision
Nettoyage quotidien de l'objectif et de la vitre (zone de lavage), contrôle hebdomadaire avec une mire de référence (échelle et couleur), contrôle de l'éclairage, revalidation après tout déplacement de caméra.
