# 08 — Guide de dépannage (scénarios de panne)

Méthode pour chaque cas : **Observer → Isoler (par moitiés) → Mesurer → Réparer → Vérifier → Documenter (analyse des causes si répétitif).**
Chaque scénario peut être reproduit avec le simulateur ou en forçant des entrées dans l'automate simulé.

### T1 — La ligne s'arrête : REJECT_NOT_CONFIRMED
- **Vérifier** : le produit a-t-il vraiment été rejeté ? Regarder dans le bac. Pression d'air au régulateur. Voyant de l'électrovanne au déclenchement. Alignement / saleté de la cellule de confirmation (très fréquent après le lavage).
- **Mesurer** : voyant de l'entrée automate de la cellule quand on la coupe avec la main ; en ligne, observer `fbMD.iFireN` et les positions.
- **Causes fréquentes** : lentille sale, poussoir trop lent pour la cadence, `diDistance` faux après une modification du convoyeur, joints de vérin usés.
- **Reproduire** : `python -m line_sim.plc_sim --reject-fail 1.0`.

### T2 — Beaucoup de rejets INSTABLE
- Boîte contre les guides, tension/centrage de la bande, vibration d'une machine voisine, humidité dans une cellule de charge après le lavage, boîte de jonction desserrée.
- Lire les points bruts de l'indicateur à vide : une dérive indique la cellule ou le câble.

### T3 — Le poids est faux mais stable
- Zéro non fait, débris sous la bande, mauvaise tare dans la recette, recette non changée. Vérifier avec une masse certifiée avant de toucher à l'étalonnage.

### T4 — Défaut variateur / le convoyeur ne démarre pas
- Lire d'abord le code sur le clavier (surintensité, surtension, défaut de terre, surcharge moteur). Vérifier bourrage, blocage mécanique, isolement du moteur (mégohmmètre, **avec cadenassage et variateur débranché**).

### T5 — Le SCADA affiche COMM_STALE
- Voyants lien/activité de l'automate et du port du commutateur. Ping de l'automate. Automate en mode Programme ? Conflit d'adresse IP (nouvel appareil avec la même IP) ? Wireshark sur un port recopié : les requêtes reçoivent-elles une réponse ?

### T6 — Un signal 4–20 mA lit 0 / mauvaise qualité
- Mesurer le courant de boucle en série. 0 mA = boucle ouverte (câble, fusible, alimentation). < 3,8 mA ou > 20,5 mA = signal de défaut du transmetteur (NAMUR NE43). Vérifier le 24 V et la polarité.

### T7 — Comptage codeur faux (rejet au mauvais endroit)
- Glissement de l'accouplement, mise à la terre du blindage, configuration du compteur rapide. Comparer les impulsions par mètre avec un déplacement mesuré.

### T8 — Valeur Modbus incohérente
- Ordre des octets/mots en 32 bits, décalage base 0 / base 1, mauvais numéro d'esclave, mauvais code fonction (registre d'entrée au lieu de maintien).

### T9 — Faux rejets du détecteur de métaux
- Effet produit (humide / salé / changement de température), bruit électrique des câbles de variateur près de l'ouverture, pièce métallique mobile près de la tête (protecteur desserré). Réapprendre le produit, vérifier les distances d'installation.

### T10 — L'imprimante imprime mais le code ne se lit pas
- Tête sale/usée (lignes blanches), contraste/vitesse, rouleau d'étiquettes. Vérifier la chaîne GS1 (format du poids `(3102)`, clé de contrôle) avec un vérificateur.

### T11 — La ligne reste en STARTING puis s'interrompt
- L'écran Séquence de l'IHM affiche l'étape et le code d'interruption (10–13 = quel variateur). Vérifier ce variateur : défaut au clavier, STO (sécurité) non relâché, voyant réseau, mappage du retour de marche.

### T12 — Eau chaude sous 82 °C (écart TIC-201)
- Comparer TT-201 et TT-202. Vérifier que TV-201 bouge réellement avec la sortie (essai de course 0/50/100 %), la pression vapeur, le purgeur sur les condensats (un purgeur bouché noie le serpentin), XV-202 ouverte. La température des stérilisateurs est une limite HACCP : prévenir l'AQ.

## Modèle d'analyse des causes (5 pourquoi)
| Pourquoi | Réponse |
|---|---|
| La ligne s'est arrêtée | Rejet non confirmé |
| Pourquoi non confirmé | La cellule n'a pas vu la boîte |
| Pourquoi | Lentille couverte d'un film d'eau |
| Pourquoi | Capteur monté lentille vers le haut sous les jets après le lavage |
| Pourquoi | Pas de règle d'orientation dans le standard d'installation |
| **Action** | Remonter lentille vers le bas, ajouter un capot, ajouter au contrôle quotidien et au standard d'installation |
