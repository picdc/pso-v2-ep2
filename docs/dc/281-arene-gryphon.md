# 281 — L'arène du Gal Gryphon (phase 168)

_2026-12-20. Suite de `279-jungle-est-cote.md` et `280-gal-gryphon.md`. Image : `pso/scratch/p168/gdi/disc.gdi`.
Piste 3 `ce0f7140…`. Outil : `tools/dc/zone168.py`. Essai console à faire._

## 1. En jeu

Guilde, quête « Ep.II eastern jungle », garde en ville, « Gal Gryphon ». La démo d'entrée part à l'arrivée. À la mort du
boss, un téléporteur apparaît en (0, 60) et ramène en ville.

## 2. Une carte de la zone 0x12, pas une zone nouvelle

L'arène (`map_boss05`) est la **variante 6** de la zone 0x12, à l'étage 6. Elle ne charge rien de la jungle ni du Temple.

| Quoi | Variante 6 | Autres variantes |
|---|---|---|
| Initialisation, libération (`area_table[18]`) | listes propres (`ext168_area_init`) | `ext152_area_init`, 8C256A78 |
| Sons | `SE_BOSS05.MLT` : `SE_BOSS01.MLT` + 20 sons du boss ; fin 0x1D7300 sur 0x1EBEC0 | `SE_JUNGLE.MLT` |
| Musique | `gryphon.adx` du GC, lancée par la zone | `jungle.adx`, lancée par la quête |
| Caméras de démo | `ZONE168_OPCAM.BML`, `ZONE168_ENCAM.BML` | aucune |
| `is_boss_area` (8C032B3C) | vrai | comme le jeu |

- **Caméras** : `Bo05OpCam.rel` et `Bo05EnCam.rel` contiennent le même type de mouvement que les `.njm` `NCAM` du DC. Les
  drapeaux viennent du GC (80488F20) : 0x0C pour l'entrée (absolue), 0x48 pour la mort (relative au boss).
- **Placements** : départs et déclencheur du GC tels quels, événement GC tel quel. À la mort, il crée le groupe d'objets 1 :
  l'outil y met le téléporteur. Le script de quête ne pose la sortie qu'une fois la salle nettoyée.

## 3. Deux limites du jeu rencontrées

_(Remplacé par la phase 191, doc 311 : second dossier, plus de grande table.)_
**712 entrées par répertoire.** `system_init` appelle `gdFsInit(8, …, 0x2C8, …)`. « . », « .. » et les sous-dossiers comptent.
Au-delà, les derniers fichiers du dossier sont introuvables, sans message.

| Image | `/PSO` | `/PSO/SCENE` | Perdus dans `SCENE` |
|---|---:|---:|---:|
| Disque d'origine | 686 | 706 | 0 |
| 152, 154, 161, 163 | 690 à 703 | 714 | 2 |
| 164, 165 | 703, 705 | 721 | 9 |
| 166 | 705 | 739 | 27 |
| 167 | 709 | 757 | 45 |
| 168 | 715 | 766 | 0 (table agrandie) |

**Les images 152 à 167 ont donc un défaut** : les dernières cartes par ordre alphabétique (fin de `MAP_VS02`, puis `MAP_VS01` et `MAP_SOCCER15`)
ne sont plus lisibles. Elles servent au mode versus et au football. Mes essais ne l'avaient pas vu. Phase 168 : table de 1 024 entrées dans le bss
de l'extension (45 088 octets). L'outil compte les entrées de chaque image et refuse un dépassement.

**262 144 octets par fichier décompressé.** `TBinModel_load_bml` décompresse dans `nj_texture_buffer`. La motion d'entrée en fait
448 996 : elle a son propre fichier (`ZONE168_GRINTRO.BML`), chargé avec un tampon provisoire. Aucun autre BML de l'image
ne dépasse.

## 4. Essais dans Flycast (écran virtuel)

| Point | Vu |
|---|---|
| Démo d'entrée | survol, pose, cornes, rugissement, envol |
| Attaques | piqué, rase-mottes, tornade, tirs, marche, charge, cornes, foudre au sol |
| Dégâts | 133 à 134 par coup de sabre ; le joueur est blessé ; nom « Gal Gryphon » affiché |
| Mort | chute dans l'eau, gerbe, HUD rendu, téléporteur |
| Retour en ville | tas rendu en entier : 2 109 952 octets, comme avant |
| Ensuite, Jungle Est 1 | chargée, 649 Ko libres à l'arrivée |

- Tas libre dans l'arène : 579 Ko au plus bas.
- Table de répertoire : lue en mémoire, elle contient `SCENE` jusqu'à `MAP_VS02_02R.REL`.
- Pour aller vite, les PV du boss ont été abaissés et ceux du joueur remontés. Le dernier coup est un vrai coup.

## 5. Pas fait, pas vérifié

- Sons, musique, fluidité, console. Combat complet sans aide. Ultimate. Aucune partie versus lancée.
- Décor propre à l'arène : ajouté en phase 172 (`285-decor-arene-gryphon.md`).
- Objet rare : ligne du Dragon. En ligne : synchronisé depuis la phase 367 (doc [565](565-gal-gryphon-a-deux.md)).

## 6. Contrôles

- `tests/test_zone168.py` : menu, script d'arrivée, placements, caméras, chargement et libération par carte, zone de boss,
  répertoires. `tests/test_enemy168.py` : les deux BML, dont aucun ne dépasse le tampon par mégarde.
- Image 167 refaite : piste 3 identique (`ced3a4d4…`).
- Suite complète : 352 tests, 0 échec, 17 sautés.
