# 337 — Phase 219 : quêtes du Labo, série 8, et bilan des dix-huit

_2026-12-21. Suite du doc 336 (phase 218). Spec : `specs/219-quetes-labo-4/`._
_Outils : `tools/dc/zone219.py` (image, reprend `zone218.py`), `tools/dc/quest216.py` (traducteur) ; tests : `tests/test_zone219.py`._

## Résultat

Les trois quêtes 8-1 à 8-3 (q436 à q438) suivent 7-5. L'image porte les dix-huit quêtes 5-1 à 8-3 ; « contrôle : OK », les
dix-huit relues conformes, les 36 récompenses relues dans l'ItemPMT. **Pas encore essayé dans Flycast.**

## Traducteur : ce qui s'ajoute

| GC | DC | Quêtes |
|---|---|---|
| `va_start`, arguments empilés, `va_call L`, `va_end` | `let` (copie de r1..rn dans des registres libres), `leti r1..rn`, `call L`, `let` (remise) | 8-3 (13) |
| `olga_flow_is_dead r` | `gget 0x57, r` (posé à la mort d'Olga, phase 193) ; le `gclear 0x56` du départ efface aussi 0x57 | 8-3 |
| `qexit` | `p_return_guild` (77) : retour à l'étage 0, le Labo | 8-3 |
| `read_counter` | `leti r, 0` ; `write_counter` retiré (pas de compteurs de quête au DC ; une case par difficulté, rien ne la lit) | 8-3 |
| `add_color_overlay`, `turn_off_bgm_p2`, `set_motion_blur` | retirés (voile noir, musique coupée juste avant `bgm 0`, flou) | 8-2, 8-3 |

La garde des drapeaux (phase 216) rend 0x57 à la fin : une victoire du jeu libre n'est pas perdue.

## Placements

| Quête | Étages DC (variante) | Notes |
|---|---|---|
| 8-1 | 10 (19), 11 (20) | l'étage 11 est un **haut** (variante 20) : règles de l'étage 10 ; aucun téléporteur (on y va par `go_floor`) |
| 8-2 | 11 (21), 12 (22) | l'étage 12 est un **bas** (variante 22) : règles de l'étage 11, ennemis remis à l'étage 12 ; 2 Deldepth retirés |
| 8-3 | 10 (20), 11 (22), 0xD (18, Olga Flow) | 4 ennemis sans sol sur la carte DC retirés (salles 70, 71 du bas) |

- Le module des Fonds marins et ses modèles suivent la variante (`ext215_area_init`), pas l'étage : 8-2 à l'étage 12 charge
  bien le bas.
- Deldepth : le module (phase 215) ne charge son modèle qu'en haut. 8-2 en met 2 à l'étage 12 (bas) : retirés, plutôt que
  63 Ko de modèle au bas.
- `TObjSeabedSuisoBrakable` (0x224, aquarium cassable, 14 en tout) : absent du DC et du jeu libre ; retiré (décor).
- Sphères 0x15 et terminaux 0x8B dont l'étiquette vient du script de zone du GC (270, 280 ; 210 à 280 en jungle) : sphères
  retirées (une étiquette vide fait boucler le fil), terminaux à 0 (inertes).
- Étage sans téléporteur (8-1 étage 11, 8-2 étage 12) : `zone190.zone_set` part d'un téléporteur ; un repère provisoire est
  posé au départ du joueur, puis retiré.
- Brouillards : 17 et 111 traduits par la règle des Fonds marins ; les autres entrées >= 64 retirées.

## Tas de la 8-2 (77 Dolmolm)

Les 77 sont sur deux étages : 36 à l'étage 11, 41 à l'étage 12 ; un seul étage est chargé à la fois. Estimation : tas libre
mesuré dans Flycast au jeu libre (doc 354, phase 234 : haut 381 632, bas 216 288, toutes familles chargées), moins les
ennemis de plus que le jeu libre (objet seul, `zone154.INSTANCE` : Dolmolm 0x424, Morfos 0x504, Zoa 1 108 ; les modèles sont
déjà comptés), moins le script de la quête (taille + 0x400, gardé toute la quête). Le `.dat` n'est plus là : il est libéré
dès les placements copiés (8C150004), au Labo.

| Quête, étage (variante) | Dolmolm (jeu libre) | Morfos (jeu libre) | Tas libre estimé |
|---|---:|---:|---:|
| 8-1, 10 (19) | 46 (36) | 0 | 334 672 |
| 8-1, 11 (20) | 6 (36) | 0 | 424 452 |
| **8-2, 11 (21)** | 36 (26) | 16 (18) | **176 380** |
| **8-2, 12 (22)** | 41 (26) | 9 (18) | **196 988** |
| 8-3, 10 (20) | 33 (36) | 0 | 357 936 |
| 8-3, 11 (22) | 28 (26) | 19 (18) | 177 908 |

Seuil de la coordination : 150 Ko (153 600). Tenu partout, de 23 Ko au plus juste (8-2, étage 11). Limites : variantes 20
et 22 estimées depuis 19 et 21 ; coût d'un Dolmolm hors modèle non mesuré (objet seul compté). Si Flycast montre moins de
150 Ko au bas de la 8-2 : proposition (non appliquée, chez Lieux) : clés de motion du Dolmolm réduites comme celles de Sinow
Zoa et Deldepth (phase 213 : −40 % des clés), ou ne pas mettre à la fois Morfos et 41 Dolmolm (retirer les Dolmolm des
vagues tardives au-delà de 30 par étage).

## Bilan des dix-huit quêtes

| Série | Quêtes | Lieux | Boss | Récompenses | Défauts d'origine réparés |
|---|---|---|---|---|---|
| 5 | 5-1 .. 5-5 | Temple (dont _02 en 5-3) | Barba Ray (5-5) | 12 (5-5) | 5-1 drapeau de fin ; 5-3 étiquette 0x8A9 |
| 6 | 6-1 .. 6-5 | Vaisseau (dont _02 en 6-3) | Gol Dragon (6-5, étage 15 -> 0x10) | 12 (6-5) | 6-4 r115 |
| 7 | 7-1 .. 7-5 | Centre, jungles, Montagne, Côte | Gal Gryphon (7-5) | 12 (7-5), 5 armes converties | 7-2 étiquette 0x14 |
| 8 | 8-1 .. 8-3 | Fonds marins haut et bas | Olga Flow (8-3) | aucune | — |

Menu : dix-huit entrées après la Tour (rangs 19 à 36 ; 47 entrées sur 64), en chaîne 0x213 + 2k (5-1 toujours ; 8-3 demande
0x233, pose 0x235). Tout au même outil : `zone219.py` -> `zone218.py` -> `zone217.py` -> `zone234.py` (Lieux) -> `zone216.py`.

Ce qui reste, sur les dix-huit :

- Rien d'essayé dans Flycast au-delà de 5-1 (menu, question) et du menu en chaîne.
- Texte défilant des épreuves chronométrées (5-4, 6-4) ; gel des ennemis ; voile noir de la 8-3.
- Capsule du Labo vue comme un terminal ; son activation par interrupteur perdue.
- Ennemis ou objets sans sol sur les cartes DC, retirés (8-3 : 4 ennemis ; quelques objets ailleurs).
- `.dat` de 7-5 : 91 816 octets, plus que tout `.dat` du disque (65 576) ; lu par `syMalloc` au départ, au Labo.
- 8-3 finit par `p_return_guild` : la quête reste ouverte au Labo (le GC la ferme par `qexit`).

## Place

Extension : marge 193 856 ; 256 mots du talon (limite levée par la 234, rien de plus). `/PSO/EP2` : 309/384. Piste 3 :
sha1 `61590505c6ccd778d793f25dc607195e0b2a4c8f`. `.dat` de 41 400 (8-1) à 50 492 octets (8-3).

## Essai Flycast (à faire) : 8-2

Normal, octets à partir de 8C4EC1E0. Ouvrir 8-2 : poser 0x231 (fin de 8-1) : 8C4EC226 |= 0x40.

1. Labo : « 8-2:Desire's End ». Fonds marins bas (étage 11), puis l'étage 12 (bas, `_01`) par le script.
2. Tas libre à l'arrivée de chaque étage (même mesure que doc 354) : au moins 150 Ko attendus (estimés 176 et 197 Ko).
3. Les salles à Dolmolm et Morfos : vagues, combats ; pas de Deldepth à l'étage 12.
4. Fin au Labo : 0x233 posé (8C4EC226 |= 0x10).

## Essai dans Flycast : tas de la 8-2 (2026-12-21)

Image `zone219.py` (piste 3 sha1 `61590505c6ccd778d793f25dc607195e0b2a4c8f`), difficulté Normale, drapeau 0x231 posé en RAM.

- La 8-2 « Desire's End » est dans le menu après la 5-1 ; elle est prise et démarre au Labo (`is_in_quest` = 1).
- Le banc ne marche pas du Labo au téléporteur. Il change d'étage comme un téléporteur : il écrit l'étage et la carte dans
  `area_dispatch` (8C4809C0 + 0xC et + 0x18), puis pose la demande 8C42D640 (`request_floor_change`). La quête reste en cours.
- Puis le banc passe par les déclencheurs d'ennemis (objets 0x08 du `.dat` de la quête, en coordonnées du monde) et tue les vagues.

| Étage | Tas libre à l'arrivée | Plus bas vu | Ennemis vus en même temps |
|---|---|---|---|
| 11 (Fonds marins haut, carte 21) | 190 976 | 185 984 | 11 (Dolmolm, Morfos, Sinow Zoa, Recobox) |
| 12 (Fonds marins bas, carte 22) | 275 936 | 273 504 | 4 (Dolmolm, Morfos, Sinow Zoa) |

Tout reste au-dessus du seuil de 150 Ko. Un ennemi vivant coûte peu à ce tas (environ 300 octets chacun).
L'estimation de la phase 219 (176 et 197 Ko) était prudente.

Pas vu : toutes les vagues. Au 11, le banc est allé jusqu'au déclencheur 13 sur 58 ; au 12, jusqu'au 2 sur 18.
