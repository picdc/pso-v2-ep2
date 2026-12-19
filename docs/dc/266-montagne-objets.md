# 266 — Objets de la Montagne (phase 163)

_2026-12-19. Suite de `264-montagne-corrigee.md`. Image : `pso/scratch/p163/gdi/disc.gdi`, piste 3 `6ab0361f…`.
Outil : `tools/dc/zone163.py`. Code : `ext/zone163/objects163.cpp`. Essai console à faire._

## 1. Ce qui est remis

| Type GC | Nombre | Objet | Classe sur DC |
|---|---:|---|---|
| 0x0202 | 1 | porte à faisceau | nouvelle, sur `TODoorBase` |
| 0x0205 | 1 | grand bouton | nouvelle, sur `TOKey` |
| 0x0228 | 11 | piège qui se referme, retient le joueur, puis explose | nouvelle, sur `TOTrap` |
| 0x0210 | 2 | barrière infrarouge tournante | nouvelle, sur `TODecorBase` |
| 0x0167 | 2 | piège à technique (Foie), armé par la barrière | classe DC, telle quelle |
| 0x0200, 0x0203 | 19, 7 | caisses de la jungle | nouvelle, sur `TObjContainerItem` |
| 0x02B0 | 4 | nid fumant, qui empoisonne | classe DC du Temple, modèle GC |
| 0x0013 | 1 | anneau de soin | classe DC, telle quelle |
| 0x008B | 6 | ordinateurs | classe DC, telle quelle |

136 objets posés au lieu des 112 de la phase 152. Une huitième caisse 0x0203 (salle 6) n'a pas de sol sur DC : retirée.

## 2. Différences voulues avec le GameCube

- **Grand bouton.** Sur GC il pose un drapeau de quête, gardé dans la sauvegarde, pour la grande porte du Centre de
  contrôle. Cette porte n'est pas ici. Sur DC il pose un interrupteur d'étage libre (0xF1) : il s'allume, sans autre effet.
- **La porte ne dépend pas du bouton.** Elle s'ouvre quand la première vague de la salle 2 est vaincue, comme sur GC.
- **Piège caché.** Réfraction sur GC, voile translucide sur DC.
- **Barrière.** Le contact est calculé directement (segment de 36 unités, rayon 2), pour le joueur local.

## 3. Pannes trouvées en jeu, et corrigées

| Panne | Cause | Correction |
|---|---|---|
| aucun piège 0x0228 | son modèle GC n'a pas de liste de textures ; le chargeur DC saute alors les textures et se décale | liste `NJTL` construite à la conversion |
| jeu figé, mémoire écrasée | `cnk_scroll_uv_by_texture_id` (8C0344F0) attend la bande juste après la texture ; nos modèles ont une couleur entre les deux | défilement réécrit (`ext163_scroll_v`) |
| nids sans effet | `push_players` (8C129D20) compare l'étage du joueur (0x11) à la zone (0x12) | `ext163_nest_smoke`, avec l'étage du jeu |

## 4. Sons

Ajoutés à la banque 3 (0x70 à 0x74) : bris, piège, bouton, alarme, ronronnement. Banque 4 : 0x16, le nid. Fin de la
mémoire son : 0x179EE0, soit 466 912 octets sous la limite. **Les sons n'ont pas été écoutés** : l'essai est muet.

## 5. Contrôles

- `tests/test_zone163.py` : 9 tests, vraies fonctions sous `qemu-sh4`. Suite complète : 249 tests, 0 échec, 11 sautés.
- Image 161 refaite avec les outils modifiés : piste 3 `9d5ceb70…`, identique.

Flycast, écran virtuel. Le pilote déplaçait le joueur, lui rendait ses PV et mettait les ennemis à 1 PV.

| Contrôle | Résultat |
|---|---|
| porte | fermée, elle arrête le joueur des deux côtés ; ouverte après la vague, il la traverse dans les deux sens ; radar rouge puis vert |
| pièges 0x0228 | 7 à l'arrivée, 9 puis 11 avec les événements ; joueur tenu, 70 PV perdus, puis libéré |
| barrière | le contact déclenche l'alarme et les deux pièges à feu (35 PV par coup) |
| caisses | 2 caisses 0x0203 cassées, débris et butin |
| nids | empoisonnent (icône, PV en baisse) ; cassé, un nid s'affaisse et laisse son butin |
| anneau | rend les PV peu à peu |
| bouton | s'allume |
| tas libre dans la Montagne | 611 488 octets ; 611 584 après un aller-retour en ville : pas de fuite vue |
| tas des objets | 293 528 octets libres en plein combat |

## 6. Pas vu

- Console, sons, Ultimate, jeu en ligne à plusieurs, autres zones avec cette image.
- Caisse ordinaire 0x0200 : affichée, mais pas cassée pendant l'essai (le joueur frappait à côté).
- Laissés de côté : brouillard, icônes radar, capsule, rochers et herbe.
