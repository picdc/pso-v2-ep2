# Phase 264 — Tables de l'image pour newserv

Plan du doc 381 §4. Doc : `docs/dc/383-newserv-export.md`.

## But

Copier, hors dépôt, les tables de butin et la table des objets d'une image V2.5 sous les noms que newserv lit.

## Critères

1. Quatre fichiers et un manifeste (sha1, entrées, piste 3, équilibrage).
2. 80 entrées pour l'ItemPT et l'ItemRT, sinon refus.
3. Refus d'un dossier dans ce dépôt ou dans decomp ; dépôt tiers seulement avec `--newserv`, sans nom suivi.
4. Test sans image ; sommes de l'ISO avec l'image si elle est là.
