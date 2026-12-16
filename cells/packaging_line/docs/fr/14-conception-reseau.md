# 14 — Conception du réseau et de l'architecture

Plan : [NET-001](../drawings/NET-001_network.svg). Détails des protocoles : doc 04.

## 1. Exigences
| N° | Exigence |
|---|---|
| N1 | Trafic de commande isolé de l'informatique de l'usine (pas de tempête de diffusion, pas de PC de bureau sur le VLAN de commande) |
| N2 | Le SCADA continue si le réseau usine tombe ; la ligne continue si le SCADA tombe |
| N3 | Les signaux du CCP (détecteur de métaux) ne dépendent jamais du réseau |
| N4 | La maintenance peut diagnostiquer à distance par un chemin contrôlé uniquement |
| N5 | Couche physique résistante au lavage |
| N6 | Chaque appareil documenté : IP, MAC, micrologiciel, port du commutateur |

## 2. Choix d'architecture
| Choix | Raison |
|---|---|
| Niveaux Purdue 0–1 / 2 / 3–4 dans des VLAN séparés, routés par un pare-feu | N1, N4 ; zones et conduits ISA/CEI 62443 |
| Un commutateur industriel administrable par ligne (Stratix 5700 / Scalance XC / Moxa EDS) | IGMP snooping pour le multicast EtherNet/IP, VLAN, recopie de port pour le diagnostic |
| Étoile pour une ligne ; Device Level Ring si la ligne passe à plusieurs commutateurs | Simple ; le DLR rétablit en moins de 3 ms sur coupure de câble |
| Seul l'automate parle au terrain ; le SCADA lit l'automate, pas les variateurs | Source unique de vérité, moins de trafic |
| Détecteur de métaux et AU câblés | N3 ; la sécurité et la salubrité ne dépendent pas des communications |
| Fibre entre l'armoire de ligne et la salle serveur | Distance > 100 m et immunité aux perturbations |

## 3. Table des ports (SW-01)
| Port | Appareil | IP | VLAN | Câble |
|---|---|---|---|---|
| 1 | PLC-01 | 192.168.10.10 | 10 | Cat6 STP, armoire |
| 2 | HMI-01 | 192.168.10.20 | 10 | Cat6 STP, M12 au poste opérateur |
| 3–7 | VFD-CV01, CW01, MD01, LB01, P201 | .31–.35 | 10 | Cat6 STP, M12 codage D |
| 8 | Recopie de port (Wireshark) | — | — | réserve, désactivé hors usage |
| 9 | IND-01 balance | .40 | 10 | Cat6 STP |
| 10 | PRN-01 | .50 | 10 | Cat6 STP |
| 11 | Portable de maintenance | .100 | 10 | Cat6, port désactivé par défaut |
| G1 | Liaison vers pare-feu | — | trunk | Fibre multimode LC |

## 4. Estimation du trafic
E/S EtherNet/IP à RPI 20 ms : 5 variateurs × 2 sens × 50 paquets/s = 500 paquets/s ; balance à 50 ms ≈ 40 paquets/s ; IHM/SCADA ≈ 20 paquets/s. Total ≈ 600 paquets/s — très loin de la limite d'un lien 100 Mbit/s. Le vrai risque est l'inondation multicast sans IGMP snooping, pas la bande passante.

## 5. Liste des câbles (extrait)
| Câble | De | Vers | Type | Longueur | Cheminement |
|---|---|---|---|---|---|
| NC-001 | SW-01 P1 | PLC-01 | cordon Cat6 STP | 1 m | dans l'armoire |
| NC-003 | SW-01 P3 | VFD-CV01 | Cat6 STP, M12-RJ45 | 18 m | chemin T1 |
| NC-010 | SW-01 G1 | Salle serveur | fibre OM3 2 brins | 160 m | chemin T4 |
| IC-020 | ET automate | MD-01 bon fonctionnement | 4 × 0,75 mm² blindé | 12 m | conduit, séparé de la puissance |

## 6. Liste de mise en service
Ping de chaque appareil ; vérifier la table IP/MAC par rapport au registre ; vérifier vitesse/duplex sur le commutateur ; provoquer une coupure de câble et confirmer l'alarme COMM_STALE de l'IHM ; capturer 1 minute de trafic et vérifier l'absence de diffusion inattendue ; sauvegarder la configuration du commutateur et les règles du pare-feu avec la sauvegarde de l'automate.
