# 360 — Curseur de visée et carte en grand au style GC : étude (phase 246)

_2026-12-21. Étude seule : ni code ni patch. Doc 21 §6 ; reste de Z7 (doc 284 : « restent au style DC : curseur de visée,
cadre de la carte en grand »). Le radar vide des zones Ep2 est déjà corrigé (phase 169, Z6b)._

## 1. En bref

- **Curseur de visée** : sur GC, trois modèles de `bm_ply_lock_on_cursor.bml`. Sur DC, un seul modèle, dans
  l'exécutable. Même façon de dessiner, avec une couleur par entrée de palette. On peut porter les modèles ; les
  couleurs restent celles du DC (§2.3).
- **Carte en grand** : même fenêtre des deux côtés (`TWindowSubAreaMapDisp`), même carte (`rader_map_draw_full_map`).
  Ce qui diffère : le cadre, l'aide du zoom et la boussole (doc 361, photos). Les quatre flèches existent des deux côtés
  (planche GC `f256_hyouji`, déjà convertie en phase 171).
- Coût de rendu : négligeable dans les deux cas (quelques polygones, quatre quads).
- Taille : curseur P à M, carte P. Premier pas proposé : des photos GC et DC côte à côte, pour voir l'écart avant de coder.

## 2. Curseur de visée

### 2.1 GC

| Quoi | GC | DC |
|---|---|---|
| Modèles | `bm_ply_lock_on_cursor.bml` (2 688 octets) : `obj_f_maincarsol.nj` (212 octets décompressés), `obj_f_zakocarsol.nj` (348), `obj_f_blackcarsol.nj` (324, avec sa liste de textures) ; chargés par 8013DEB4 (TBinModel, 0x440 octets) | un modèle Ninja chunk dans l'exécutable, 8C2EE3B4, pour tout |
| Cible verrouillée | `TLockOnCursor` : rendu 8013DB98, marque 8013DA5C | 8C0D9608 `LockOn_draw_action_marker` |
| Curseur principal | `TMainCursor` : rendu (vtable, 8013xxxx), 8013B7E8 | 8C0DAE20 `TMainCursor_draw_target_marker` (3 appels) |
| Dessin | point décalé vers la caméra, rotation de caméra, matériau constant, modèle | idem (`vec3_offset_toward_camera`, `njRotateY`, `njSetConstantMaterial`, `njCnkSimpleDrawObject`) |
| Couleur | 804A75E4 + 0x10 × entrée de palette | 8C312DA4 + 0x10 × entrée |

### 2.2 Couleurs (ARGB)

| Entrée | 0, 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| GC | vert (0, 0,78, 0) | gris 0,7 | rouge | vert sombre (0, 0,39, 0) | noir |
| DC | rouge | blanc | bleu | rouge sombre (0,4, 0,1, 0,1) | — |

### 2.3 Ce qui se transpose

- **Les modèles** : oui. Conversion NJ GC → DC déjà écrite (`tools/convert/nj.py`, phases 145 et suivantes). Le modèle
  « zako » (petits ennemis) et le noir n'ont pas d'équivalent DC : il faut trouver quand le GC choisit chacun (lecture de
  8013B7E8 et 8013E198, à faire en phase).
- **Les couleurs : non.** Elles suivent les boutons de la palette d'actions. Le doc 284 §3 a gardé les couleurs des
  boutons du DC (X jaune, A rouge, B bleu), sinon elles désigneraient d'autres boutons de la manette DC. Le curseur doit
  rester accordé à la palette.

## 3. Carte en grand

### 3.1 GC

`TWindowSubAreaMapDisp` (rendu 802713CC) : cadre de fenêtre (`TWindowBase_draw_frame`), carte, puis, quand la carte est
ouverte :
- textes « L:Zoom in » et « R:Zoom out » en (+487, +41) et (+487, +97) (802712B4, textes 0x11B et 0x11C) ;
- quatre quads de la planche `f256_hyouji` (80271090), avec fondu à l'ouverture. Ce sont les quatre flèches de défilement,
  présentes aussi sur DC (correction après les photos du doc 361) :

| Flèche | Écran (x, y) | Planche (u, v) |
|---|---|---|
| flèche gauche | 16..28, 346..360 | 0,871..0,918, 0,164..0,219 |
| flèche droite | 484..496, 346..360 | 0,930..0,977, 0,164..0,219 |
| flèche haut | 249..263, 272..284 | 0,938..0,992, 0..0,047 |
| flèche bas | 249..263, 420..432 | 0,938..0,992, 0,109..0,156 |

Sur DC, la même fenêtre a les mêmes fonctions (8C1D8138 aide du zoom, 8C1D8200 dessin des quads) avec les planches DC.

### 3.2 Ce qui se transpose

- Les quatre icônes et leur place : oui. La planche GC `f256_hyouji` est déjà convertie pour la phase 171 (onze textures
  VQ et `b256_mainmenu`). Il reste à vérifier que les icônes L, R et les flèches y sont (§1, photos).
- Le cadre : il vient de `TWindowBase_draw_frame`, commun à toutes les fenêtres. Le changer touche toutes les fenêtres,
  pas seulement la carte. À voir sur photo : la phase 171 a gardé les cadres DC pour les menus.

## 4. Coût

| Partie | Code | Données | Mémoire | Rendu |
|---|---|---|---|---|
| Modèles du curseur | remplacer le pointeur 8C2EE3B4 aux deux endroits ; choisir le modèle comme le GC | trois NJ convertis, < 1 Ko | < 1 Ko d'extension | négligeable |
| Icônes de la carte | dessin des quads de 8C1D8200 avec les UV GC | aucune si la planche est déjà là | aucune | quatre quads |
| Cadre | à décider sur photo | — | — | — |

## 5. Proposition

1. Phase 246 : photos GC (Dolphin) et DC (Flycast) du curseur sur un ennemi et de la carte en grand ouverte, même
   zone. Ce premier pas montre l'écart réel.
2. Phase 247 : modèles du curseur, couleurs DC gardées.
3. Phase 248 : icônes de la carte ; le cadre seulement si les photos montrent qu'il compte.
