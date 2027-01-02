# Phase 503 — Garde-fous contre les accès mal alignés

Demande de l'utilisateur : mettre en œuvre les recommandations de l'étude 648 (`docs/dc/648-recompiler-extensions.md`).
Une vraie Dreamcast se fige sur un accès de 16 ou 32 bits mal aligné ; Flycast ordinaire ne le voit pas (doc 630).

Partage : cette phase fait l'outillage. La phase 501 (Lieux) cherche et corrige les sites dans `ext/`, les données et le code du jeu.
La phase 500 (Objets) cherche un gel en quête. `ext/guichet406` n'est pas touché (phase 499 en cours).

Critères :

1. **Liaison.** Toute section de données de l'extension et des modules est alignée sur 4. L'outil refuse un symbole de données
   à une adresse non multiple de 4. `ext190_floors`, `ext278_specials` et `ext296_ancien` sont alignés dans l'image.
2. **Accesseurs.** `ext_rd16`, `ext_rd32`, `ext_wr16`, `ext_wr32` liés dans l'image, accès par octets seulement. Règle de revue
   écrite dans l'en-tête et dans le doc.
3. **Décalages.** Les décalages écrits dans les structures de `ext/` sont contrôlés par `tests/run.py`.
4. **Données.** `tools/convert/alignement.py` contrôle aussi les nœuds, modèles, sommets et polygones d'un arbre, les mouvements
   et les pointeurs d'un `.rel`. Un nœud mal aligné est une faute (il était sauté en silence). 0 faute sur le disque d'origine.
5. **Filet à l'exécution.** Prototype derrière `--filet-alignement`, absent par défaut, avec son compteur. D'abord la preuve
   d'un retour propre depuis le traitant : sous un SH-4 émulé complet, puis en jeu sur le Flycast strict. Sans preuve, arrêt.
6. Suite complète verte ; image d'essai construite, « contrôle : OK », marge de l'extension relevée.

Hors périmètre : types partagés avec la décompilation (plus tard) ; correction des sites (phase 501).
