# 404 — Photons en pile de 99 : étude, non fait (phase 292)

_2026-12-22. Spec : `specs/292-photons-pile/spec.md`. Règle : doc 20 §6 (« Photons, outil 0x10 »). Condition de
l'utilisateur : seulement sans changer le format de la sauvegarde ni casser l'envoi en ligne._

## Relu au GC

| Adresse | Lecture |
|---|---|
| 80101C38 `item_code_is_stackable` | outil : groupe < 9 sauf 2, **et groupe 0x10** ; mésètes |
| 8010CEFC | pile maximale : 1 si non empilable ; 99 pour 03 10 xx ; sinon 10 |
| 80101C0C, 80115F6C | contrôle du nombre d'un objet par 8010CEFC (une seule fonction) |

## Ver.2 et notre image

| Fait | Lieu | Niveau |
|---|---|---|
| empilable : outil de groupe < 9 sauf 2 ; pas de groupe 0x10 | 8C074894 `item_code_is_stackable(type, groupe)` : la variante n'est pas un argument | prouvé (`TItem.cpp`) |
| pile maximale 10, écrite en dur à chaque site | 8C0E78BC `TItemObject::validate`, ramassage (deux sites de `TObjPlayer_8C01E5C0.cpp`), banque 8C15BCB0, au moins | prouvé |
| photons portés en 030E42, 030E43, 030E44 | phase 206 (`KEEPSAKES`, doc 324) : groupe 0x0E, avec ses 37 variantes du Ver.2 et 68 ajoutées | mesuré |
| newserv, version V2 | piles d'outils bornées par groupe, 1 pour un groupe >= 9 (doc 381 §2.2, ligne 4) | lu |

## Pourquoi on passe

1. **Code des objets.** La pile dépend du groupe, pas de la variante. Rendre le groupe 0x0E empilable empilerait ses 105
   outils (pièces, amplificateurs, cadeaux…). Mettre les photons dans leur groupe 0x10, comme le GC, change leur
   code : les photons des sauvegardes existantes (030E42…) ne seraient plus des photons. Le format ne change pas, mais
   le contenu des sauvegardes, si.
2. **Pile de 10 en dur.** Pas de fonction unique comme 8010CEFC : chaque site (inventaire, ramassage, banque, échange,
   menus) a son 10. Il faudrait les trouver tous et les détourner ; un site oublié coupe ou perd des photons.
3. **En ligne.** Un joueur Ver.2 sans l'extension, et newserv en V2, tiennent un outil de groupe >= 9 pour non
   empilable. Une pile de 99 envoyée (6x5D, 6x29, ramassage) désaccorde leur copie de l'inventaire : objets fantômes,
   suppression refusée, ou exception de newserv, donc déconnexion (doc 381 §2.2).

Les photons restent donc un objet par place, comme aujourd'hui. Aucun code, aucune option, aucun octet du bloc.

## Si l'utilisateur le veut quand même

Un chemin possible, hors ligne seulement : un groupe 0x10 neuf (03 10 00 à 02), une conversion des 030E42… au chargement
du personnage, un détour de 8C074894 et de chaque site du 10. C'est une phase moyenne (M), avec un relevé complet des
sites d'abord, et le contrôle en ligne reste à faire côté newserv (doc 381 §2.3).
