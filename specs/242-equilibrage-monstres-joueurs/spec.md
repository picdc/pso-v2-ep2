# Phases 242 à 244 — Équilibrage GC des monstres et des joueurs

Demande : coordination, doc 21 §5 ; décisions de l'utilisateur au doc 357 §5.

- 242 : BattleParamEntry Ep1 (hors ligne et en ligne) du GC, par difficulté (`equilibrage.gc(d)`).
- 243 : gains par niveau et table d'attaque par classe du GC ; 244 : courbe d'EXP du GC (`equilibrage.gc_any()`).
- Tables des joueurs écrites dans l'exécutable du disque (pas de mémoire en plus).
- En ep : image identique à l'octet près. Essai Flycast en gc : un monstre Ep1 en Ultimate, un personnage existant.

Doc : `docs/dc/358-equilibrage-monstres-joueurs.md`.
