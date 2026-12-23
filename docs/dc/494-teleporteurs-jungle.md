# 494 — Téléporteurs de la Jungle (phase 334)

Défaut 4 du test global (doc 480) : au Centre de contrôle, une structure orange du GC manque en haut à gauche.

## 1. Cause

- La structure est le téléporteur principal, objet GC 0x020A (`TObjWarpJungMain`), en (70, 0, -10). Il était retiré des placements.
- Son voisin 0x0201 (`TObjWarpJung`) devenait le type DC 0x0002 (`TObjAreaWarpForest`) : bon effet, mais aspect de la Forêt, dans les
  cinq zones de la Jungle.
- Sa couleur (6e paramètre du placement : 0 rouge, 1 bleu) était effacée par la conversion du jeu libre.

## 2. Correction

`ext/warp334/warp334.cpp`, avec le modèle GC `bm_obj_warp_jung.bml` converti (`ZONE334_WARP.BML`) :

- Type 0x0002 : même objet, seul le dessin change (case 2 de la table virtuelle). Hors de la Jungle, ou sans mémoire : dessin d'origine.
- 0x020A : même objet, avec un menu vers les étages 6, 8 et 9 (Jungle Nord, Montagne, Côte), comme au GC. Rayon 15.
- Lueur intérieure : v avance de 5 par image. La fonction du jeu ne convient pas, car notre convertisseur met le matériau entre la
  texture et la bande.
- Non dessiné hors de l'écran, ni au-delà de **400**, limite du dessin d'origine du DC. Le GC va à 550 : la Jungle Nord montait alors
  à 0,926 de TA.

Menu et couleurs : **jeu libre seulement**. Les quêtes gardent leurs placements à l'octet ; elles prennent le nouvel aspect, en rouge.

Extension fixe : 1 164 octets de code (8CFA23BC à 8CFA2844), plus la libération et les données. Fin de l'extension : 8CFF8180 sur
8CFFFC00. Mots du jeu modifiés : **un**, 8C270598 (8C08996C → `ext334_warp_render`).

## 3. Mesures

Quatre personnages, équipe la plus lourde, Flycast. TA au plus haut :

| Zone | Avant (333) | Phase 334 | Tas libre au plus bas |
|---|---:|---:|---:|
| Centre de contrôle | 0,498 | 0,500 | 1 123 Ko |
| Jungle Nord (240 vues, plusieurs passages) | 0,871 à 0,900 | 0,889 et 0,898 ; image finale 0,891 deux fois | 762 Ko |
| Jungle Est (relevé court) | 0,887 | 0,875 | 319 Ko |
| Montagne | 0,590 | 0,590 | 918 Ko |
| Côte | 0,763 | 0,775 | 721 Ko |

- La marge de la Jungle Nord est mince. Le bruit d'un passage à l'autre est d'environ 0,03.
- Jungle Est : l'exception connue (0,961) n'a pas été remesurée à son pire point.
- Essai en jeu : menu ouvert, « Mountain » choisi, départ réel vers l'étage 8.
- Fichiers : 17 placements de la Jungle en jeu libre changés ; aucune quête.

Tests : `tests/test_warp334.py`.

## 4. Reste au Centre de contrôle

- **Boîte bleue** : c'est le terminal 0x008B, en (65, 0, 45). Même défaut que celui de la Côte, traité à part.
- **Porte du fond** : au GC, sa lueur vient des verrous encore fermés (drapeaux 0x46 à 0x48). Ici la porte est sans verrou, donc sans
  voyant (doc 282 §4). C'est un choix, pas un défaut de lumière.
- Téléporteur du boss (GC 0x0019) : il prend l'aspect de la Jungle, pas le modèle propre du GC.
