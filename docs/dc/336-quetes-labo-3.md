# 336 — Phase 218 : quêtes du Labo, série 7

_2026-12-21. Suite du doc 335 (phase 217). Spec : `specs/218-quetes-labo-3/`._
_Outils : `tools/dc/zone218.py` (image, reprend `zone217.py`), `tools/dc/quest216.py` (traducteur) ; tests : `tests/test_zone218.py`._

## Résultat

Les cinq quêtes 7-1 à 7-5 (q431 à q435) suivent 6-5 au comptoir du Labo. Image complète, « contrôle : OK », quinze quêtes
relues conformes, récompenses relues dans l'ItemPMT de l'image. **Pas encore essayé dans Flycast.**

## Clés de la jungle

Au GC, le grand bouton (`TOKeyJungleMain`, 0x0205, param4 k = 0..2) pose le drapeau de quête 0x46 + k. Au DC, la phase 163 lui
fait poser l'interrupteur 0xF0 + k de son étage, sans rien écrire dans la sauvegarde (la grande porte du Centre s'ouvre sans
verrou, doc 282). La série 7 attend ces drapeaux par `gget` en boucle (7-1 : 0x46, 7-2 : 0x47, 7-3 : 0x48, 7-5 : les trois).

Choix : chaque `gget` d'un de ces drapeaux lit aussi l'interrupteur du bouton. `zone218` relève dans le `.dat` l'étage de
chaque bouton (`quest216.KEYS`) ; le traducteur écrit :

    gget 0x46+k, r ; leti t, étage ; leti t+1, 0xF0+k ; F82E t (t+2 = interrupteur posé) ; or r, t+2

`t` : trois registres que le script ne nomme pas. Pourquoi pas un fil qui pose le drapeau : il faudrait une étiquette et un
fil de plus, et écrire 0x46..0x48 dans la sauvegarde ; l'effet est le même pour la quête, et rien d'autre ne lit ces drapeaux
au DC (la porte n'a pas de verrou). Boutons : 7-1 étage 7, 7-2 étage 8, 7-3 étage 9, 7-5 étages 7, 8, 9 ; 7-4 n'en a pas
(elle pose les trois drapeaux elle-même).

## Gal Gryphon (7-5)

Étage 0xC, variante 6 (`map_boss05`, phase 168). Les placements de la quête passent par la route de l'arène du jeu libre
(`zone164.route`). Sa sortie est déjà un `TObjWarpJung` 0x0201 du groupe 1, que l'événement du GC crée à la mort du boss :
elle devient le téléporteur 0x0002 vers l'étage 0, le Labo. Sortie en (50, 0, 65).

## Défaut d'origine de la 7-2

`set_qt_success` vise l'étiquette 0x14, absente de la table. Dans 7-1 et 7-3, 0x14 est le `switch_call r252` des méseta par
difficulté ; dans 7-2, ce même `switch_call` est à 0x00ED, sans étiquette. Le traducteur l'ajoute (`LABEL_ADD`).

## Jungle

- Règles du jeu libre (étages 5 à 9, phase 190). Capsules 0x229 -> terminaux 0x8B, comme au Temple.
- Les terminaux `TObjComputer` du GC (jungle) visent des étiquettes du script de zone du GC (210 à 280) ; aucune n'est dans
  les scripts de quête. Elles passent à 0 : `TObjMesBase` ne lance rien pour 0 (une étiquette vide ferait boucler le fil).
- 7-1 étage 5 : aucun ennemi. 7-1 étage 7, 7-2 et 7-3 : un brouillard GC d'entrée >= 64 retiré par endroit ; quelques objets
  sans sol retirés (2 au plus par étage), comme au jeu libre.
- Le Centre de 7-1 et 7-4 garde le téléporteur de boss du GC vers 0xC, que ces quêtes ne désignent pas : comme au GC.

## Récompenses (séries 5 à 8)

Les scripts donnent des codes GC (`item_create2`, 12 octets). Les armes d'Ep2 portées ont des ids DC propres : le traducteur
passe chaque fiche par `tools/fiche_gc_dc.py` (`code_dc`, tables de `items176.py`). Relu dans l'image : chaque récompense
est dans l'ItemPMT et porte le nom qu'elle a au GC. Le test `test_recompenses_dans_l_itempmt` échoue si l'une manque.

36 récompenses, dans 5-5, 6-5 et 7-5 (douze chacune : 4 par difficulté) ; aucune dans les autres, ni dans la série 8.

| Quête | GC | DC | Nom |
|---|---|---|---|
| 5-5 | 00 01 03 / 04 / 07 | identique | Pallasch, Gladius, DURANDAL |
| 5-5 | 00 0D 00, 00 07 06, 00 0E 00 | identique | PHOTON CLAW, WALS-MK2, DOUBLE SABER |
| 5-5 | 03 02 (disques) | identique | Foie niv. 8, Gifoie niv. 12, Rafoie niv. 16 |
| 6-5 | 00 06 03 / 04 / 07 | identique | Railgun, Raygun, BRAVACE |
| 6-5 | 00 04 06, 00 09 06, 00 0B 05 | identique | VJAYA, METEOR SMASH, BRAVE HAMMER |
| 6-5 | 03 02 (disques) | identique | Barta niv. 10, Gibarta niv. 14, Rabarta niv. 18 |
| 7-5 | 00 04 03, 00 04 04 | identique | Berdys, Gungnir |
| 7-5 | **00 89 00 -> 00 03 0A** | converti | MUSASHI |
| 7-5 | **00 89 01 -> 00 03 08** | converti | YAMATO |
| 7-5 | **00 8B 00 -> 00 07 0B** | converti | PHOTON LAUNCHER |
| 7-5 | **00 8B 01 -> 00 07 09** | converti | GUILTY LIGHT |
| 7-5 | **00 8C 01 -> 00 05 08** | converti | MAHU |
| 7-5 | 03 02 (disques) | identique | Zonde niv. 12, Gizonde niv. 16, Razonde niv. 20 |

Sans la conversion, les cinq armes de 7-5 auraient été des objets inconnus du DC. WALS-MK2 s'écrit « WALS°MK2 » au DC (même
objet, glyphe du tiret).

## Menu

Après 6-5 : 7-1 à 7-5 (rangs 29 à 33 ; 44 entrées sur 64). La quête k demande 0x213 + 2(k−1) ; chaque script de la série 7
pose le sien (0x227 à 0x22F, relu).

## Place

Extension : marge 193 856 (base 234) ; 256 mots du talon, aucun de plus. `/PSO/EP2` : 306/384. Piste 3 : sha1
`e747fb19e56796107a99f4aee28e170abef8f439`. `.dat` : 19 604 (7-4) à **91 816 octets (7-5)**, six étages ; le disque n'en a pas
au-delà de 65 576. Le `.dat` est lu par `syMalloc` à sa taille (8C150004) : à surveiller dans Flycast.

## Essai Flycast (à faire) : 7-5 et Gal Gryphon

Normal, octets à partir de 8C4EC1E0. Ouvrir 7-5 : poser 0x22D (fin de 7-4) : 8C4EC225 |= 0x04.

1. Labo, comptoir : « 7-5:Isle of Mutants ». Départ au Centre (étage 5).
2. Les trois boutons (Est, Montagne, Côte) : à chacun, le fil de la quête qui l'attend doit continuer (porte, message).
3. Téléporteur de boss du Centre -> Gal Gryphon (0xC). À sa mort, téléporteur au centre (50, 65) -> Labo.
4. Chef : la récompense dépend de la classe et de la difficulté. Pour voir une arme convertie, jouer en Hard ou plus haut
   (l'ordre du script laisse penser que Normal donne Berdys ou Gungnir ; non vérifié). Nom et modèle corrects dans
   l'inventaire ; 0x22F posé (8C4EC225 |= 0x01).
