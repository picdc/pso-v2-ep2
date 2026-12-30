# 632 — Vider le cache d'instructions selon les règles du SH-4 (phase 486)

## 1. Le défaut

- Un module (arènes de boss, Fonds marins) est copié dans le tas, puis exécuté. Le cache d'instructions est vidé entre les deux (doc 312).
- Le vidage passait par `syCacheICI_P2_` (8C378234), du SDK. Cette fonction écrit CCR dans le créneau de retard de son `rts` : elle
  revient en zone cachée (P1) tout de suite.
- Le manuel du SH-4 demande au moins huit instructions en P2 entre l'écriture de CCR et un saut vers une zone cachée.
- Sur la console, l'effet est indéterminé. Flycast ne le montre pas. Aucun gel n'a été relié à ce défaut : c'est une précaution.
- Ce n'est pas la cause du gel de la ville de l'épisode 2 (phase 484) : aucun module n'est chargé en ville.

## 2. La correction

- `ext_ici_p2` : écrit CCR.ICI, puis huit `nop`, puis `rts`. Elle est ajoutée par `tools/dc/extension.py` à côté des relais des modules.
- `ext/zone192/modules192.cpp` l'appelle par son adresse P2, à la place de celle du SDK.
- Le talon de démarrage (`tools/dc/ext_stub.s`) respectait déjà la règle.
- `syCacheICI_P2_` reste dans le jeu, non modifiée : aucun pointeur de l'exécutable d'origine ne la vise.

## 3. Contrôles

- `tests/test_cache486.py` : huit instructions au moins entre l'écriture et le retour ; le chargeur appelle la nouvelle fonction.
- `tests/test_zone192.py` : le chargeur sous qemu-sh4, avec un simple retour à la place de la fonction (pas de registre CCR sous qemu).
- En jeu, Flycast strict (caches imités), image d'essai phase 486 + phase 484 à 617c9d6 : arènes du Gal Gryphon, de Barba Ray, du Gol
  Dragon et d'Olga Flow. Le bon module est chargé, le boss ou son arène s'affiche, aucune exception. Pas de combat mené jusqu'au bout.
- Fonds marins haut (étage 10, variante 19) : `ZONE215_CODE` chargé, étage affiché, aucun accès mal aligné.
- Rien n'a été essayé sur une vraie console.
- Suite complète : 0 échec, 0 erreur.
