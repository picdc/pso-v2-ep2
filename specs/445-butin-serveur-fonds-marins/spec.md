# Spec 445 — Butin tiré par le serveur : Fonds marins et Olga Flow

Doc : `docs/dc/579-butin-serveur-fonds-marins.md`. Demande du coordinateur, 2026-12-27.

## Problème

En épisode 2 libre, quand le serveur tire le butin (`$dropmode shared`, `duplicate`, `private`), rien ne tombe aux étages 10, 11 et 13.
newserv, branche `feature/dc-v25` : `v25_ep2_area_for_floor` donne 0 (« unused ») pour ces étages. Le mode par défaut (`CLIENT`) n'est pas touché.

## Travail

- Confirmer les zones par la liste des étages de newserv et par notre table du disque (`ext190_floors`).
- Corriger la table : 3 octets, sur une branche newserv locale partie de `312b02db9`. Ne pas pousser.
- Aucun changement du client ni des cartes.

## Critères

1. Étages 10, 11 et 13, à deux : du butin tombe en `shared` et en `duplicate`, avec les zones 1C, 1D et 1F.
2. Étage 7 : toujours juste (zone 19).
3. `shared` : même liste chez A, chez B et au serveur, sacs égaux. `duplicate` : un exemplaire par joueur, mêmes contenus.
4. Aucun « No Episode 2 drop area », aucun « Ignored error ».
5. Suite complète du dépôt ; `newserv_export.py --verifier`.
