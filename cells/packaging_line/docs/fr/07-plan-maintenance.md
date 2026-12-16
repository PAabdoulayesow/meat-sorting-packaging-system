# 07 — Plan de maintenance

## 1. Registre des équipements (extrait)
| N° d'équipement | Équipement | Criticité | Pièces de rechange sur place |
|---|---|---|---|
| PK1-CW-01 | Bande de pesage + cellules de charge | A (bloque l'expédition) | Cellule de charge, bande, carte optionnelle de l'indicateur |
| PK1-MD-01 | Détecteur de métaux | A (CCP) | Jeu d'échantillons de test, relais de bon fonctionnement, électrovanne d'éjecteur |
| PK1-RJ-01/02 | Éjecteurs | A | Électrovanne, vérin, cellule de confirmation |
| PK1-CV-01 | Convoyeur d'entrée + variateur | B | Variateur (même modèle, paramètres sauvegardés), moteur, réducteur, roulements |
| PK1-PLC-01 | Automate de ligne | A | UC + carte d'E/S, sauvegarde du programme (dernière + précédente) |
| PK1-SW-01 | Commutateur administrable | A | Commutateur de rechange préconfiguré |
| PK1-LB-01 | Impression et pose d'étiquette | B | Tête d'impression, rouleau d'entraînement |
| PK1-HW-01 | Poste d'eau chaude 82 °C | A (HACCP stérilisateurs) | Sonde Pt100, positionneur TV-201, garniture pompe, purgeur |

Criticité A = arrête la production ou touche la salubrité ; B = fonctionnement dégradé ; C = fonctionnement jusqu'à la panne acceptable.

## 2. Programme de maintenance préventive
| Fréquence | Équipement | Tâche | Registre |
|---|---|---|---|
| Chaque quart / selon plan HACCP | MD-01 | Test de vérification Fe / non-Fe / inox (opérateur/AQ) | md_verification |
| Quotidien | CW-01 | Contrôle du zéro, masse de contrôle, nettoyage sous la bande | Liste de contrôle |
| Quotidien | RJ-01/02 | Essai de l'éjecteur + cellule de confirmation, purge du filtre à air | Liste de contrôle |
| Hebdomadaire | CV-01 | Centrage et tension de bande, écoute des roulements, vérification des protecteurs | Bon de travail |
| Mensuel | CW-01 | Linéarité avec masses certifiées à plusieurs charges (valeur trouvée / laissée) | scale_calibration |
| Mensuel | Automate / variateurs | Comparer le programme en ligne à la sauvegarde, lire les journaux de défauts, sauvegarder les paramètres des variateurs | Journal de sauvegarde |
| Mensuel | HW-01 | Étalonnage TT-201 contre sonde de référence ; essai de course de TV-201 (0/50/100 %) ; essai du déclenchement TSHH-202 | Fiche d'étalonnage |
| Trimestriel | Armoires | Thermographie, resserrage des bornes (avec cadenassage), nettoyage des filtres | Rapport IR |
| Trimestriel | CV-01 | Mesure de vibrations moteur/réducteur, graissage selon le fabricant | Tendance |
| Annuel | CW-01 | Inspection / certification exigée pour l'usage commercial | Certificat |
| Annuel | Réseau | Revue de la liste IP, des micrologiciels, sauvegarde de la configuration du commutateur | Registre |

## 3. Exemple de fiche d'étalonnage (trieuse pondérale)
| Masse de test | Trouvé | Laissé | Tolérance | Résultat |
|---|---|---|---|---|
| 5 000 g | 5 006 g | 5 001 g | ± 5 g | Ajusté → CONFORME |
| 20 000 g | 20 012 g | 20 003 g | ± 10 g | Ajusté → CONFORME |
| 30 000 g | 30 004 g | 30 004 g | ± 10 g | CONFORME |

(Les tolérances sont des exemples ; appliquer celles du fabricant et de Mesures Canada.)

## 4. Travail sécuritaire
- **Cadenassage (CSA Z460)** : isolement électrique + **purge pneumatique** (les vérins des éjecteurs gardent de l'énergie, XV-101) + vérification de l'absence d'énergie avant toute intervention.
- Vapeur (poste d'eau chaude) : fermer HV-200 et XV-202, laisser refroidir, purger ; jamais d'intervention sur une conduite chaude sous pression.
- Lavage : ne jamais ouvrir une armoire pendant l'assainissement ; vérifier les joints après.
- Travail à chaud et espace clos selon les permis de l'usine.
- Pas de modification ni de forçage dans l'automate sans autorisation et sauvegarde ; documenter chaque modification en ligne.

## 5. Indicateurs suivis
MTBF, MTTR, taux de réalisation de la maintenance préventive, taux de faux rejets, minutes d'arrêt non planifié par semaine, pannes répétitives (top 5) → analyse des causes.
