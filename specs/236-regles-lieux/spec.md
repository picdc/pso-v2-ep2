# Phases 236 à 240 — Petites règles GC de Lieux

Demande : coordination, d'après le doc 21 §2 (règles lancées le 2026-12-21 avec l'accord de l'utilisateur).

- Cinq règles du doc 20 §2, octets 0 à 4 du bloc de la phase 250, à 1 par défaut.
- Une fonction du DC recompilée depuis sa preuve par règle, avec un appel à une aide qui lit `regle(N)`.
- Octet à 0 : comportement Ver.2 identique.
- Test sous qemu de chaque aide, règle active et coupée ; une ligne au doc 370 et dans TODO-essais par règle.
- Ne pas toucher aux fonctions d'Objets : la retouche du Rabarta s'ajoute à la leur dans une copie de travail.

Doc : `docs/dc/356-regles-lieux.md`.
