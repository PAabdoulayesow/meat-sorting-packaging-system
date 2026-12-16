# 16 — Lire les documents d'entrée d'ingénierie (aide-mémoire)

## 1. Quel document répond à quelle question
| Question sur le terrain | Document |
|---|---|
| Que doit faire cette machine, dans quel ordre ? | Description de commande |
| Où est cette vanne / cet instrument, à quoi est-il relié ? | P&ID |
| Qu'est-ce qui arrête la ligne / coupe la vapeur, et comment réarmer ? | Matrice causes-effets (clés d'arrêt) |
| Quel disjoncteur alimente ce moteur ? Que dois-je cadenasser ? | Schéma unifilaire, puis schémas développés |
| Quelle borne / quel fil ? | Schémas électriques, schémas de boucle, listes de borniers |
| Quelle IP / quel port de commutateur ? | Plan réseau, table des ports |
| Quel signal et quelle étendue ? | Liste d'E/S, index des instruments, fiche technique |

## 2. P&ID — lettres de repérage ISA-5.1
Première lettre = grandeur mesurée ; lettres suivantes = fonction.

| Lettre | 1re position | Positions suivantes |
|---|---|---|
| T | Température | Transmetteur |
| P | Pression | — |
| L | Niveau | Bas (alarme/contact) |
| F | Débit | — |
| Z | Position | — |
| X | Non classé (vanne tout-ou-rien) | — |
| I | — | Indicateur |
| C | — | Régulateur |
| S | — | Contact (switch) |
| A | — | Alarme |
| H / L | — | Haut / Bas (HH, LL = très haut, très bas) |
| V | — | Vanne |
| Y | — | Relais / électrovanne / calcul |

Exemples : **TIC-201** = régulateur indicateur de température, boucle 201. **TSHH-202** = contact de température très haut. **LSLL-203** = contact de niveau très bas. **XV-202** = vanne tout-ou-rien. **TV-201** = vanne de régulation de température. **ZS-102** = contact de position.

Bulle : cercle simple = instrument terrain ; cercle dans un carré = fonction automate/SNCC affichée sur l'IHM. Ligne pointillée = signal électrique ; trait plein épais = tuyauterie.

Position de sécurité d'une vanne : FC = fermée par manque (fail closed), FO = ouverte par manque. Toujours la vérifier : elle décide de ce qui arrive en cas de perte d'air ou d'alimentation.

## 3. Matrice causes-effets
Lire une ligne : une cause → tous les effets cochés. Lire une colonne : tout ce qui peut produire cet effet. « L » = mémorisé. En dépannage : « pourquoi la vanne vapeur s'est-elle fermée ? » → lire la colonne XV-202.

## 4. Schéma unifilaire
Un seul trait représente les trois phases. Suivre depuis la source : disjoncteur principal → jeu de barres (CCM/MCC) → disjoncteur de départ → variateur → moteur. L'unifilaire dit **où isoler** avant de cadenasser ; le schéma développé dit sur quelles bornes.

## 5. Description de commande
La lire avant le code. Quand le code et la description ne disent pas la même chose, le signaler : l'un des deux est faux, et la description est la référence validée avec la production.

## 6. Exercice
Avec le P&ID-002 et la matrice : TT-201 affiche 70 °C, TV-201 est à 100 %, XV-202 est fermée. Que se passe-t-il ? → Un déclenchement (ligne 8 ou 9) est mémorisé ; dans ce cas le programme force la sortie de TV-201 à 0 %, donc lire 100 % signifie qu'il faut vérifier le positionneur de la vanne ou la carte de sortie.
