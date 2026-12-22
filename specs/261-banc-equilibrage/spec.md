# Phase 261 — Banc GC/DC corrigé, équilibre de l'image `--equilibrage gc` en combat

Demande : coordination, doc 21 §5 (« Coordination : banc GC/DC, corrections du doc 343, pour vérifier l'équilibre »).

## Travail

1. Corrections du banc (doc 343 §4, points 1 à 4) :
   - ATP du joueur à périmètre égal : base = stats.atp + min de la table, affiché = stats.atp + max ; tables relevées
     (GC *(joueur+0x318), DC *(joueur+0x33C)).
   - Liste d'objets GC sans doublons.
   - Phase de l'attaquant à chaque coup reçu ; au moins 4 essais par côté (`--essais`, défaut 4).
   - Note du doc 342 §4.1 corrigée.
2. Banc étendu : épisode, difficulté (GC 805D1790), position de départ (vague), coups donnés (`--frappe`), stats du
   joueur forcées des deux côtés (`--joueur`), plusieurs images DC dans un même relevé (`--etiquette`).
3. Images `image260` en `ep` et en `gc` (master 7ea0828, phases 271 à 273 comprises).
4. Ultimate, même personnage (Tali, fiche GC recopiée) : Forêt 1 (épisode 1) et Montagne (épisode 2). GC, DC ep, DC gc :
   dégâts reçus et donnés, coups pour tuer, PV et stats des monstres en mémoire.

## Hors champ

- Bonus de MST des armes et techniques : Tali (RAcaseal, Handgun) n'en a pas l'usage ; les phases 271 à 273 sont dans
  l'image gc mais ne sont pas mesurées ici.
- Butin, EXP gagnée, PNJ équipiers : phases suivantes de la coordination (262 à 269).

Doc : `docs/dc/380-banc-equilibrage.md`. Tests : `tests/test_banc261.py`.
