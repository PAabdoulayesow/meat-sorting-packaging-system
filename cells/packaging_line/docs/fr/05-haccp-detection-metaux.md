# 05 — La détection de métaux, point critique HACCP

## 1. Pourquoi c'est important
Le Règlement sur la salubrité des aliments au Canada (ACIA) exige de maîtriser les dangers physiques. Le métal provenant de l'usure des équipements (pointes de couteaux, grilles, roulements, fils) est maîtrisé au détecteur de métaux : c'est un **point critique (CCP)**. L'automatisme doit rendre impossible qu'une boîte détectée arrive au client sans que personne ne le sache.

## 2. Exigences mises en œuvre
| # | Exigence | Mise en œuvre |
|---|---|---|
| R1 | Toute boîte détectée est rejetée | File FIFO suivie au codeur, l'éjecteur agit à la distance mesurée |
| R2 | Un rejet qui n'a pas lieu arrête la ligne | Cellule de confirmation dans une fenêtre d'impulsions, sinon défaut mémorisé |
| R3 | Une panne du détecteur arrête la ligne | Signal de bon fonctionnement NF (fil coupé = défaut) |
| R4 | Pas de rejet possible sans air | Pressostat dans les conditions de marche |
| R5 | Le produit rejeté ne peut pas être remis sur la ligne | Bac verrouillé ; capteur bac plein qui arrête la ligne |
| R6 | Seules les personnes autorisées redémarrent après un défaut CCP | Acquittement à clé (AQ / maintenance) |
| R7 | Des registres existent | Chaque rejet et défaut horodaté dans l'historique |
| R8 | Vérification périodique | Test avec échantillons ferreux, non ferreux et inox à la fréquence du plan HACCP ; résultat enregistré (table `md_verification`) |

## 3. Procédure de vérification (selon le plan HACCP)
1. Passer l'échantillon ferreux **dans une boîte**, à la position la moins sensible (centre de l'ouverture).
2. Vérifier : détecté → rejeté → confirmé dans le bac.
3. Répéter avec le non ferreux et l'inox.
4. Noter l'heure, l'opérateur, la taille des échantillons, le résultat.
5. **Si un test échoue** : arrêter la ligne, retenir tout le produit depuis le dernier test réussi, prévenir l'AQ, noter la mesure corrective.

## 4. Exemple de traitement d'une déviation
> 9 h 40 test OK — 10 h 40 test inox ÉCHOUÉ.
> Mesure corrective : tout le produit emballé entre 9 h 40 et 10 h 40 retenu et repassé dans un détecteur vérifié ; détecteur réappris pour le produit ; cause notée (l'effet produit a changé après un changement de recette).
