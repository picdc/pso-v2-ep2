# 470 — Essais en jeu des points « pas vus » (phase 370)

_2026-12-22. Phases essayées : [325](444-reanimation.md), [326](445-techniques-fin.md), [327](446-armes-montague.md),
[328](447-recettes-montague.md). Aucun code changé._

Image : master 49dad6c, équilibrage `gc`, « contrôle : OK ». Flycast, hors ligne. Fiches, étages et quêtes choisis en mémoire.

## 1. Résultats

| Essai | Vu | Résultat |
|---|---|---|
| Quête 21, anglais | GI GUE BAZOOKA et RAPPY'S FAN, avec la fenêtre « Got … ! » | bon |
| Quête 21, allemand | SHIELD OF DELSABER (recette réparée) et S-RED'S BLADE (030E00), « … bekommen ! » | bon |
| Sac, huit armes | nom, description et étoiles : 9 pour BOOMA'S CLAW, 10 pour les autres | bon |
| Boutique d'armes, vente | huit noms, 10 mesetas pièce | bon |
| Coûts au menu, FOnewearl, niveau 30 | 17 techniques sur 19 lues | table du doc 445 |
| Coûts au menu, FOmarl, niveau 30 | Foie 42, Grants 76, Resta 49 | table du doc 445 |
| Coûts au menu, HUmar, niveau 15 | Foie 23, Grants 60, Resta 31 | table du doc 445 |
| Reverser sur un PNJ | voir §2 | bon, avec une limite d'origine |
| RAPPY'S FAN lancé | une plume verte qui tournoie, avec ses images rémanentes ; l'éventail reste en main | bon |

- Les niveaux de techniques sont écrits dans la fiche : le HUmar a ici des techniques qu'il ne peut pas apprendre (Grants).
- Pas lus au menu : Megid et Reverser.
- Les étoiles viennent de la table du GC, copiée par l'outil.

## 2. Reverser sur un allié PNJ

Quête 21 allemande, Caves 1, alliée MOME (88 PV, 67 PT). Mort par la fonction du jeu (`player_phase_dispatch`, phase 15), PT mis à 7.

| Cas | Résultat |
|---|---|
| Image telle quelle, Reverser lancé face à elle, à 20 | 20 PT dépensés, rien ne se passe |
| `Player_revive` (8C027910) appelée sur elle | 88 PV, 67 PT |
| Deux mots de ciblage de `NpcRevive` écrits en mémoire (8C0D9EE8, 8C03B94E), vrai Reverser | relevée : 88 PV, 67 PT |

- **Le Ver.2 ne vise pas un PNJ mort** avec Reverser ou Moon Atomizer. Ce n'est pas un effet de la règle 29.
- Le correctif existe : `NpcRevive`, phase 170 (doc 290, option `ranimer`). Il n'est pas dans l'image de `zone249.py`.
- Relevé, un PNJ retrouve tout. C'est ce que dit la règle 29 : elle ne touche ni les PNJ, ni les quêtes.

## 3. Pas vu

- Reverser ou Moon Atomizer sur un vrai joueur, hors quête (moitié des PV) : il faut deux joueurs.
- Reverser lancé par un PNJ.
- Français, espagnol et japonais ; la quête 20 hors anglais. Les menus des armes hors anglais.
- La console, le jeu en ligne.
