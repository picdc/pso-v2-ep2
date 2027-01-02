# 651 — Musique de zone dans les quêtes de l'épisode 2 (phase 505)

_2027-01-02. Spec : `specs/505-musique-des-quetes/spec.md`. Constat d'origine : doc 646 §4. Code : `ext/zone190/zone190.cpp`,
`ext/zone199/zone199.cpp`. Banc : `tests/jeu/musique505.py`. Brouillon : `../scratch/p505/`._

## En bref

- **Cause** : nos zones de l'épisode 2 ne lançaient leur musique qu'en jeu libre. On avait supposé qu'en quête, le script s'en charge.
- **C'est faux.** Au GC, comme dans l'épisode 1 du DC, c'est l'arrivée dans la zone qui lance la musique, quête ou pas.
- **Recensement** : 41 quêtes servies vont dans une zone de l'épisode 2, sur 113 étages hors arènes. Sur 108, rien n'était lancé au départ.
- **Corrigé** côté client. Aucun script de quête ne change. Coût : **64 octets**.
- **Il reste trois écarts avec le GC**, non corrigés, à trancher (§5).

## 1. Ce que fait le GC

Lu dans le code du GC (init de zone, `dc_snd_set_bgm_archive`) :

| Zone GC | Musique lancée à l'arrivée |
|---|---|
| Temple Alpha, Beta | archive `slbgm_ruin` |
| Vaisseau Alpha, Beta | archive `slbgm_space` |
| Jungle, Montagne, Côte, Côte de nuit, Centre de contrôle, Tour | archive `slbgm_jungle` |
| Fonds marins haut, bas | archive `slbgm_seabed` |
| Gal Gryphon, Barba Ray, Gol Dragon | leur morceau |
| Olga Flow | celui de sa scène |

- Aucune de ces fonctions ne regarde si une quête est en cours. Le Temple et le Vaisseau ont une condition de plus, sur une variable
  globale dont le sens n'est pas établi ; ce n'est pas une quête.
- Un script change la musique par `create_bgmctrl` (ED), `enable_bgmctrl` (EB) et `playbgm_epi` (92) : le contrôleur de quête lance
  son morceau après l'arrivée, par-dessus celui de la zone. Le DC a le même contrôleur.
- `bgm` (55) n'est pas une musique de fond : c'est un court morceau sur le flux des effets.

## 2. Recensement

Les quêtes de l'épisode 2 du disque (q201, q216, q222, q239, q494, 5-1 à 8-3) font toutes partie des 61 servies, avec le même script.
Lecture des scripts servis (étages, zones) et des scripts GC d'origine (opcodes de musique).

| Quêtes | Étages (hors arènes) | Script | Avant |
|---|---|---|---|
| 5-1 à 5-5 (q421 à q425) | Temple | aucune musique | muets |
| 6-1 à 6-5 (q426 à q430) | Vaisseau | aucune | muets |
| 7-1 à 7-5 (q431 à q435) | Jungle, Montagne, Côte, Centre | aucune | muets |
| 8-1 à 8-3 (q436 à q438) | Fonds marins | aucune | muets |
| q0, q87, q211, q219, q229, q235, q236, q497 à q500, q501, q502 | toutes | aucune de zone (q0 : `enable` sans contrôleur, sans effet) | muets |
| q201, q203, q216, q222, q230 | Côte de nuit, Vaisseau, Temple… | à certaines scènes | muets à l'arrivée |
| q207 (étages 6 à 9), q239 (5 à 8) | Jungle | morceaux 14, 15, 17, absents du DC | muets |
| q232, q239, q494 (16 et 17), q504 | Côte de nuit, Tour, Fonds marins | morceaux 2 à 12 | musique du script |

- 20 quêtes servies n'ont pas d'étage de l'épisode 2 hors du Labo : rien ne change pour elles.
- Les 14 arènes des quêtes avaient déjà leur musique.
- Le classement vient de la lecture des scripts. Seuls les étages du §4 ont été écoutés.

## 3. Correction

- `ext190_area_init` et `ext199_area_init` lancent la musique à chaque arrivée. Seuls les drapeaux « atteint » restent au jeu libre.
- Piège évité : les cartes `_02` du Temple et du Vaisseau (variantes 23 à 26, quêtes 5-3, 6-3, q230, q501) ne servent qu'en quête.
  L'ancienne règle leur aurait donné la musique de la Jungle.
- En quittant la zone, la musique s'arrête, y compris celle d'un script. Le GC et l'épisode 1 font pareil.

**Place**

| | |
|---|---|
| Extension | `ext190_area_init` 180 → 240 octets ; 64 octets avec l'alignement ; **marge 15 072** sur 523 264 |
| Tas | les flux ADX ont leurs tampons réservés au démarrage (`snd_adxt_init`) : rien de plus à l'arrivée ; relevés au §4 |
| RAM son | mêmes 5 anneaux, dès 0x1EBEC0 ; toutes nos banques finissent dessous (la plus haute, Olga Flow, à 0x1EAEC0) |
| Disque | rien : les quatre morceaux y sont déjà |

## 4. Essais

Flycast **strict**, en ligne, son mesuré à la sortie (bruitages coupés). Au-dessus de 100 : un morceau s'entend.

| Partie | Étage : morceau (niveau maximal) | Retour en ville | Fautes |
|---|---|---|---:|
| q9421, **image d'avant** | 1 : **rien** (2) | `city.adx` (5438) | 0 |
| q9421 | 1 : `r_n.adx` (3379) | `city.adx` (5231) | 0 |
| q9423 | 1 : `r_n.adx` (3398) ; 2 : `r_n.adx` (3551) | `city.adx` (5461) | 0 |
| q9430 | 3 : `s_n.adx` (7365) ; 4 : `s_n.adx` (6870) ; 16 : `dragon2.adx` (7156) | `city.adx` (5491) | 0 |
| q9436 | 10 : `w_n.adx` (5403) ; 11 : `w_n.adx` (5360) | `city.adx` (5556) | 0 |
| q9494 | 2 : `r_n.adx` (3368) ; 3 : `s_n.adx` (7378) ; 5 : `jungle.adx` (3981) ; 10 : `w_n.adx` (5225) ; 16 : `ED_PIANO.adx` (1737) ; 17 : `epi2.adx` (4924) | `city.adx` (5269) | 0 |
| q9239 | 16 : `ED_PIANO.adx` (1686) | `city.adx` (5466) | 0 |
| jeu libre, épisode 2 | 1 : `r_n.adx` (3482) ; 3 : `s_n.adx` (7355) ; 5 : `jungle.adx` (4047) ; 10 : `w_n.adx` (5277) | `city.adx` (5367) | 0 |
| jeu libre, épisode 1 | 1 : `slbgm_forest.afs` (4477) ; 3 : `slbgm_cave.afs` (3107) ; 6 : `slbgm_machine.afs` (4176) | `city.adx` (5419) | 0 |
| q9183, épisode 1 | 6 : `slbgm_machine.afs` (4081) ; 7 : `slbgm_machine.afs` (4069) | `city.adx` (5558) | 0 |

- Chaque mesure dure 7 s de jeu. Les monstres n'ont pas été combattus.
- **Mémoire** (q9494, un joueur, même parcours, avant puis après) : creux de 637 088 et 637 088 octets à l'étage 2 ; 140 032 et 140 000 à
  l'étage 10, le plus chargé des deux. 0 refus. La règle (65 536 ; plus grand bloc 32 768) tient.
- L'image d'avant est i11.

Non vérifié : une vraie console ; les étages des autres quêtes ; plusieurs joueurs (la musique est propre à chaque console).

## 5. Écarts qui restent avec le GC

Aucun n'est corrigé ici : le premier change aussi le jeu libre, les deux autres demandent des fichiers ou des scripts neufs.

1. **La Jungle joue un autre morceau que le GC, en jeu libre aussi** (depuis la phase 152). Nous jouons `jungle.adx`. L'archive
   `slbgm_jungle` du GC contient le morceau de `J_N.adx` : deux extraits sur trois s'y retrouvent (corrélation 0,98 et 1,00), aucun dans `jungle.adx` (0,17 au plus).
   Temple, Vaisseau et Fonds marins ont le bon. Remplacer le fichier coûterait environ 0,1 Mo de disque, aucun octet de code.
   Par ailleurs, nos morceaux ne passent pas à la version de combat : il faudrait les archives `slbgm` du GC.
2. **Morceaux de script absents du DC** : sa table s'arrête au 12. Les 13 à 17 du GC (`ENDING_LOOP`, `DREAMS_KIDS`, `ESCAPE`, `LIVE`, `MILES`)
   ne jouent pas : q207, q216, q222, q230, q239, q494, et q127 (épisode 1). La musique de la zone continue à leur place. Le 12 est `jungle.adx`
   chez nous, `chu_f.adx` au GC (q504, q494, q127) ; le 7 est `r_n.adx`, `mambo.adx` au GC (q127).
3. **Silence voulu dans des scènes** : au GC, F8F0 met la musique en pause et F8F1 la reprend (q201, q203, q222, q230, q438, q494). Nos
   scripts les retirent ; c'était sans effet tant que la zone était muette. Maintenant, la musique de la zone continue pendant ces scènes.
   Il faudrait un opcode de plus et refaire ces six scripts.
