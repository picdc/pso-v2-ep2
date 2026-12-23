# 342 — Banc d'essai GC (Dolphin) ↔ DC (Flycast)

_2026-12-21, phase 220 (coordination, demande de l'utilisateur). Suite de l'étude [341](341-dolphin-cote-a-cote.md).
Spec : `specs/220-dolphin/`. Sorties et photos hors dépôt : `../scratch/p220/`._

## Bilan

| Lot | État | En bref |
|---|---|---|
| 1. Recopie GC → DC | **fait** | `tools/fiche_gc_dc.py` : fiche lue en mémoire GC, écrite en mémoire DC. Tali (RAcaseal niv. 1) joue sur DC. Test sans émulateur. |
| 2. Aller à un étage dans Dolphin | **fait** | Montagne (étage 8), Normal, par écriture en mémoire, sans passer par la ville. Variante de carte imposable. |
| 3. Première comparaison | **fait** | Ul Gibbon et Merillia en Montagne : PV, ATP, EVP, DFP, ATA, BattleParam **identiques** ; mêmes positions. Écarts signalés : ATP et ATA du joueur ; Ul Gibbon plus agressif sur DC (§4). |
| 4. Mode d'emploi | **fait** | §1. |

## 1. Mode d'emploi

Un seul Dolphin et un seul Flycast à la fois. Le banc les lance l'un après l'autre (trois cœurs, 0 à 2).

```sh
# tout le banc : GC, puis DC, puis les écarts (environ 15 min)
python3 tests/jeu/banc_gc_dc.py NOM [--etage 8] [--variante 1,1] [--trames 3600] [--ecart 25]
python3 tests/jeu/banc_gc_dc.py NOM --gc-seul      # GC seul ; --dc-seul reprend la fiche GC déjà relevée
# phase 261 (doc 380) : épisode, difficulté, essais, coups donnés, deux images DC
python3 tests/jeu/banc_gc_dc.py NOM --episode 1 --etage 1 --difficulte 3 --essais 4 --position X,Y,Z \
        --frappe 1800 --joueur 1500,2000 --pv 9999 --gdi IMAGE.gdi --etiquette ep --sortie DOSSIER --dolphin DOSSIER
```

- Sorties : `../scratch/p220/banc/NOM/` : `resultats.json` (relevés des deux côtés, écarts), `fiche-gc.bin`,
  `fiche-dc-depart.bin`, photos `gc-depart.png`, `dc-depart.png` (arrivée), `gc-combat.png`, `dc-combat.png` (fin des coups).
- Entrées par défaut : disque GC `../pso-v2-ep2/disc/GPOP8P.iso` (`--iso`), carte `../scratch/p220/carte-gc` (`--carte`,
  dossier de .gci : Tali, de l'étude 341), image DC `../scratch/p220/gdi/disc.gdi` (`--gdi` ; copie de l'image de la phase 230),
  console Flycast `../scratch/p220/flycast-base` (`--console` ; copie de `base-essai`, identité inventée).
- Écrans : Dolphin prend le premier libre de :141 à :149 ; Flycast :151 (`--ecran-dc`, :151 à :159).
- `--variante carte,placements` : impose la variante de l'étage des deux côtés. Sans elle, celle tirée par le GC est reprise
  côté DC.
- Le banc s'arrête proprement sur SIGTERM (Dolphin tué par SIGKILL après 3 s s'il ignore SIGTERM).

Pièces détachées, pour d'autres essais :

```python
import sys; sys.path[:0] = ["tests/jeu", "tools"]
import dolphin, banc_gc_dc as B
with dolphin.Console("essai", "../scratch/p220/carte-gc") as c:      # Xvfb + espace réseau vide + Dolphin + relais GDB
    B.gc_ville(c)                                                     # titre -> solo -> 1er perso -> épisode 2
    B.gc_aller(c, 8, (1, 1))                                         # Montagne, variante de carte 1, placements 1
    c.mem.lire(0x8050FA30, 4); c.mem.ecrire(adr, octets)             # mémoire GC (gros-boutiste), 0,25 s par requête
    c.bouton("A"); c.stick(0.5, 0.0, 1.0); c.photo("x.png")          # manette par tube, photo de l'écran virtuel
```

```sh
python3 -I tests/jeu/dolphin.py lire essai 0x804FF0E0 4            # pendant qu'une console « essai » tourne
python3 -I tools/fiche_gc_dc.py montrer FICHE.bin --gc|--dc
python3 -I tools/fiche_gc_dc.py convertir GC.bin DC.bin SORTIE.bin
python3 -I tests/jeu/carte_gc.py systeme|region|greffe ...         # carte GPOP depuis une sauvegarde GPOJ (doc 341 §3)
```

## 2. Adresses GC (GPOP8P) employées

Tirées de l'export Ghidra (`build/decomp/`, appariement `analysis/gc-dc-match.tsv`) puis vérifiées dans Dolphin.

| Quoi | GC | DC | Source |
|---|---|---|---|
| mode de la boucle principale | 804FF0E0 (14 = hors ligne, 10 = titre et menus, 3 = démo, 9 = film) | 8C42D600 (15) | 8000FDCC ↔ 8C01BBEC `main_sequence_loop`, table 804808FC |
| compteur de trames | 805D15E4 | 8C428D44 | idem |
| AreaDispatch (+4 étage, +0xC suivant, +0x18 variante) | 80516BC0 | 8C4809C0 | `dc_area_dispatch_set_floor` 80227DD8 ; `TLobby_on_recv_start_game` |
| demande de changement d'étage | 805D0BF8 | 8C42D640 | 8000FA0C ↔ 8C01C1D0 `request_floor_change` |
| étages : zone, variante de carte, variante de placements | 80514940 (18 × 12 o) | 8C4F2450 / 8C4F23C0 | FUN_8020716c ; mesuré |
| fiche du personnage (partie 1) | pointeur en 805D21A0 | pointeur en 8C4EC4E0 | 8020293C (hors ligne) ; arch/31 |
| liste d'objets ; joueurs | 8050E480 ; 8050FA30 | 8C477D40 ; 8C42D92C | étude 341 |
| entité : id, position, PV, PV max, stats | +0x1C, +0x38, +0x32C, +0x2B8, +0x2B0 | +0x20, +0x3C, +0x330, +0x198, +0x184 | gc-dc-fields.tsv ; mesuré |
| ATP, EVP, DFP, ATA courants ; dernier attaquant | +0x2C8, +0x2CC, +0x2CE, +0x2D0 ; +0x2D4 | +0x1AA, +0x1AE, +0x1B0, +0x1B2 ; +0x1B6 | arch/32 §5.1, décalage de +0x120 |

**Aller à un étage (lot 2)** : en partie hors ligne (mode 14), écrire l'étage dans AreaDispatch +0xC, la variante de carte
dans +0x18, puis 1 dans la demande. Le jeu fait comme un téléporteur (`game_mode_offline_change_floor` 801A38A0). Pour
imposer la variante, écrire aussi la ligne de l'étage en 80514940 (+4 carte, +8 placements). Montagne = étage 8 (zone
0x1A). Les dialogues d'arrivée en ville peuvent rester ouverts : le changement passe. Le GC n'a pas d'équivalent de
`offline_start_area` (8C30BC48) : on part toujours de la ville. Normal : seule difficulté d'un personnage neuf hors ligne.

Vitesse : `EmulationSpeed = 0` (sans limite), rendu logiciel. Environ 13 trames de jeu par seconde en Montagne, moins
quand on lit souvent (chaque lecture met le jeu en pause). Côté DC, Flycast en avance rapide : bien plus vite.

## 3. Recopie d'un personnage (lot 1)

La partie 1 du fichier de personnage a **la même disposition** sur GC et sur DC (0x41C octets ; 802C3708 ↔ 8C027FF0
`player_save_to_char_data`) : inventaire +0x004, stats +0x34C, apparence +0x370, palettes +0x3C0, techniques +0x408.
Le GC est gros-boutiste ; mais **les octets des objets sont dans le même ordre** des deux côtés (mesuré : mag
`02 00 05 00 F4 01 …`, outils, drapeaux 0x4C d'un objet équipé).

Recopiés : nom, section ID, classe, drapeaux de classe, apparence (costume, peau, visage, tête, cheveux et couleurs,
proportions), stats (ATP à ESP, deux flottants), niveau, EXP, méseta, matériaux, inventaire, techniques.
Gardés du DC : langue, couleur du nom et sa somme, octets de validation et de version, palettes d'actions (disposition
différente : GC `01 06 00 00 02 00 00 01…`, DC `01 00 00 00 02 00 00 00…`). Hors de cette partie, donc jamais recopiés :
`creation_timestamp`, `signature`, `save_count`.

Objets : codes par `tools/dc/items176.py` (objets portés, même règle que `loot_code_map` sans les noms du disque), puis
`analysis/objets-absents.tsv` : un objet GC absent de la Ver.2 et non porté est retiré (rapporté). Ids renumérotés
0x00010000 + n. Drapeaux : gardés si l'objet est équipé (bit 0x08), sinon 0 (le GC met 0x50 sur les outils).
Classes 9 à 11 du GC (HUcaseal, FOmar, RAmarl) : refusées.

Côté DC, la fiche est écrite dans `char_file_part1` en ville, puis la partie est relancée (`offline_start_area`) : le
joueur est reconstruit depuis la fiche. Vu en jeu : « Tali », RAcaseal, niveau 1, 31 PV, Handgun, Frame, mag, quatre
Monomate et quatre Monofluid.

Mag : la synchro, le QI, les photon blasts et la couleur ne sont pas rangés pareil. Traduits depuis la phase 377 (doc 477) ;
avant, ils étaient recopiés tels quels et donc faux côté DC.

## 4. Résultats (lot 3) : Montagne, Normal, variante 1,1

Essais `essai1`, `essai2` et `essai3` (`../scratch/p220/banc/` ; `essai3` reprend la fiche et le GC d'`essai2` avec le
compteur de trames du jeu côté DC). Même personnage (Tali), même départ (−385, −170, 55) des deux côtés.

**Monstres de la salle de départ** : 1 Merillia, 2 Ul Gibbon des deux côtés, **aux mêmes positions** au dixième près.

| Monstre | PV max | ATP | EVP | DFP | ATA | BattleParam (atp mst evp hp dfp ata lck esp, exp) |
|---|---|---|---|---|---|---|
| Ul Gibbon (GC = DC) | 225 | 192 | 189 | 37 | 240 | 192 56 189 225 37 90 8 5, 12 |
| Merillia (GC = DC) | 170 | 193 | 85 | 45 | 93 | 193 0 85 170 45 93 8 5, 11 |

Aucun écart sur les monstres : les fiches GC de l'épisode II sont bien celles du DC en Normal.

**Joueur** (mêmes stats de fiche : ATP 20, EVP 31, HP 17, DFP 28, ATA 45, LCK 10) :

| Champ de combat | GC | DC |
|---|---|---|
| PV max | 31 | 31 |
| EVP | 36 | 36 |
| DFP | 33 | 33 |
| **ATP** (+0x2C8 / +0x1AA) | **20** | **41** |
| **ATA** (+0x2D0 / +0x1B2) | **103** | **98** |

Écarts à étudier (pas corrigés ici) : ATP et ATA du joueur armé d'un Handgun. Pistes : la fiche du Handgun (ItemPMT
GC ≠ DC), le calcul de l'ATP du joueur (le champ GC peut ne pas contenir l'arme), le bonus de classe. À confirmer par
l'écran d'état du personnage des deux côtés (TODO-essais).

**Coups reçus** : voir §4.1.

Photos (hors dépôt) : `banc/essai1/gc-depart.png` et `dc-depart.png` montrent la même vue (fougères, conteneur, caisse
à droite) ; `gc-combat.png` et `dc-combat.png` le même Ul Gibbon devant la même passerelle.

### 4.1 Coups

_Note corrigée en phase 261 (doc 343 §4, point 4)._

Joueur posé à 25 unités du premier Ul Gibbon, PV max et PV mis à 999, rendus après chaque coup ; 5 400 trames de jeu
(compteurs 805D15E4 et 8C428D44, incrémentés à chaque tour de la boucle du mode des deux côtés).

| | Coups | 31 PV | 26 PV | Attaquants |
|---|---:|---:|---:|---|
| GC (`essai2`) | 13 | 12 | 1 | les deux Ul Gibbon (7 et 6) |
| DC (`essai3`) | 23 | 9 | 14 | les deux Ul Gibbon (9 et 14) |

- **Mêmes dégâts** : 31 et 26 des deux côtés. 31 = (ATP 192 − DFP 33) / 5, arrondi ; 26 vient d'une autre attaque.
  `essai1` (PV non relevés, 31 PV au départ) : coups de 31 (mort) des deux côtés ; un premier essai à la main : 26 des deux côtés.
- **Écart non confirmé** (corrigé en phase 221, doc 343 ; note reprise en phase 261) : le 13 contre 23 venait d'un seul
  essai de chaque côté. Refait avec 3 et 4 essais : GC 19,0 coups, DC 18,2 ; 13 à 25 coups d'un essai à l'autre du même côté.
- **Unité vérifiée** : 2 retraces VI (GC) ou 2 vblanks (DC) par trame de jeu, des deux côtés. Compter en trames de jeu
  suffit. `essai2` côté DC comptait en vblanks (5 400 images = 2 700 trames) : ses 10 coups ne sont pas comparables.
- **31 = saut d'attaque (phase 12), 26 = Foie (phase 20)** : (0,85 × 192 − 33) / 5. La phase de l'attaquant est
  maintenant notée à chaque coup par le banc (phase 261).

## 5. Limites

- Le réseau GC reste bloqué (DHCP, étude 341 §5) : pas de `$savechar`/`$loadchar`. La recopie passe par la mémoire.
- Une seule difficulté (Normal) : le personnage de la carte est neuf. Pour Hard et plus, il faudrait écrire la difficulté
  GC avant la partie (805D1790 d'après `TLobby_on_recv_start_game`, non essayé).
- Monstres : seuls ceux de la salle de départ existent au chargement. Pour un autre monstre (Gibbles), choisir la variante
  et l'étage où il est près du départ, ou déplacer le joueur vers sa salle (événement de salle à déclencher).
- Le rendu logiciel de Dolphin est lent ; un relevé de coups de 5 400 trames prend environ 8 minutes côté GC.
