# Phase 250 — Bloc des règles GC

_2026-12-21. Doc : docs/dc/370-regles-gc.md. Demande de la coordination (doc 21 §2, petites règles)._

## But

Un seul jeu d'options pour les petites règles GC des deux sessions, avant toute règle.

## Exigences

1. Un bloc à adresse fixe, un octet par règle, à 1 par défaut ; 0 à 15 pour Lieux, 16 à 31 pour Objets (32 octets).
2. Un seul module le définit (`ext/regles250/`), avec un en-tête C que les autres modules incluent.
3. Un tableau des règles dans le doc 370 : numéro, nom, session, phase, fonction Ver.2. Lignes 0 à 15 réservées.
4. Une option de construction pour désactiver une règle : `--regle-off N`, répétable.
5. Un test : chaque `regle(N)` de `ext/` a son octet et sa ligne dans le tableau.
6. Image : « contrôle : OK » ; suite sans échec. Aucune règle encore.
