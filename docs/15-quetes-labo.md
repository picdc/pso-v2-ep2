# 15 — Les quêtes du Labo (épisode II) : ce qui manque

_2026-12-20. Demande de l'utilisateur : pouvoir faire les quêtes secondaires liées aux zones de l'épisode II. Étude des
18 quêtes 5-1 à 8-3, version GameCube fournie avec newserv (`system/quests/government-console-ep2/`), désassemblées par
newserv. **Rien n'a été essayé en jeu, aucune quête n'est convertie.**_

## 1. Quête par quête (état au 2026-12-20)

| Quêtes | Lieu | Monstres | Reste à faire |
|---|---|---|---|
| 5-1 à 5-4 | Temple | tous déjà dans la Ver.2 | le moins de travail |
| 6-1 à 6-4 | Vaisseau | tous déjà dans la Ver.2 | pareil |
| 7-1 à 7-4 | Jungle, Montagne, Côte, Centre de contrôle | tous réécrits, pas encore vus sur console | réunir plusieurs zones dans une quête |
| 7-5 | les mêmes, plus un boss | Gal Gryphon réécrit | pareil, avec l'arène |
| 5-5 | Temple et boss | Barba Ray réécrit (phase 173) | brancher l'arène |
| 6-5 | Vaisseau et boss | Gol Dragon réécrit (phase 174) | brancher l'arène |
| 8-1 à 8-3 | Fonds marins | six monstres et Olga Flow absents | la zone ne tient pas en mémoire ([11-etude-ram.md](11-etude-ram.md)) |

Soit 8 quêtes sans nouveau monstre, 13 avec la série 7.

## 2. Commandes de script absentes de la Ver.2

Communes aux 18 quêtes (6) : `chat_box default_camera_pos2 fleti fleti_fixed_camera initial_floor set_episode`.

| Quêtes | En plus |
|---|---|
| 5-1 à 5-3, 6-1 à 6-3, 7-1 à 7-4, 8-1 | `get_player_room` |
| 5-4, 6-4 | `get_player_room scroll_text toggle_freeze_enemies unfreeze_enemies` |
| 5-5, 6-5, 7-5 | rien |
| 8-2 | `get_player_room set_motion_blur` |
| 8-3 | `add_color_overlay olga_flow_is_dead qexit read_counter turn_off_bgm_p2 va_end write_counter` |

Noms de newserv. Le travail fait pour 5-1 sert donc à toute la série.

## 3. Autres adaptations

- **Labo** : les 18 quêtes y commencent, la Ver.2 ne l'a pas. Le plus simple : déplacer les personnages sur Pioneer 2.
- **Cartes** : le Temple et le Vaisseau de la Ver.2 viennent du mode combat. Vérifier que les salles, les portes et les
  objets correspondent à ceux des quêtes.
- **Déblocage** : il dépend de drapeaux de l'épisode II, à placer sans gêner ceux de la Ver.2.
- **En ligne** : voir [14-newserv-contenu-ajoute.md](14-newserv-contenu-ajoute.md).

## 4. Par où commencer

5-1, puis 6-1 : une seule zone de combat, aucun monstre nouveau. D'abord hors ligne. Si 5-1 va jusqu'à la récompense,
la méthode vaut pour les suivantes.
