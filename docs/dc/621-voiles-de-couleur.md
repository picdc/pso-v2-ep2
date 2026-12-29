# 621 : voiles de couleur (F92D du GC, F8F3 ici)

Phase 449, 29 décembre 2026. Spec : `specs/449-voiles-de-couleur/spec.md`.

- Les voiles de couleur des quêtes du GC (nuit, éclairs, alarme rouge, fondus) se voient sur Dreamcast. 23 quêtes servies en profitent.
- TA sous le voile, un joueur et trois PNJ : **0,848 au plus** (Labo de q494 ; 0,854 sans voile au même endroit). La limite est 0,9.
- Mémoire : 124 480 octets libres au plus bas, 0 refus.
- Coût du client : +640 octets d'extension, +32 de bss. Marge restante : 19 872 octets. Il faut une image neuve.
- Rien n'est essayé sur console.

## 1. Ce que fait le GC

- F92D (801E7C2C) lit cinq registres : rouge, vert, bleu, alpha, durée en images.
- Le voile part de la couleur affichée et va à la nouvelle, pas à pas. Il reste ensuite, jusqu'au voile suivant.
- La couleur (80519754) revient à zéro à chaque changement d'étage, quand le système des fenêtres est recréé.
- Il est dessiné avant les fenêtres (8024CAEC) : l'affichage du joueur, la carte et les dialogues restent devant.

## 2. Sur Dreamcast

- `ext/voile449` : opcode **F8F3** (deux mots de la table : 8C324560 et 8C324564). Prochain opcode libre : F8F4.
- Un objet attaché à `tl_01`, donc détruit à chaque changement d'étage comme au GC ; un rectangle plein écran, à la profondeur -10.
- `quest216.py` traduit F92D en F8F3. Seules les quêtes servies l'emploient (`quest452.py`) ; les scripts de l'image ne changent pas.
- **Une image d'avant la 449 ne connaît pas F8F3 : q232 n'y démarre pas.** L'image et les fichiers servis se livrent ensemble.

## 3. Quêtes servies dont le script change

q141, q147, q184, q201, q203, q207, q211, q216, q219, q220, q222, q229, q230, q232, q236, q237, q239, q438, q494, q497, q498, q499, q500.
Aucun `.dat` ne change. q204 garde son voile retiré.

## 4. Mesures

Image i449b, Flycast, `tests/jeu/voiles449.py` : un voile (0, 0, 32, alpha 128) est tenu pendant chaque mesure, la moitié des monstres
de chaque étage est vaincue.

| Quête | TA au plus par étage | Tas au plus bas |
|---|---|---:|
| q232 | Labo 0,747 ; 16 : 0,387 | 486 176 |
| q230 | Labo 0,559 ; 2 : 0,344 ; 3 : 0,391 ; 4 : 0,341 ; 5 : 0,744 ; 6 : 0,442 ; 7 : 0,645 | 395 488 |
| q494 | Labo 0,848 ; 2 : 0,418 ; 3 : 0,656 ; 5 : 0,477 ; 6 : 0,280 ; 7 : 0,664 ; 8 : 0,595 ; 9 : 0,714 ; 10 : 0,629 ; 16 : 0,070 ; 17 : 0,365 | 124 480 |

- **Le voile seul** : 0,001 à 0,002 de TA, vu à l'étage 16 de q494, où rien d'autre ne bouge. Ailleurs, l'écart entre « avec » et
  « sans » (-0,13 à +0,23) vient des monstres et des PNJ, qui bougent entre les deux mesures.
- **Scènes de la quête lancées à leur étiquette** : q232 (621, 642, 671), q494 (716, 140, 684, 754), q230 (150, 587). Les couleurs
  changent comme prévu. TA au plus 0,724.
- **q230** retire les PNJ du banc, car son script gère lui-même les places des joueurs. Le banc les recrée avant chaque étage.
  Au premier passage, sans eux, le banc avait marqué la quête « RATÉ » pour cette seule raison.

## 5. Photos

`photos/449-voiles/449-voiles-gc-dc.png` : même endroit du Temple, sans voile puis cinq couleurs. Les teintes
concordent. Le carré sombre derrière la carte, sur les voiles clairs, est aussi au GC. Les couleurs sont posées par le banc : ce ne
sont pas des scènes de quête.

## 6. Piège rencontré

Au premier essai (i449a), le voile était invisible : le tampon des noms de textures de la phase 422 débordait sur ses constantes.
Corrigé à part, phase 449a (doc [532](532-ecrans-titre-creation.md), § 9, avec la liste des images touchées).

## 7. Reste à voir

- La console, et le jeu à plusieurs : chaque console exécute l'opcode dans son propre script, non essayé à deux.
- Les 20 autres quêtes de la liste n'ont pas été rejouées avec leurs voiles.
