# 356 — Phases 236 à 240 : petites règles GC de Lieux (règles 0 à 4)

_2026-12-21. Doc 20 §2, doc 21 §2 (accord de l'utilisateur). Bloc d'options : doc 370. Spec : `specs/236-regles-lieux/`._

Chaque règle est un manifeste `ext/regle2NN/ext.json`. Il contient une petite source, qui lit `regle(N)`, et une ou deux
fonctions du DC recompilées depuis leur preuve mwshc (`proof_functions`), branchées par un détour. Octet à 0 (`--regle-off N`
ou triche Flycast en `8C2B7D40 + N`) : comportement Ver.2 d'origine. Toutes les adresses GC ont été relues dans
`build/decomp/` avant le patch.

Construction : `tools/dc/regles236.py build …` (reprend `zone234.py`, donc la 216 et le bloc de la 250).
Paquet : 300 800 → **303 008 octets** (+2 208). Mots posés : 256 → **282** (+26 : 7 détours de 3 mots, 5 mots de
relocation). Bss inchangé.

| N | Phase | Règle | GC | DC touché |
|---|---|---|---|---|
| 0 | 236 | Shifta/Deband plus faible : ne fait rien | 80014EEC, 80014CF0 | apply_attack_status 8C047288, apply_defense_status 8C0473EC |
| 1 | 237 | Repos : Newman +1 PT, androïde +1 PV | 801D09D4, 801AF7AC | player_phase_stand_update 8C1E99FC |
| 2 | 238 | Pièges d'androïde rechargés partout | 801C5A14 | player_refill_traps 8C02C820, player_get_trap_refill_state 8C02C8A0 |
| 3 | 239 | Anti de groupe dès le niveau 2 | 8022A9E8 | TTecAnti::run_task 8C0AC89C |
| 4 | 240 | Rabarta : formule haute au niveau 16 et plus | 80237094 | TTecRaBarta::init_params 8C0B7AF0 |

## Règle 0 — Shifta, Deband, Jellen, Zalure

GC : le nouveau multiplicateur est calculé d'abord. S'il est plus petit, en valeur absolue, que l'effet en cours, rien ne
se passe (ni durée, ni éclair). DC : le dernier remplace toujours. `ext236_garde` fait la comparaison en tête des deux
fonctions recompilées. Le multiplicateur comparé est celui du DC. Le GC applique aussi ×1,3 à Jellen et Zalure : c'est un
autre écart, hors de cette règle, non porté.

## Règle 1 — Repos

GC : debout, sans bouger, hors salon, un Newman gagne 1 PT et un androïde 1 PV à chaque période. Période : Newman
90 − ⌊0,8 × niveau⌋, androïde 60 − ⌊0,55 × niveau⌋ (niveau plafonné à 99). `ext237_repos` est appelé à la fin de
`player_phase_stand_update`. Un compteur par joueur (`id & 3`). Gains par `entity_add_tp` / `entity_add_hp`.

## Règle 2 — Pièges

DC : recharge seulement en bataille ou pour un androïde en Ultimate, 10/15/20 selon le niveau. GC : hors bataille, toute
difficulté, pour toute classe à pièges (`+0x818 & 0x10`) ; nombre (niveau + 1) / d + 2, plafonné à 20, d selon la classe et
le type (HUcast 11/7/7, RAcast 7/9/11, RAcaseal 7/11/9, classe 9 9/10/10). Sans fonctions Ver.2 (`ver2_features_enabled`)
ou en bataille : règle du DC.

## Règle 3 — Anti

DC : niveaux internes 0 et 1 (niveaux 1 et 2) sur le lanceur seul. GC : niveau interne 0 seulement. Le seuil vient de
`ext239_seuil`.

**Corrigé par la phase 304 (doc 424 §2).** Ce seuil ne suffisait pas : au vrai lancer, la liste de cibles restait vide au niveau 2. Un
second seuil est au verrouillage (8C0D98CC) ; il est maintenant couvert par la même règle.

## Règle 4 — Rabarta

DC : la formule haute (base + pas × niveau, hors bataille) dépend de `effect_level ≥ 15` ; or `effect_level` est le palier
de l'effet (niveau / 5), jamais 15. Elle n'est donc jamais prise. GC : le test lit le niveau de la technique. `ext240_niveau`
rend le niveau. `init_params` est déjà recompilée par la phase 187 d'Objets (`ext/items176`, `ext183_power`) : deux
détours au même endroit sont refusés. `regles236.py` ajoute donc la retouche de la 240 à celle de la 187, dans une copie
de travail du manifeste d'Objets (`items176-regle240.json`). Le dépôt d'Objets n'est pas modifié.

Valeurs relues dans `PsoV3.dol` (804CC914) : 470 et 15, comme dans l'image gc. Le creux vu entre les niveaux 15 et 16 (960 puis 695)
venait du pas de la phase 281 : corrigé, 666 puis 695 (doc 422).

## Essais

- `tests/test_regles236.py` (7) : numéros et doc 370 ; fusion du Rabarta ; sous qemu, les cinq aides, avec l'octet à 1 et à 0.
- En jeu : à faire (`docs/TODO-essais.md`, règles 0 à 4).
