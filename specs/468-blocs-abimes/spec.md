# 468 — Blocs abîmés en donnée (q180) ; chiffrage de q501 et q504

Demande : règle de `quest216.decode` pour q180 (bloc jamais nommé dont les sauts visent des étiquettes absentes → donnée). Outil seul,
0 octet de jeu. Puis chiffrer q501 et q504 (q087 : phase 446) avec la règle « un joueur et des PNJ », sans toucher au jeu.

- [x] `broken_blocks` (traduction) et `jump_targets` (relecture DC).
- [x] Les 43 quêtes déjà servies identiques à l'octet ; q180 servie.
- [x] q180 réussie à un joueur.
- [x] Fichiers installés dans `scratch/p458/ns`, sauvegarde `scratch/p458/ns-bak-468`.
- [x] Chiffrage : q504 finie à l'essai (outil seul) ; q501 jouée sans l'étage d'Olga Flow.

Résultat : `docs/dc/613-blocs-abimes.md`.
