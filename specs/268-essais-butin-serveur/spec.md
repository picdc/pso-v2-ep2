# Phase 268 — Essais : objets portés et butin serveur en ligne

Doc : `docs/dc/387-essais-butin-serveur.md`. Plan du doc 381 §4. Essai : `tests/jeu/butin_serveur.py`.

## Cadre

Flycast isolé (`unshare -rn`, console inventée, écrans :151 à :153), newserv local des phases 263 à 266 dans le même
espace réseau, tables de l'image (doc 383). Image gc de master 4916acb. Cœurs 4 à 7.

## Critères

1. Partie V2.5 Ep1 : Grinder sur arme ajoutée, Easter Egg, mag porté, disque 20, achat d'arme ajoutée : pas de
   déconnexion, aucune « Error processing client command ».
2. Témoin (newserv d'avant 263) : chaque cas déconnecte.
3. Partie Ep2 : notification d'un rare porté ; mode serveur : une zone (ennemi, caisse, « déjà tiré »), un boss.
