# 614 — Défauts des quêtes GC déjà servies (phase 447)

_2026-12-28. Outils seuls, 0 octet de code du jeu. Suite des docs [596](596-quetes-d.md) et [612](612-opcodes-gc.md)._

## 1. Joueur local et particules

Avant, ces quêtes figeaient le joueur local à 0 : à plusieurs, la console B prenait la place de départ de A. Le numéro est maintenant lu
à l'exécution.

- `quest216.LIVE_ONLY` : seules les règles du joueur local s'ajoutent. La quête garde ses propres sauvegardes de registres.
- `quest216.FPARTICLE` : particules gardées, par l’opcode F8F1 (phase 446).
- `quest452.exit_from_image` : pour une quête déjà dans l'image, la chaîne doit d'abord refaire le script de l'image à l'octet,
  affiches du Labo comprises. Sinon, refus.

Fichiers servis changés (sur 53 quêtes, 0 erreur) :

| Fichier | Quêtes | Pourquoi |
|---|---|---|
| `.bind` (script) | q082, q124, q141, q182, q184, q186, q201, q210, q216, q219, q220, q222, q237, q239, q295, q421 à q438, q494 | joueur local, particules |
| `.datd` (placements) | q211, q235 | monstres retrouvés (§2) |

**Attention** : q219, q222, q237, q239 et q494 se servent de F8F1. Elles demandent l'image de la phase 446. Les autres n'utilisent que
des opcodes déjà présents.

## 2. Monstres retirés à tort

`enemy154b.settle` retirait un monstre s'il ne trouvait pas de sol **sous** lui. Deux cas étaient faux :

- monstre écrit un peu sous le sol : le sol est cherché jusqu'à 15 unités au-dessus, le monstre est posé dessus ;
- Gi Gue (0xDA) qui arrive du ciel (paramètre 1 ≥ 1) : il n'a pas besoin de sol, il est gardé.

| Quête | Étage | Retrouvés | Fichier |
|---|---|---|---|
| q211 | 6, salle 15, vagues 3 et 4 | 2 Gi Gue | servi |
| q494 | 6 | 2 | disque, `VR494_J.DAT`, +144 octets |
| q438 | 11 | 4 | disque, `LABO438_J.DAT`, +288 octets |
| q235 | 10, salle 70 | 1 Morfos, écrit 6 sous le sol | servi |

Le nouveau chemin ne sert que là où l'outil refusait avant. Placements du jeu libre : identiques à l'octet (images i446f et i447a comparées).

**q235, étage 10, salle 71** : huit fiches ne sortent jamais. Le `.dat` du GC n'a aucun évènement pour les vagues 3 et 4 de cette salle :
l'évènement 7112 nomme la salle 70. Le GC fait donc pareil ; rien n'est changé.
