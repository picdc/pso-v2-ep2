# 324 — Objets de collection et Photon Drop au butin (phase 206)

_2026-12-21. Spec : `specs/206-objets-collection/`. Suite de [323](323-outils-combinaison.md)._

## 1. Objets

| Objets | Code GC | Code DC | Ids |
|---|---|---|---|
| Photon Drop, Photon Sphere, Photon Crystal | 031000 à 031002 | 031000 à 031002 depuis la phase 415 ([515](515-pile-99.md)) ; avant, 030E42 à 030E44 | 2FF à 301 |
| Chocolate, Candy, Siver Badge, Gold, Crystal, Iron, Aluminum, Leather, Bone Badge, Bouquet, Decoction | 031400, 031401, 031403 à 03140B | 030E45 à 030E4F | 302 à 30C |
| DISK Vol.1 à Vol.7 | 031600 à 031606 | 030E50 à 030E56 | 30D à 313 |
| Hunters Report (cinq) | 031700 à 031704 | 030E57 à 030E5B | 314 à 318 |

- Groupes GC 0x10, 0x14, 0x16, 0x17 : absents de la Ver.2. Comme Easter Egg (phase 185), ces objets vont à la fin du
  groupe 030E. `item_pmt_find_tool_by_id` (8C158E08) parcourt les groupes 0 à 14 : il les trouve.
- Cake (031402) n'est pas repris : la Ver.2 a déjà un Cake.
- Pas de « Use » : le GC le met sur la plupart (bit 0 des drapeaux) ; ici aucune méthode ne le servirait. L'outil l'ôte
  (`gc_tool(…, None)`). Sur GC, ces objets servent dans des quêtes ; la Ver.2 n'en a pas.
- Aucune source, sauf Photon Drop au butin. Pas de vente.
- « Siver Badge » : faute du GC, gardée.

## 2. Photon Drop au butin de l'épisode 2

**Depuis la phase 411** ([511](511-butin-ep1-corrige.md)) : dans les deux épisodes.

- Le tirage d'outil choisit une classe de 0 à 27, puis l'outil dont l'id de fiche vaut cette classe
  (`item_drop_generate_common_variances`, 8C21979C).
- Le GC (V3) remplace la classe 0x1A par l'id de Photon Drop avant la recherche (newserv,
  `generate_common_tool_variances`, faits seulement). La Ver.2 ne le fait pas : l'id 26 est Cell of MAG 502.
- Depuis la phase 202, les tables GC de l'épisode 2 donnaient donc Cell of MAG 502 à la place de Photon Drop
  (0,15 % à 0,8 % des outils selon la difficulté, doc 17).
- `ext206_tool_class` (`keep206.cpp`) : 0x1A devient l'id de Photon Drop (0x2FF) quand les tables Ep2 sont chargées. Les
  tables du DC (épisode 1) gardent leur comportement. La fonction est recompilée avec cet appel.

## 3. Essais

| Où | Geste | Résultat |
|---|---|---|
| qemu (`test_photon_drop`) | classe 0x1A, tables Ep2 / DC / aucune | 0x2FF / 0x1A / 0x1A ; autres classes inchangées |
| Flycast, Ep2 Montagne 1 | taux 100, rares coupés, tous les outils en classe 0x1A ; 24 ennemis | 9 objets : 7 Meseta, 1 bouclier, 1 Photon Drop (030E42) |
| Flycast, Forêt 1 | liste des objets (12 des 26) | noms et descriptions du GC ; menu : Drop, Sort |

Pas vu : piles de Photon Drop, vente, jeu en ligne.

## 4. Contrôles
Image `zone193.py` (master 862d482) : « contrôle : OK », piste 3 sha1 `7d84306f8fbf24e9741790552e66619681ccf527`.
Extension : 211 008 octets libres. ItemPMT : 29 888 octets sur 38 912.
