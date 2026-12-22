# 421 — Règle 5 : recul du joueur touché (phase 301, premier jet)

_2026-12-22. Suite de l'étude 420. Validée par la coordination : règle 5 du bloc (doc 370), active par défaut,
indépendante de `--equilibrage`. Module : `ext/regles301/`. Test : `tests/test_regles301.py`. Brouillon :
`../scratch/p301/` (`releves/`, `ETAT.md`)._

## En bref

| Question | Réponse |
|---|---|
| Écarts DC trouvés | **deux** : (1) la vitesse n'est jamais appliquée ; (2) la division par deux met à 0 toute composante **négative** |
| Correction | mises à jour des coups léger (0xD) et fort (0xE) : vitesse / 2 comme le GC, contact seulement vers l'objet, position += vitesse si le passage est libre |
| Banc, Forêt 1 Ultimate | le joueur recule quand il n'est pas coincé (6,5 unités au premier coup) ; coincé entre deux Booma, le recul est bloqué, comme le veut la règle GC |
| Cadence égale au GC ? | **pas encore** : dans les deux relevés, les Booma encadrent le joueur |
| Raison réseau au DC ? | aucune trouvée dans le code (§4) |
| Reste | cadence, mur, Savage Wolf / Rag Rappy, en ligne (§5) |

## 1. Code DC et GC

| Étape | GC | Ver.2 | Règle 5 |
|---|---|---|---|
| Vitesse / 2 | 801B646C : 0 si \|v\| < 1e-05 | 8C0259F8 : 0 si v < 1e-07 (**négatif perdu**) | `ext301_halve` : comme le GC |
| Objet proche | 801B6298 : bloque si (point visé − point touché) · v < 0 | dans 8C025C50 : bloque à tout contact (8C052F94) | copie de 8C052F94 : premier objet touché, produit scalaire avec **la position de l'objet** |
| Passage | 801B6360 : sol, mur, drapeaux, zone | 8C025C50 : idem | copie de 8C025C50 |
| Déplacement | 800105C8 : position += vitesse | aucun | `ext301_move` |

Sortie de 8C052F94 (demande de la coordination) : **0 ou 1 seulement**, trois arguments, pas de point touché. Le GC
passe un quatrième argument qui reçoit la sphère touchée (11 mots, dont un drapeau 0x100 qui annule le blocage).
D'où l'écart de la copie : position de l'objet au lieu du centre de la sphère ; drapeau 0x100 non lu.

## 2. Mots du jeu modifiés

Réserves de constantes des deux mises à jour (mots, `expect` vérifié) :

| Mot | Avant | Après |
|---|---|---|
| 8C1EEB78 | 8C0259F8 | `ext301_halve` |
| 8C1EEB80 | 8C025C50 | `ext301_displace_with_collision` |
| 8C1EF0C0 | 8C0259F8 | `ext301_halve` |
| 8C1EF0C8 | 8C025C50 | `ext301_displace_with_collision` |

Les autres appelants de 8C0259F8 et 8C025C50 ne changent pas (marche et course réseau 8C1EA168, 8C1EA974).
Extension : `regles301.cpp` 292 octets de code, plus les deux copies recompilées (taille au journal de construction). Règle coupée (`--regle-off 5` ou octet 8C2B7D45 à 0) : les fonctions d'origine sont appelées.

## 3. Banc (DC, Forêt 1, Ultimate, variante 0,2, sans écriture du banc)

| Relevé | Image | Coups | Déplacement max |
|---|---|---:|---:|
| `booma-libre` (doc 420) | sans règle | 11 en 599 trames | 2,1 |
| `booma-recul` | règle 5 sans la vitesse / 2 corrigée | 11 en 609 trames | 7,2 |
| `booma-recul2` | règle 5 complète | 9 en 494 trames | 0,0 |

- `booma-recul` : premier coup, vitesse (7,45 ; −6,67) ; x décroît 3,73 → 1,86 → 0,93, le joueur avance de 6,5 ; z est
  mis à 0 dès la première trame. C'est l'écart (2), corrigé ensuite.
- `booma-recul2` : les Booma sont en x 422 et 452, le joueur en 439 entre les deux. Le coup du Booma 452 pousse vers
  l'autre : produit scalaire < 0, recul bloqué. Le GC ferait de même avec ce placement. Mais sur GC le joueur n'était
  pas coincé : le placement diffère.

## 4. Raison réseau ?

Rien vu qui justifie l'absence du recul pour le jeu en ligne. Les phases 0xD et 0xE tournent sur chaque client, pour
le joueur local et pour les copies des autres (6x4B). La position est renvoyée par les commandes ordinaires (6x3E
arrêt, 6x3F, 6x40 marche, 6x42 course). Le test inversé de 8C0259F8 ressemble à une faute de frappe, pas à un choix.
À contrôler en ligne (§5).

## 5. Reste à faire

1. **Cadence** : relevé où le joueur n'est pas coincé (autre `--pose`), puis comparer à `booma-gc` (7,2 coups pour
   1 000 trames, 74,6 de déplacement). Si l'écart reste : lire la sphère touchée du DC comme le GC.
2. **Mur** : coup reçu dos à un mur ; vérifier que le joueur ne le traverse pas (le test de passage garde le rayon vers le
   mur, 8C011214 / `csnVector`).
3. Savage Wolf ou Rag Rappy avec la règle.
4. **En ligne** : newserv local et deux clients ; noté dans `docs/TODO-essais.md`.
