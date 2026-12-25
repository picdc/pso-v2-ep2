# 555 — Techniques interdites par classe, et bilan des règles mineures (phase 435)

2026-12-25. Règle 43 du doc 370. Code : `ext/equilibrage271/eq435.cpp`. Hors ligne, avec `--equilibrage gc`.

## 1. Règle 43

- GC 804C4E70 : une technique interdite à la classe ne se lance pas. Même table que les disques (`eq272.cpp`, phase 272).
- Grants, Megid et Reverser : Forces seulement. HUmar : ni Shifta ni Deband. RAmar : ni Jellen ni Zalure. Androïdes : rien.
- La fiche ne change pas : les techniques apprises y restent, et reviennent avec `--regle-off 43`.
- PNJ alliés : pas concernés.

`get_technique_level` (8C252C54) n'est pas détournée. `TItemProUnit` relit ce niveau puis l'écrit dans la fiche quand on met ou retire une unité :
il y aurait perdu les techniques apprises. Trois lectures seulement passent par nous :

| Mot | Fonction | Effet |
|---|---|---|
| 8C1ECF6C | `player_tech_cast_conditions_met` | le lancer est refusé |
| 8C1ACD14 | `action_palette_entry_is_usable` | la case de la palette est grisée |
| 8C0DB200 | `TMainCursor_check_action_usable` | le curseur suit |

La fenêtre des techniques montre toujours la technique apprise.

## 2. Bilan des huit règles

- **1 536 octets** en tout, mesurés sur l'image. Il reste 25 792 octets, avec la phase 347.
- Essai Flycast (`tests/jeu/regles431.py`), HUmar de MST 594 dans la Forêt :

| Règle | Active | Coupée |
|---|---|---|
| 38, Resta niveau 1 | 347 PV | 644 PV |
| 40, Anti niveau 1 contre une paralysie | reste | soignée |
| 43, Shifta d'un HUmar | refusée | acceptée |

- Foie reste permise. Dix-sept techniques lancées de suite, règles actives : pas d'arrêt.
- Vérifiées sous qemu seulement, avec les fonctions du jeu : 36, 37, 39, 41 et 42.
- Banc de charge 343, quête vr494, zone 7, quatre joueurs, 95 monstres : 0 refus, creux du tas 106 464 octets, plus grand bloc 104 352,
  TA à 0,972. La règle de mémoire tient.
- Avec `--equilibrage ep`, les règles 39, 41, 42 et 43 ne sont pas liées. Un test le vérifie.
