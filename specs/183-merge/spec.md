# Spec: Phase 183 — Amplificateurs et MERGE (Resta, Barta, Zonde)

Suite du plan (`docs/16-butin-temple.md` §4, point 5). Les BARRIER de départ existent (phase 176) et le code de combinaison
aussi (phase 179).

## Faits GC
- Amplifier of Resta 030E16 + RECOVERY BARRIER → RESTA MERGE 01023A ; Barta 030E1D + BLUE BARRIER → BARTA MERGE 010242 ;
  Zonde 030E20 + YELLOW BARRIER → ZONDE MERGE 010246. Aucune condition. Les codes DC seront autres : 01023A à 01023E sont pris.
- Le champ `tech_boost` de la fiche mène à une table d'ItemPMT (racine, rang 19) : 24 octets, trois couples (technique, gain).
  RESTA MERGE : Resta +100 %, sur la portée ; BARTA MERGE et ZONDE MERGE : +30 %, sur la puissance.
- Lecture : 8011C26C, rangée en +0x194 par TItemProShield (et en +0x1E0 par les armes).
- Modèles de bouclier 30, 34 et 33. Le DC n'a pas cette table.

## Points d'entrée en Ver.2 (lus dans les preuves de decomp)
- `init_params` de `TTecResta` 8C0B99C0 (technique 15, `params.range`, rayon = portée + 5), `TTecBarta` 8C0AD6AC (3) et
  `TTecZonde` 8C0BBB58 (6, `params.power`). Le gain se met après le calcul du niveau. Reste à lire : où est rangé le lanceur.
- Bouclier équipé : place 2 de +0xBCC du joueur. Un monstre lance aussi ces classes : vérifier que le lanceur est un joueur.
- Modèles : `TItemProShield_create` 8C0E85D8 ne donne un modèle qu'aux types 39 à 57 (`TItemProShieldModel`, archive propre,
  entrée type - 39). Les nôtres seront après 3E. Reste à choisir : agrandir cette archive ou passer par ItemModel comme nos armes.
- Place et mélange du modèle sur GC : fonction 801181C4, à lire.

## Critères
1. Trois amplificateurs et trois MERGE, fiches et modèles du GC ; objets d'origine et des phases 176 à 179 inchangés.
2. La combinaison passe par `combi179.cpp`, table contrôlée contre le GC.
3. Mesuré en jeu : portée de Resta doublée, dégâts de Barta et Zonde × 1,3 avec le MERGE, inchangés sans lui.
4. Aucun effet sur les autres techniques ni sur les monstres qui les lancent.
