# 359 — Côte de nuit et Montagne `_02` : étude (phase 245)

_2026-12-21. Étude seule : ni code ni patch. Doc 21 §6 (sujets reportés, demande de l'utilisateur). Scripts (comptes
seulement, hors dépôt) : `../scratch/p245/cartes.py` (quêtes du Labo), `autres.py` (toutes les quêtes GC de newserv)._

## 1. En bref

- **Aucun contenu de nos sources ne les utilise.** Ni le jeu libre du GC (aucun placement), ni les 18 quêtes du Labo.
- La Côte de nuit sert à 7 quêtes en ligne de newserv (5 d'événement, 2 de VR). La Montagne `_02` sert au stage 3 du mode
  défi de l'épisode II, qui n'est pas porté.
- La Côte de nuit coûte peu : c'est la Côte, avec un autre ciel. La Montagne `_02` est une carte de plus à convertir.
- **Proposition** : ne rien faire tant qu'aucune quête ne les demande. Sinon, il faut l'accord de l'utilisateur pour une
  nouvelle source de quêtes (§5).

## 2. Qui les demande

`map_designate_ex` (zone GC, variante) relevé dans le code des quêtes (motif : cinq `leti` puis `F8 0D`).

| Carte | Zone GC | Quêtes du Labo (421 à 438) | Autres quêtes GC de newserv |
|---|---|---|---|
| Côte de nuit | 0x22, variante 0 | aucune | 7, toutes à l'étage 16 : `events` q201 Dream Messenger, q216 Singing by the beach, q229 Resting at the Beach, q232 Festivity On The Beach, q239 Beach Laughter ; `vr` q222 Seat of the Heart, q494 MAXIMUM ATTACK 2 Ver2 |
| Montagne `_02` | 0x1A, variante 2 | aucune | 2 : `challenge-ep2` d88203 et `challenge-solo-ep2` d8823 (Stage 3) |

Jeu libre du GC : `gsl_set_enemy.gsl` et `gsl_set_object.gsl` n'ont de placements ni pour `jungle06` ni pour `jungle04_02`
(seulement `jungle04_00` et `_01`). Le GC ne les montre donc qu'en quête, comme le Temple et le Vaisseau `_02` (doc 353).

## 3. Les fichiers

**Côte de nuit = Côte** (sommes de `analysis/gc-files.tsv`) :

| Fichier | Côte (`jungle05_00`) | Côte de nuit (`jungle06_00`) |
|---|---|---|
| `n.rel` (rendu), `c.rel` (collisions), `r.rel` (radar), `b.bin`, `bm.bin`, `i.bin` | | **identiques** |
| `map_jungle05.GVM` / `map_jungle06.GVM` (textures, 1,35 Mo) | | **identiques** |
| Ciel `s.GVM`, `s.gj`, `s.njm` | 132 144, 9 832, 464 octets | 76 656, 9 008, 432 : **autres** |
| `nm.rel` (variante multijoueur, ignorée) | 804 736 | absent |
| `map_*d.dat` | 13 124 | 10 472 : autre |
| Objets et ennemis `gsl_jungle0N.gsl` | 2 244 608 | 1 579 008 : autre |

Restent à porter : le ciel, la lumière et le brouillard de la zone 0x22 (`lightentry`, `FogEntry`), l'archive d'objets.
Mémoire (doc 11) : 3,23 Mo, sous la Côte (3,78).

**Montagne `_02`** : géométrie propre (`n.rel` 1 109 856, `nm.rel` 650 272, `c.rel` 96 288, `r.rel` 16 544, ciel). Même chaîne
que `_00` et `_01` (phases 166 et 267), avec la même archive d'objets.

## 4. Le numéro d'étage

Le doc 310 disait : « la Côte de nuit devra prendre un autre numéro », car le Gol Dragon a pris l'étage 0x10 en jeu libre.
Ce n'est vrai que pour le **jeu libre**. En quête, la carte d'un étage est désignée par la quête (`map_designate_ex`). Sur
DC, elle devient la zone 18 avec une variante (table `GC_AREAS` de `quest216`, variantes 0 à 26). La Côte de nuit serait
la variante 27, et la Montagne `_02` la 28. Aucun étage n'est pris. Le jeu libre n'en a pas besoin, puisque le GC n'y a
pas de placements.

## 5. Ce qu'il faudrait pour les jouer

| Voie | Travail | Accord |
|---|---|---|
| Quêtes d'événement et de VR (Côte de nuit) | traducteur : ces quêtes emploient des opcodes que le Labo n'a pas (ex. 0xF810) ; quêtes en ligne, à rendre jouables seul comme le Labo | **nouvelle source** : l'accord du 2026-12-21 ne vise que `government-console-ep2` |
| Mode défi de l'épisode II (Montagne `_02`) | grand chantier : le mode défi Ep2 n'est pas porté | idem, et c'est un nouveau chantier |
| Placements inventés | non : ce serait du contenu qui n'existe pas sur GC | — |

## 6. Coût, si une quête les demande

| Partie | Côte de nuit | Montagne `_02` |
|---|---|---|
| Carte | aucune conversion : celle de la Côte (`jungle05_00`) | une carte : rendu, collisions, radar |
| Ciel, lumière, brouillard | ciel converti (GVM → PVM, GJ → NJ) ; entrées 0x22 | ciel ; entrées de la Montagne |
| Init de zone | variante 27, objets de `gsl_jungle06` (comme 279 pour la Côte) | variante 28, comme `_00` |
| Disque | ciel et archive : ≈ 1,7 Mo | ≈ 2 Mo |
| Taille | **P** | **M** |

## 7. Proposition

1. Ne rien porter maintenant : sans quête, ces deux cartes ne seraient jamais vues.
2. **Question pour l'utilisateur** : veut-il les quêtes d'événement et de VR de newserv (Côte de nuit) comme nouvelle source ?
   Si oui, une phase de traducteur d'abord, puis la carte (P).
3. La Montagne `_02` attend le mode défi de l'épisode II, s'il est un jour demandé.
