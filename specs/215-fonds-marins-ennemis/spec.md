# Phase 215 — Sinow Zoa / Zele et Deldepth dans les Fonds marins

_2026-12-21. Doc : docs/dc/333-fonds-marins-ennemis.md. Suite des phases 199 (Fonds marins), 213 (Sinow Zoa) et 214 (Deldepth)._

## But

Mettre en jeu, aux étages 10 et 11 du jeu libre de l'épisode 2, les deux familles réécrites aux phases 213 et 214, à leurs
places GC. Leur code ne doit occuper l'extension que s'il n'y a pas d'autre moyen.

## Exigences

1. `tools/dc/zone215.py` reprend `zone230.py` (Dolmolm) sans le modifier : 0xDB et 0xE0 passent de `LATER` à `LIVE`.
   Une seule chaîne d'init : `ext215_area_init` enrobe `ext230_area_init` (même chose pour la libération).
2. Code des deux familles chargé à la demande (module de la phase 192), seulement aux Fonds marins.
3. 0xE0 : l'Epsilon dans la Tour, Sinow Zoa aux Fonds marins. Un aiguillage choisit par la variante courante. Les fiches des
   Fonds marins réservent 0 enfant ; l'Epsilon de la Tour en garde 4.
4. Modèles chargés seulement aux Fonds marins ; ni l'Epsilon aux Fonds marins, ni Zoa dans la Tour.
5. Sons : `SE_TOWER.MLT` (celle des Fonds marins), selon le partage de la coordination : Sinow Zoa en banque 3, 0x50..0x56
   (entrées muettes) ; Deldepth en banque 4, à la suite. Tour et Dolmolm relus identiques ; RAM son sous `AICA_LIMIT`.
   `SE_BASE` des deux classes en accord avec ces places.
6. Image complète : « contrôle : OK » ; marge d'extension, `/PSO/EP2` (384 au plus), coût en tas (230 Ko au plus pour les deux).
7. Tests : `tests/test_zone215.py` (outil, aiguillage sous qemu ; données GC sautées sans disque).

## Hors de cette phase

Morfos, Recon (Lieux). Les quêtes aux Fonds marins. L'essai dans Flycast (fait par l'utilisateur).
