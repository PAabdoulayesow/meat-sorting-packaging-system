# 03 — Liste d'entrées/sorties et câblage

Appareils terrain 24 VCC, PNP, sauf indication. Zone de lavage : appareils IP69K, boîtiers inox, connecteurs M12.

## Entrées TOR
| Tag | Description | Appareil | Contact | Sécurité positive |
|---|---|---|---|---|
| I_EStopOK | Chaîne d'arrêt d'urgence saine | Contact auxiliaire du relais de sécurité | NO (fermé si sain) | L'arrêt réel est câblé par le relais de sécurité (CSA Z432), pas par l'automate |
| I_StartPB | Bouton marche | BP 22 mm vert | NO | |
| I_StopPB | Bouton arrêt | BP 22 mm rouge | **NF** | Fil coupé = arrêt |
| I_DriveFault[0..3] / I_DriveRunning[0..3] | État des variateurs : étiqueteuse, convoyeur DM, bande de pesage, entrée | Mot d'état EtherNet/IP (ou sorties relais) | — | Retour de marche surveillé par la séquence PackML Starting |
| I_PalletizerFull | Aval bloqué | Échange avec le palettiseur | NO | Met la ligne en SUSPENDED |
| I_PE_WeighIn | Boîte sur la bande de pesage | Cellule reflex | Clair | |
| I_Encoder | Position du convoyeur | Voie A du codeur → entrée comptage rapide | Impulsions | Entrée HSC, pas une entrée standard |
| I_MD_Detect | Métal détecté | Relais du détecteur | NO | |
| I_MD_Healthy | Détecteur en bon état | Relais du détecteur | **NF** | Fil coupé = défaut = arrêt ligne |
| I_AirOK | Pression d'air des éjecteurs OK | Pressostat | NO | Pas d'air = pas de rejet = arrêt |
| I_RejConfirm_MD | Boîte vue dans le bac de rejet | Cellule en travers de la goulotte | Clair | |
| I_BinFull | Bac de rejet plein | Détecteur diffus | NO | |
| I_KeyReset | Réarmement AQ / maintenance | Commutateur à clé | NO | |

## Sorties TOR
| Tag | Description | Appareil |
|---|---|---|
| O_DriveRun[0..3] | Ordres de marche (4 variateurs) | Mot de commande EtherNet/IP |
| O_RejectMD | Électrovanne éjecteur métal | Vanne 24 VCC, impulsion 300 ms |
| O_RejectWeight | Électrovanne éjecteur poids | Vanne 24 VCC |
| O_PrintTrigger | Impression et pose | E/S de l'applicateur |
| O_Beacon_Red/Amber/Green | Colonne lumineuse | Colonne LED |

## Poste d'eau chaude (P&ID-002)
| Tag | Description | Signal | Étendue / note |
|---|---|---|---|
| TT-201 | Température du réservoir (régulation) | EA 4–20 mA, transmetteur sonde Pt100 | 0–120 °C ; < 3,8 ou > 20,5 mA = mauvaise qualité |
| TT-202 (TSHH) | Capteur indépendant très haut | EA 4–20 mA | Déclenchement ≥ 95 °C |
| LT-203 | Niveau du réservoir | EA 4–20 mA, transmetteur de pression | 0–100 % |
| PT-101 (PAL) | Pression d'air des éjecteurs | EA 4–20 mA | 0–1000 kPa, alarme < 450 kPa |
| TV-201 | Vanne de régulation vapeur | SA 4–20 mA | Fermée par manque d'air |
| XV-202 | Vanne d'isolement vapeur | ST 24 VCC | Désexcitée = fermée |
| LV-203 | Remplissage eau froide | ST 24 VCC | |
| XV-101 | Vanne de purge air des éjecteurs | ST 24 VCC | Désexcitée = mise à l'échappement (cadenassage) |
| P-201 | Marche / retour de marche pompe | Réseau ou ST/ET | |

## Données analogiques / réseau
| Tag | Description | Source | Signal |
|---|---|---|---|
| diScaleGross_g | Poids brut | Indicateur de poids | Assemblage EtherNet/IP, registre Modbus TCP ou sortie ASCII série continue. Pas de 4–20 mA pour le pesage commercial |
| Consigne de vitesse | Vitesse convoyeur | Variateur | Mot réseau ou 0–10 V / 4–20 mA |

## Bonnes pratiques de câblage
- Séparer le 24 VCC de commande et la puissance 120/600 VCA dans les goulottes.
- Fusible ou disjoncteur électronique par groupe d'appareils terrain.
- Câble blindé pour codeur et cellules de charge ; blindage mis à la terre d'un seul côté (côté armoire).
- Boîte de jonction des cellules de charge étanche au lavage ; dessiccant vérifié en maintenance préventive.
- Repérer chaque fil avec le nom du tag aux deux extrémités.
