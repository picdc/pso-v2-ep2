# 297 — Amplificateurs et MERGE (phase 183)

Suite des docs 292 à 295. Trois outils du GC changent un BARRIER équipé en un bouclier qui renforce une technique.

## 1. Objets

| Outil (DC) | Bouclier équipé | Résultat (DC) | Effet |
|---|---|---|---|
| Amplifier of Resta 030E27 (GC 030E16) | RECOVERY BARRIER 01023A | RESTA MERGE 01023F (GC 01023A) | portée de Resta × 2 |
| Amplifier of Barta 030E28 (GC 030E1D) | BLUE BARRIER 01023D | BARTA MERGE 010240 (GC 010242) | Barta + 30 % |
| Amplifier of Zonde 030E29 (GC 030E20) | YELLOW BARRIER 01023E | ZONDE MERGE 010241 (GC 010246) | Zonde + 30 % |

Ids 0x26E à 0x273. Aucune condition de niveau dans la combinaison ; le résultat garde les siennes. Le code de la phase 179
(doc 295) sert tel quel, avec trois lignes de plus. Les outils s'ajoutent à la rotation de la boutique.

## 2. Ce que fait le GC

- Le champ `tech_boost` de la fiche mène à une table d'ItemPMT (racine +0x4C), 24 octets : trois couples (technique, gain).
- 8010AA8C copie ces couples dans une table par joueur (80516FDC) ; 8022BE64 fait la somme pour une technique.
- **Resta** : 8022D45C (`tech_get_level_params`) multiplie la portée par 1 + gain.
- **Barta, Zonde** : 80013194 (`receive_attack`) compte (puissance + MST du lanceur) × (1 + gain).

## 3. Ce que fait la Ver.2, et où va le gain

- **Dégâts** : `receive_attack` 8C047E80 compte puissance + MST × 0,5. Pour que le gain porte aussi sur la MST, on ajoute
  (puissance + MST × 0,5) × gain à la puissance, dans `init_params` de `TTecBarta` 8C0AD6AC et de `TTecZonde` 8C0BBB58.
- **Resta d'un joueur** : `TTecResta` ne regarde pas sa portée, elle soigne la liste du curseur de visée. Le gain va donc dans
  la portée de l'entrée du curseur : `ext183_lockon_configure` remplace l'unique appel de `LockOn_configure_entry_for_action`
  (mot 8C0DA17C). La liste part avec la commande de la technique.
- **Porteur** : `ext183_gain` ne répond que pour un joueur (identifiant 0 à 3) dont une pièce équipée est un MERGE.
- **Modèle** : `TItemProShield_create` 8C0E85D8 rend un `TItemProShieldModel` pour les variantes 3F à 41. Nœud 36, sans
  mélange additif, comme 801181C4. Sa méthode « activate » (mot 46) demande l'entrée d'archive de notre table.
- **Archives** : boucliers du GC à partir de 0x10A (modèles) et 0x11F (textures). `ItemModel.afs` 240 fichiers,
  `ItemTexture.afs` 247.

`tools/dc/items176.py` compare les deux tables (`combi179.cpp`, `merge183.cpp`) aux données du GC à chaque construction.

Piège trouvé en jeu : la fonction du curseur, d'abord recompilée, gardait une portée de 195. Son « switch » saute par une table
d'adresses, et `extension.py` laissait cette table viser le code d'origine : la copie y retournait au premier saut, sans aucun
signe. L'outil dirige maintenant ces adresses vers la copie. Une seule autre fonction du projet était dans ce cas,
`item_test_usage_flags` (phase 179) ; ses cas renvoyés étaient ceux que la phase ne change pas.

Limite : la barre de choix des techniques et les équipiers PNJ ne connaissent pas ce gain. L'éclat coloré que le GC ajoute au
soin d'un porteur (80236780) n'est pas repris.

## 4. Essais dans Flycast

FOnewearl de niveau 200, techniques au niveau 15, Forêt 1. Techniques lancées au bouton ; dégâts lus sur les PV des Booma.

| Mesure | Sans MERGE | Avec le sien | Avec un autre MERGE |
|---|---|---|---|
| Portée de Resta (entrée du curseur) | 195 | 390 | 195 (ZONDE) |
| Barta | 124 | 161 | 124 (ZONDE, RESTA) |
| Zonde | 199 | 259 | 199 (BARTA, RESTA) |

- Les trois combinaisons ont été faites au menu, une pièce après l'autre. Sans le bon bouclier, « Use » est grisé.
- Modèle posé sur le bras gauche, texture correcte. RESTA MERGE est vert, ZONDE MERGE jaune ; BARTA MERGE n'a pas été vu de près.
- Quit Game puis redémarrage à froid : les trois MERGE sont là, ZONDE MERGE toujours équipé.
- Pas vu : un allié soigné à plus de 195 (une seule console), achat des amplificateurs en boutique, jeu en ligne, console.

## 5. Contrôles

Base : `zone184` (Temple, Vaisseau et Tour compris). Suite complète : 538 tests, 0 échec, 17 sautés. Image : « contrôle : OK »,
piste 3 sha1 `2ba0b01e507672725a50c633d768e48cfe11b1f2`. Extension : 500 256 octets sur 523 264, il en reste 23 008.

Les mesures du §4 viennent de la même extension d'objets sur la base `zone182`. Refaits sur cette image : combinaisons de Resta et
de Barta, portée de Resta 390, dégâts de Barta.
