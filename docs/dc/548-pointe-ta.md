# 548 — La pointe du TA en Jungle Est vient du banc (phase 349)

_2026-12-25. Suite des docs 547 §6 et 557 §5. Outil : `tests/jeu/charge343.py`. Sonde et scripts (hors dépôt) : `../scratch/p349/`._

## En bref

- La pointe (0,961, 0,972) est un **défaut du banc**. Il téléporte les joueurs ; la caméra met ensuite plus de 100 images à les rejoindre.
  Pendant ce trajet, elle voit de loin la foule et le décor.
- **Aucune règle 36 à 43 n'est en cause** : la pointe vient aussi sans elles.
- Ce ne sont ni les effets de mort, ni les objets tirés, ni les particules. Le plus gros poste est le corps des monstres, puis le décor.
- Caméra en place : 0,836 au plus avec les règles, 0,793 sans. Pire cas construit avec le nombre réel de monstres : **0,890**.
- **Remède : dans le banc seulement.** 0 octet d'extension, 0 mot du jeu.

## 1. Conditions

q494, étage 7, variante 4. Équipe RAcaseal, FOnewm, RAcaseal, FOmar. Flycast. Image : master 4a281a6 (règles 431 à 435, 437, 347).
« Sans » : octets 36 à 43 du bloc 8C2B7D40 mis à 0 en mémoire, sur la même image. Le reste est donc identique.

## 2. Banc d'avant : sept passages de chaque

| | Pire TA de chaque passage |
|---|---|
| Avec les règles | 0,793 0,852 0,690 0,763 0,761 0,890 0,844 |
| Sans | 0,772 0,798 0,783 0,901 **0,959** 0,830 0,867 |

La sonde garde l'image la plus lourde : ses trois listes, la caméra, les objets vivants. Dans les quatre images gardées au-dessus de 0,86, la
caméra est à **260 à 412** du joueur. En combat, elle est à 50 ou 55. La pointe dure moins de 20 images.

## 3. Ce qui remplit l'image

Triangles redessinés texture par texture, puis reconnus à leur forme.

| Image | Total | Monstres (deux textures, ou quatre) | Le reste |
|---|---|---|---|
| 0,901 sans règles | 0,901 | 0,50 | décor, joueurs |
| 0,890 avec règles | 0,890 | 0,64 | décor, joueurs |
| 0,959 sans règles | 0,959 | 0,32 | décor vu de loin, dont 0,08 d'une plante translucide |

Le banc crée les 95 monstres de l'étage d'un coup. La quête en fait sortir **7 au plus** par vague, dans quatre salles.

## 4. Contre-épreuve

Le banc attend maintenant que la caméra soit à moins de 100 du joueur. Il compte le trajet à part (`ta_trajet`). Cinq passages de chaque :

| | Caméra en place, pire passage | Trajet, pire passage |
|---|---|---|
| Avec les règles, 95 monstres | **0,836** | 1,067 |
| Sans, 95 monstres | **0,793** | 0,992 |
| `--salles 4` (22 monstres), tous rangés devant la caméra | **0,890** | 0,765 |

- Toutes les images au-dessus de 0,9 sont dans le trajet.
- Une version provisoire, qui attendait 120 images, laissait passer la fin du trajet : 0,940. D'où l'attente sur la distance.
- Avec une caméra en place, cette version a donné 0,896 une fois (95 monstres).
- Le rangement devant la caméra est fait par le script hors dépôt. C'est un cas plus dur que le jeu : les quatre salles réunies en un point.

## 5. Si la zone déborde quand même

Doc 436 §1 : Kamui agrandit la zone jusqu'à 0x14F700, soit 1,24 fois 0x10F700. Au-delà de 1, il manque des polygones, le temps de l'agrandir.
Je ne propose donc aucun changement au jeu.

## 6. Conséquences

- La limite de 0,9 se juge sur `ta`, pas sur `ta_trajet`.
- Les TA des docs 542, 547 et 557, pris avec l'ancien banc, sont trop hauts ou égaux. Les chiffres de mémoire ne changent pas de règle.
- L'exception de la Jungle Est (0,961) vient de `ta340`, qui pose la caméra vue par vue. Elle n'est pas remise en cause ici.

## 7. Pas vérifié

- La caméra loin du joueur dans une vraie partie (cinématique, téléporteur d'étage).
- Les autres étages et quêtes avec le banc corrigé.
- La console.
