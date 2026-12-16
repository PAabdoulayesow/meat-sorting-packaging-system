# Studio 5000 program – ladder + structured text
**English** | [Français](#français)

`P01_PackagingLine.L5X` is a **Studio 5000 Logix Designer program export** (CompactLogix / ControlLogix) for the automated meat sorting & packaging line. It holds 5 ladder routines and 3 structured text routines, about 100 commented tags.

| Routine | Language | What it does |
|---|---|---|
| `MainRoutine` | Ladder | Calls every routine (JSR) |
| `R01_RunControl` | Ladder | Permissives, start/stop seal-in, conveyor VFD run + 3 s feedback supervision, stack lights |
| `R02_Checkweigher` | ST | Classifies each box on stable weight: accepted / underweight / overweight |
| `R03_Reject_CCP` | Ladder | **HACCP CCP metal detection**: travel timer, reject pusher, fail-safe confirmation in locked bin, latched line stop |
| `R04_Sorter` | ST | Encoder-tracked sortation, queue of 20 boxes, 4 pneumatic diverters by grade |
| `R05_ComboDumper` | Ladder | **Hydraulic** combo dumper step sequence (clamp, raise, dwell, lower, unclamp), guard interlock, 15 s step watchdog, recovery |
| `R06_VisionHandshake` | ST | PLC ↔ grading camera handshake (trigger, result, 500 ms timeout → no-read) |
| `R07_Alarms` | Ladder | Fault summary, `Alarm_Word` bits for HMI/SCADA, horn + acknowledge |

Readable on GitHub without Studio 5000: [`ladder_listing.md`](ladder_listing.md) (every rung), the `.st` files, and [`tag_list.md`](tag_list.md).

## Import into Studio 5000 (v30 or later)
1. **File → New** project: CompactLogix 5380 (e.g. 5069-L320ER) or Emulate 5570.
2. In the Controller Organizer: **Tasks → MainTask → right-click → Add → Import Program…** and select `P01_PackagingLine.L5X`. Click **OK**.
3. **Logic → Verify → Controller**: no errors expected.
4. Test without hardware in Logix Emulate / FactoryTalk Logix Echo: go online, toggle the `I_` tags in the tag monitor and watch the rungs.

Field I/O tags (`I_…`, `O_…`) are ordinary program tags so the logic runs without hardware. On a real controller, change them to alias tags of the I/O modules.

---

## Français
`P01_PackagingLine.L5X` est un **export de programme Studio 5000 Logix Designer** (CompactLogix / ControlLogix) pour la ligne automatisée de tri et d'emballage de viande. Il contient 5 routines en ladder et 3 en texte structuré (ST), avec environ 100 variables commentées.

| Routine | Langage | Rôle |
|---|---|---|
| `MainRoutine` | Ladder | Appelle toutes les routines (JSR) |
| `R01_RunControl` | Ladder | Permissifs, marche/arrêt auto-maintenu, variateur du convoyeur + surveillance du retour de marche (3 s), colonne lumineuse |
| `R02_Checkweigher` | ST | Classe chaque boîte sur poids stable : conforme / sous-poids / sur-poids |
| `R03_Reject_CCP` | Ladder | **CCP HACCP détection de métaux** : temporisation de transfert, éjecteur, confirmation sécurisée dans le bac verrouillé, arrêt ligne mémorisé |
| `R04_Sorter` | ST | Tri suivi par codeur, file de 20 boîtes, 4 déflecteurs pneumatiques par grade |
| `R05_ComboDumper` | Ladder | Séquence du basculeur **hydraulique** (serrage, levée, temporisation, descente, desserrage), verrouillage du protecteur, chien de garde de 15 s par étape, reprise après défaut |
| `R06_VisionHandshake` | ST | Échange automate ↔ caméra de classement (déclenchement, résultat, délai de 500 ms → non-lu) |
| `R07_Alarms` | Ladder | Synthèse des défauts, bits `Alarm_Word` pour IHM/SCADA, klaxon + acquittement |

Lisible sur GitHub sans Studio 5000 : [`ladder_listing.md`](ladder_listing.md) (tous les réseaux), les fichiers `.st` et [`tag_list.md`](tag_list.md).

### Importer dans Studio 5000 (v30 ou plus récent)
1. **File → New** : CompactLogix 5380 (par ex. 5069-L320ER) ou Emulate 5570.
2. Dans le Controller Organizer : **Tasks → MainTask → clic droit → Add → Import Program…**, choisir `P01_PackagingLine.L5X`, puis **OK**.
3. **Logic → Verify → Controller** : aucune erreur attendue.
4. Tester sans matériel dans Logix Emulate / FactoryTalk Logix Echo : passer en ligne, forcer les variables `I_` dans le moniteur et observer les réseaux.

Les entrées/sorties (`I_…`, `O_…`) sont des variables de programme ordinaires, pour que la logique tourne sans matériel. Sur un vrai automate, on les remplace par des alias vers les modules d'E/S.
