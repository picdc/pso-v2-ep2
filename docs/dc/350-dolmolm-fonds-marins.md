# 350 — Phase 230 : Dolmolm et Dolmdarl dans les Fonds marins

_2026-12-21. Après la phase 199 (doc 319). Spec : `specs/230-dolmolm-fonds-marins/`._

## Résultat

Le Dolmolm et le Dolmdarl (type 0xDD) sont placés dans les Fonds marins haut et bas, comme sur GC. Vus dans Flycast : ils
se dessinent avec leur nom (« Dolmolm », « Dolmdarl »), attaquent avec leurs traces, meurent et disparaissent.

| Étage | Tas libre sans (199) | avec le Dolmolm | Coût |
|---|---:|---:|---:|
| 10, haut (variante 19) | 827 424 | 596 832 | 230 592 |
| 11, bas (variante 21) | 679 008 | 447 808 | 231 200 |

Coût : modèle et motions (`ZONE145_DOLM.BML`, 178 592 octets ; dépliés : deux modèles 61 Ko, neuf motions 168 Ko) et
instances. Sur DC, les clés d'angle des motions passent de 8 à 16 octets. Compactage sans perte (clés constantes ou
alignées) : moins de 2 Ko, non fait. Points de vie relus en jeu (Normal) : Dolmolm 300, Dolmdarl 333.

Budget (coordination) : compté par étage, au moins 150 Ko libres une fois tout chargé ; chaque famille seulement sur les
étages où elle a des placements.

## Placements du GC (00 / 01)

| Famille | Haut | Bas |
|---|---|---|
| Dolmolm / Dolmdarl (0xDD) | 36 / 33 | 26 / 37 |
| Morfos (0xDE) | — | 18 / 14 |
| Sinow Zoa / Zele (0xE0, Objets) | 11 / 17 | 11 / 13 |
| Deldepth (0xDB, Objets) | 4 / 6 | — |
| Recobox (0xDF, déjà là) | 21 / 19 | 20 / 20 |
| Delbiter (0xDC, déjà là) | 2 / 2 | 3 / 3 |

## Montage

- **Classe** : celle de la phase 145 (`ext/enemy145/dolmolm.cpp`), sans changement de comportement. Ses quatre tables de
  fiches deviennent modifiables (`ext145_bp_stats`, `_attack`, `_resist`, `_move`), valeurs DC par défaut.
- **`ext/zone230`** : `ext230_area_init` appelle `ext199_area_init`, puis, sur les variantes 19 à 22, pose les fiches GC
  et charge le Dolmolm ; `ext230_area_release` fait l'inverse. `ext230_dolm_create` ajoute le nom (slot 13) et les sons
  (slots 93 à 97) à la vtable de la classe.
- **Fiches** : `BattleParamEntry_lab.dat` du GC, déjà chargé par `ext175_battle_params`. Dolmolm : stats 0x4F, attaque
  0x54, résistance et mouvement 0x4E ; Dolmdarl : 0x50, 0x55, 0x4F. Pas de table de mouvement à part (`move_dc.cpp`).
- **Sons** : les six sons GC de la phase 152 (jeu de sons 16), dans `SE_TOWER.MLT`, banque 3, 0x60 à 0x65 (muets dans la
  Tour). Fin AICA 0x1C6FA0 → 0x1CC420 (limite 0x1EBEC0).
- **Table commune** : 0xDD → `ext230_dolm_create`. `zone199.LATER` perd 0xDD.
- **Modèle** : `/PSO/ZONE145_DOLM.BML` (dans `/PSO/EP2`), converti comme à la phase 152. `zone154.ABSENT` vide : la
  vérification « pas de Dolmolm » de la phase 154 est levée.

## Bogues corrigés (attribut de sol de `csnVectorUnder`)

`csnVectorUnder` rend `{hit, out}` (`CsnQuery`, `str_csnVector`) ; l'attribut du sol touché est `out->mask` (+0x18).
Remarque d'Objets (Deldepth, phase 214).

| Famille | Avant | Après | Essai |
|---|---|---|---|
| Delbiter (184a) | lisait `hit` (toujours 1) : jamais d'éclaboussures dans l'eau | `out->mask & 4` | cas 46 (eau), 47 cas |
| Gi Gue (167a) | idem : poussière même sur l'eau | idem | bouchon corrigé (rendait l'attribut dans `hit`) |
| Gibbles (154a) | onde au sol : tampon de cellules = `Vec3f` local de 12 octets non initialisé ; le jeu y écrit jusqu'à 15 cellules et 0 (64 octets), ou lit le premier mot comme liste de cellules | tampon de 16 mots, premier mis à 0 | le bouchon écrit 16 mots et compte les tampons sales ; l'ancien code fait planter l'essai |

## Place

Extension : paquet 298 016 → 306 144 (+8 128 : classe du Dolmolm, tables de la zone 16 comprises, et `ext/zone230`) ;
bss 28 576 → 29 024. Aucun mot de plus : `area_table` (deux mots de la table générée) vise `ext230_area_init` et
`ext230_area_release`. Dossier `/PSO/EP2` : 261 entrées sur 384.

## Tests

`tests/test_zone230.py` (sons, fiches, placements, chaîne d'init) ; suite : 628 tests, 0 échec, 17 sautés ; essais sous qemu-sh4 du Delbiter (47 cas), du Gi Gue
(48 cas), du Gibbon et du Gibbles (35 cas, dans la construction).

## Suite

Morfos (bas seulement), phase 231. Si un étage passe sous 150 Ko libres : allègement des motions avec une tolérance très
faible, chiffres d'abord à la coordination (perte soumise à l'utilisateur).
