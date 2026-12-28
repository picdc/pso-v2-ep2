# 610 — Textes Ultimate des terminaux, écran du choix de l'épisode (phase 466)

_2026-12-28. Suite des docs [585](585-terminaux-complets.md) (terminaux) et [310](310-choix-episode.md) (choix de l'épisode)._

## 1. Résultat

- **Terminaux du Temple et du Vaisseau** : en Ultimate, ils donnent les noms et les textes d'Ultimate, comme au GC. Dans les autres difficultés, rien ne change.
- **Choix de l'épisode** : bandeau « SELECT EPISODE », sous-titre et textes du cadre du GC, en cinq langues. L'écran du mode garde « SELECT GAME MODE ».
- **« Disconnect VR link »** : les joueurs C et D partent et reviennent aussi, à quatre.
- **TA à quatre** : Gol Dragon 0,85 au plus, Gal Gryphon 0,64. Seuil : 0,9.

## 2. Textes Ultimate

Au GC, le script de zone a un double pour l'Ultimate (`map_ruin_e_u.bin`, `map_space_e_u.bin`). Pour la Jungle et les Fonds marins, les deux fichiers sont identiques.
`terminaux379.attach` copie maintenant les deux versions quand elles diffèrent. L'entrée du terminal lit la difficulté (`get_difficulty_level_v2`, F808) et prend la version d'Ultimate si elle vaut 3.

| Quête | Mémoire en plus, quête chargée |
|---|---:|
| q421 | 9 062 |
| q422 | 9 163 |
| q424 | 9 160 |
| q425 | 8 025 |
| q426 | 8 331 |
| q427 | 8 265 |
| q429 | 8 265 |
| q430 | 7 440 |

Extension : 0 octet. Les sept autres quêtes à terminaux ne changent pas.
Serveur : 16 fichiers changent, le `.bind` et le `.datd` de ces huit quêtes (les étiquettes d'après sont décalées, donc les placements aussi).

Vu en jeu, menu « Enemy data » :

| | Normal | Ultimate |
|---|---|---|
| q421, Temple | Rag Rappy, Dimenian, Mothmant/Monest, Poison Lily | El Rappy, Arlan, Mothvert/Mothvist, Ob Lily |
| q430, arène de Gol Dragon | Gillchic, Dubchic, Savage Wolf, Garanz… | Gillchich, Dubchich, Gulgus, Baranz… |

## 3. Choix de l'épisode

- **Bandeau** : rangée du GC (`f512_midashi_eng`), mise dans la cinquième rangée, libre, de la planche des titres. VRAM : 0 octet.
  L'écran prend cette rangée quand le prochain écran (8C334B78) est le 24.
- **Textes** : lus à la construction dans les textes du disque GC (`tools/dc/episode466.py`), japonais, anglais, allemand, français, espagnol. Le dépôt n'a que nos textes anglais par défaut.
- **Cadre** : le GC n'en a pas ici. Le nôtre s'élargit quand une ligne n'y tient pas (la première ligne française). Sa taille est rendue au jeu tout de suite après.
- **Extension** : 704 octets de plus que la phase 380, reste 24 160 ; 22 784 avec la phase 446 (image fusionnée).
- Les deux lignes « Episode 1 » et « Episode 2 » restent en texte simple ; au GC ce sont des images.

## 4. « Disconnect VR link » à quatre

Banc `terminaux2_379.py --nb 4 --fois 4`. Chacun part à son tour pendant que les autres se battent, puis revient ; les quatre consoles sont comparées.

- **q421 en Ultimate, étage 1** : A, B, C et D partent et reviennent ; monstres vaincus gardés et reçus, le terminal répond encore à chacun.
  Puis A et B au Labo ensemble, et l'étage vidé (118 sur 118). Creux 688 352, 0 refus.
- **Arène de Gol Dragon (q430)** : A, B, C et D partent et reviennent, tout est d'accord. Creux 1 129 600, 0 refus.

Quatre fautes du banc, pas du jeu :
- Ceux qui attendent n'étaient pas soignés : un Hildelt d'Ultimate a tué D. `proteger` les garde en vie.
- Étage vidé, « All target area enemies destroyed… » attend un appui. Le premier A ferme ce message, le suivant ouvre le terminal. Vérifié à deux, pour A et B.
- Un écart de drapeaux sur un monstre, même total de dégâts : quatre 6x0A dans la même seconde, croisés (doc [576](576-ultimate-a-quatre.md)). Disparu au relevé suivant.
- Un appui sur A perdu une fois, au retour de C, qui arrivait d'à côté d'un combat. Le banc réessaie et l'écrit ; pas revu à l'essai suivant.

## 5. Mesures

**Règle des quêtes** (décision de l'utilisateur, 2026-12-28) : mémoire et TA jugés avec un joueur et 3 PNJ. À quatre joueurs, la mesure est indicative.
Banc : `quete453.py --pnj 3 [--ta]`, difficulté Hard, 60 % des monstres de chaque étage vaincus.

| Quête | Creux du tas (min. 65 536) | Plus grand bloc (min. 32 768) | Refus | TA au plus (max. 0,9) |
|---|---:|---:|---:|---:|
| q421 | 680 928 | 680 928 | 0 | 0,447 |
| q430 | 395 584 | 395 488 | 0 | 0,727 |

Pendant la mesure du TA, les trois PNJ sont tenus près du joueur, aux places des joueurs 2 à 4 de la mesure à quatre ; photos à chaque relevé.
Un premier passage de q430, PNJ libres, a donné 0,772 : c'est le plus haut vu pour cette quête.

À deux, B arrivant en cours de quête (indicatif) : q430, creux 342 144 contre 349 696 avant la phase.

**Arènes à quatre joueurs**, équipe lourde, seuil 0,9 :

| Arène | Combat | Devant le terminal |
|---|---:|---:|
| Gol Dragon (q430) | 0,85 | 0,315 |
| Gal Gryphon (q435) | 0,64 | 0,465 |

Gol Dragon a peu de marge : un effet de plus dans son combat demande une nouvelle mesure.

## 6. Pas fait

- La vraie console.
- Les textes Ultimate sont vus dans q421 et q430. Les six autres quêtes ont le même traitement, vérifié par les tests seulement.
- TA des quêtes en Ultimate : mesuré en Hard seulement.
