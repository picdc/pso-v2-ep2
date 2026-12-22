# 424 — Règles 3, 5 et 6 en jeu, et table de sauts ajoutée (phase 304)

_2026-12-22. Suite des docs 421, 423 et 432. Outils : `tests/jeu/essais304.py`, `tests/jeu/cadence300.py`. Tests : `tests/test_extension304.py`,
`tests/test_regles236.py`. Brouillon : `../scratch/p304/`._

## En bref

- **Règle 3 (Anti) : défaut corrigé.** Anti 2 lancé par la palette soigne maintenant le groupe.
- **Règles 5 et 6 : aucun défaut** au coup fort, sur un PNJ allié, en ligne et avec les règles de bataille.
- `extension.py` : une table de sauts ajoutée par une modification vise maintenant la copie.
- Carte en grand au Labo : interdite aussi sur GC (note au doc 414).

## 1. Table de sauts ajoutée (`extension.py`)

Signalé par Objets. Si une modification ajoute un `switch` à une fonction de preuve qui n'avait pas de table de sauts, la table
visait la fonction d'origine : le premier saut quittait la copie, sans alerte. Cause : l'outil reconnaissait la fonction par les relocations de la base, où elle
n'apparaît pas. Il la reconnaît maintenant aussi par son nom.

C'est une correction, pas un arrêt : un `case` ajouté marche. Le test échoue sans elle.

## 2. Règle 3 : le second seuil d'Anti

- DC : `tech_get_level_params` (8C0ADF80, cas 16) donne une portée et un nombre de cibles nuls jusqu'au niveau 2. Le verrouillage
  (`LockOn_configure_entry_for_action`, 8C0D98CC) les recopie : la liste de cibles du lancer est vide.
- GC : même fonction (8022D45C, cas 0x10). Cibles nulles au **niveau 1 seulement** ; portée 60 à tous les niveaux (table 804CC5BC). Lu dans
  le code et dans `PsoV3.dol` ; vu dans Dolphin en phase 306 (doc 426 §3).
- Correction : 8C0D98CC est recompilée de sa preuve ; `ext239_params` ajuste portée et cibles d'Anti si la règle 3 est active.
- **Choix à connaître** : la portée est d'au moins 60 dès le niveau 2. Les niveaux 3 et 4 du DC (15 et 30) et le niveau 5 (45) montent donc aussi à
  60, la valeur du GC ; sinon Anti 2 porterait plus loin qu'Anti 3. Au-delà, la portée du DC, plus grande (jusqu'à 420), est gardée.

FOmarl niveau 100, en ligne (newserv local), vrai PNJ, les deux empoisonnés, Anti lancé par la palette :

| Anti | Règle 3 | Distance | Cibles | PNJ guéri |
|---|---|---:|---:|---|
| 2 | active | 12 et 40 | 1 | oui |
| 2 | coupée | 12 | 0 | non |
| 1 | active | 12 | 0 | non |
| 3 | active | 41 | 1 | oui |
| 3 | coupée | 26 | 0 | non |
| 3 | coupée | 12 | 1 | oui |

## 3. Coup fort (chute)

Vrais coups de Booma, Forêt 1 Ultimate, PV du joueur à 600 pour que chaque coup dépasse le quart des PV max.

| Relevé | Coups | Recul | Durée de la chute | Invincibilité à l'entrée, à la sortie |
|---|---:|---:|---:|---:|
| GC | 4 | 10,0 | 88 à 89 pas | 299, 58 à 59 |
| DC, règle 5 active | 8 | 9,7 à 10,2 | 88 pas | 299, 59 |
| DC, règle 5 coupée | 9 | 0,0 | 88 pas | 299, 59 |

## 4. PNJ allié et bataille (règle 6)

Compteur posé par un coup léger (lu un pas après, donc un de moins), pour les difficultés Normal, Hard, Very Hard, Ultimate :

| Cas | Joueur | PNJ allié |
|---|---|---|
| Hors ligne, règle active | 59, 59, 59, 59 | 119, 149, 179, 209 |
| Hors ligne, règle coupée | 59, 59, 59, 29 | 59, 59, 59, 29 |
| En ligne, règle active | 59, 59, 59, 29 | 59, 59, 59, 29 |
| Bataille, Normal et Ultimate | 29, 29 | 29, 29 |

- Vrais coups de Booma sur le PNJ, Ultimate, 1 500 pas : **5 coups avec la règle (209 posé), 14 sans (29 posé)**. Le PNJ est ramené près du monstre toutes les 60 pas.
- PNJ : type 3, le PNJ du meneur local. Chez les autres clients il est de type 2 (joueur distant), sur DC comme sur GC.
- Bataille : règles actives écrites en mémoire (8C42D95C), `is_battle_mode` rend 1. Pas une vraie partie de bataille.
- Dans ce tableau, le coup est donné par l'appel que fait le jeu (`player_phase_dispatch`), et la difficulté est écrite en mémoire.

## 5. En ligne : le recul vu par l'autre client (règle 5)

Deux Flycast, newserv local, Forêt 1. Le joueur de l'hôte est touché ; sa position est lue chez les deux.

| Règle 5 | Coup | Recul chez l'hôte | Chez l'invité, pendant le coup | Chez l'invité, à la fin | Écart final |
|---|---|---:|---:|---:|---:|
| des deux côtés | léger | 9,9 | 9,8 | 9,9 | 0,0 |
| des deux côtés | fort | 10,0 | 10,0 | 10,0 | 0,0 |
| hôte seulement | léger | 9,9 | 0,0 | 9,9 | 0,0 |
| hôte seulement | fort | 10,0 | 0,0 | 10,0 | 0,0 |
| aucun | léger, fort | 0,0 | 0,0 | 0,0 | 0,0 |

**Un client sans la règle reste d'accord** : il voit le joueur sur place pendant le coup, puis à la bonne place après.

## 6. Mots et taille

Extension : +1 600 octets (charge 345 760 → 347 360). Mots du jeu : un détour de plus, en 8C0D98CC.

## 7. Reste

Coup fort dos à un mur ; vraie partie de bataille. Liste : `docs/TODO-essais.md`.
