# 370 — Bloc des règles GC (phase 250)

_2026-12-21. Spec : `specs/250-bloc-regles/spec.md`. Règles : doc 20 §2, doc 21 §2._

## But

Un seul jeu d'options pour les petites règles GC, commun à Lieux et Objets. Chaque règle a un octet. Il vaut 1 par
défaut (règle GC) ; 0 rend le comportement Ver.2 d'origine.

## Le bloc

| Quoi | Valeur | Niveau |
|---|---|---|
| Adresse | **8C2B7D40..8C2B7D70**, 48 octets, sauf le mot 8C2B7D60 (32 octets avant la phase 431) | mesuré |
| Zone | 8C2B7D34..8C2B7E74, zone libre (`decomp/docs/arch/40-patch-sh4.md` §1.3) : zéros dans l'image | mesuré |
| Usage par le jeu | aucun mot de l'image ne pointe dedans ; zéros dans les 23 vidages de `decomp/dumps/` (en jeu aussi) | mesuré |
| Écriture | au démarrage, par le talon de l'extension : onze mots de `ext/regles250/core.json` (`expect` 0) | mesuré (construction) |
| Numéros | 0 à 15 : Lieux ; 16 à 31 et 36 à 47 : Objets ; 32 à 35 : pas des règles | décision de la coordination |

Le bloc est hors de l'extension. Son adresse ne bouge donc pas quand le code change. L'exécutable sur le disque ne
change pas : le talon écrit les mots comme les autres branchements, et seulement si le paquet est valide.

## Fichiers

- `ext/regles250/include/regles.h` : `EXT_REGLES`, `EXT_REGLES_N`, `regle(n)`. C'est la seule définition.
- `ext/regles250/core.json` : les onze mots, tous à `01010101`.
- `tools/dc/regles250.py` : copie de travail du manifeste, option `--regle-off N`, contrôle du tableau.
- `tools/dc/zone216.py` : appelle `regles250.configure`. Toute chaîne de construction qui reprend la 216 a donc le bloc
  (Objets 217 à 219, Lieux 234 et suite).
- `tests/test_regles250.py` : 7 tests.
- Modules des règles : `MODULES` de `tools/dc/regles250.py` (251, 252, 253, 255, 288 à 291) ; 254 est inclus par `ext/items176`.

## Usage dans un module

1. Lien dans le dossier `include/` du module : `ln -s ../../regles250/include/regles.h ext/MODULE/include/regles.h`.
   `mwshc` ne voit que le dossier `include/` de la source ; `extension.py` le copie en suivant le lien.
2. `#include "include/regles.h"`, puis `if (regle(3)) { règle GC } else { Ver.2 }`. Le numéro **en chiffres** : le
   test le cherche.
3. Une ligne dans le tableau ci-dessous (nom, phase, fonction Ver.2 touchée), et une dans `docs/TODO-essais.md`.

`regle(n)` lit l'octet à chaque appel (`volatile`) : pas de symbole, pas de relocation, un `mov.l` de l'adresse et un
`mov.b`.

## Désactiver une règle

À la construction : `--regle-off N`, répétable, sur la ligne de toute chaîne (`zone219.py build ... --regle-off 16`).
`regles250.configure` retire l'option avant l'analyse de `zone154`, puis écrit `regles250.json` dans le dossier de
travail. Le journal de construction l'affiche : « phase 250 : bloc des règles GC en 8C2B7D40..8C2B7D60 ; désactivées : [16] ».

Pourquoi une option et pas une variable d'environnement : elle se voit dans `build.sh` et dans le journal. Une variable
oubliée dans le shell change une image sans trace.

En jeu (essai) : l'octet `8C2B7D40 + N` se change à chaud dans un éditeur de mémoire (Flycast : triches). L'effet suit
dès la lecture suivante.

## Tableau des règles

Le test `tests/test_regles250.py` lit ce tableau. Chaque `regle(N)` de `ext/` doit y avoir une ligne remplie, avec une
fonction Ver.2 (`8Cxxxxxx`). Lignes 0 à 15 : session Lieux ; 16 à 31 et 36 à 47 : session Objets. 44 à 47 : libres.

| N | Règle | Session | Phase | Fonction Ver.2 touchée | État |
|---|---|---|---|---|---|
| 0 | Shifta/Deband (et Jellen/Zalure) plus faible n'écrase pas un effet plus fort | Lieux | 236 | 8C047288, 8C0473EC | faite |
| 1 | Repos : Newman +1 PT, androïde +1 PV, période selon le niveau | Lieux | 237 | 8C1E99FC | faite |
| 2 | Pièges d'androïde rechargés hors bataille dans toutes les difficultés, nombre selon classe et niveau | Lieux | 238 | 8C02C820, 8C02C8A0 | faite |
| 3 | Anti de groupe dès le niveau 2 | Lieux | 239, 304 | 8C0AC89C, 8C0D98CC | faite (docs 356, 424) |
| 4 | Rabarta au niveau 16 et plus : formule haute (bogue du DC) | Lieux | 240 | 8C0B7AF0 | faite |
| 5 | Recul du joueur touché (coups léger et fort) : vitesse appliquée, contact seulement vers l'objet | Lieux | 301 | 8C1EEB58, 8C1EF000, 8C0259F8, 8C025C50, 8C052F94 | faite (doc 421) |
| 6 | Invincibilité après un coup léger : 60 pas hors ligne, même en Ultimate ; PNJ alliés 120 à 210 | Lieux | 303 | 8C1EEA7C | faite (doc 423) |
| 7 | Megid de Falz (3e forme) lancé à distance dans toutes les difficultés, hors ligne | Lieux | 350 | 8C1BA834 | faite (doc 460) |
| 8 | Monstres rares à 1 sur 500 (Rag Rappy, Hildebear, Poison Lily, Pofuilly Slime), hors ligne | Lieux | 350 | 8C04FE4C, 8C03B250, 8C05CD44, 8C0F88D0 | faite (doc 460) |
| 9 | Pièges de carte et plafonds des Cavernes × 1, 2, 3, 6, hors ligne | Lieux | 350 | 8C1415F0, 8C12A318 | faite (doc 460) |
| 10 | Bonus % natif/bête/machine/sombre et Shifta/Jellen : l'ATP minimale de l'arme est à part, hors ligne | Lieux | 352 | 8C043D18, 8C0477B8 | faite (doc 462) |
| 11 | Jellen et Zalure : 1,3 × niveau + 10 %, hors ligne | Lieux | 352 | 8C047288, 8C0473EC | faite (doc 462) |
| 12 | Poison : PV / 150 + 0, 2, 5, 10 selon la difficulté, hors ligne | Lieux | 352 | 8C045908 | faite (doc 462) |
| 13 | Précision à distance : −distance / 300, Rangers exemptés, hors ligne | Lieux | 352 | 8C04686C | faite (doc 462) |
| 14 | Piège d'androïde : dégâts selon le niveau et la zone (épisode 2 compris), hors ligne | Lieux | 352 | 8C0FE010 | faite (doc 462) |
| 15 | Gel reçu d'un ennemi : 75 % − EIC, hors ligne | Lieux | 353 | 8C047E80 (mot 8C048540) | faite (doc 463) |
| 16 | Rares en quête hors ligne (sauf défi) | Objets | 251 | 8C21A284 item_drop_rare_allowed, 8C21A2E8 item_drop_apply_mode_restrictions | faite (doc 371) |
| 17 | Mesetas perdus à la mort en bataille seulement | Objets | 252, 293 | 8C023950 player_drop_items_on_death, 8C1EF6B8 player_mark_dead | faite (doc 372) |
| 18 | Tekker : plafond des % à 100 | Objets | 253 | 8C19D2DC tekker_adjust_bonuses | faite (doc 373) |
| 19 | Tekker : grind d'une arme rare gardé | Objets | 253 | 8C19D198 tekker_adjust_grind | faite (doc 373) |
| 20 | Antidote et antiparalysie refusés hors maladie | Objets | 254 | 8C1C93B8 item_test_usage_flags (copie ext179) | faite (doc 374) |
| 21 | Scape Doll : PV et PT pleins | Objets | 255, 293 | 8C02AD64 player_use_scape_doll, 8C027910 Player_revive | faite (doc 375) |
| 22 | Soins des Monomate à Difluid selon la difficulté | Objets | 288 | 8C2584D8 TItemObjHpRecover::v42, 8C258958 TItemObjTpRecover::v42 | faite (doc 400) |
| 23 | Arme rare trouvée : pas de grind | Objets | 289 | 8C219200 item_drop_create_rare_item | faite (doc 401) |
| 24 | Arme rare trouvée toujours non identifiée | Objets | 289 | 8C219594 item_drop_set_unidentified_flag | faite (doc 401) |
| 25 | Rares vendus 10 mésètes (non identifiée : 1) | Objets | 290 | 8C164128 entity_item_get_price (vente seule) | faite (doc 402) |
| 26 | Invincibilité du mag : 900 images au plus | Objets | 291 | 8C07DD04 mag_invincibility_start | faite (doc 403) |
| 27 | Mag, « PV bas » : PV < 10 % et coup ≥ 20 % des PV max | Objets | 291 | 8C07E398 mag_check_activation_triggers | faite (doc 403) |
| 28 | Limite des matériaux : 250 humains, 150 autres | Objets | 298 | 8C1C93B8 item_test_usage_flags (copie ext179), 8C258C80 TItemObjStatusUp::v42, 8C028EF8 player_can_use_tool | faite (doc 413) |
| 29 | Réanimation hors quête, sur le terrain : moitié des PV, PT inchangés, 4 difficultés | Objets | 325 | 8C02C998 player_revive_restore_hp, 8C029A04 player_reset_after_reload | faite (doc 444) |
| 30 | Choc reçu d'un ennemi : 75 % − ETH, tous les joueurs, 300 images, hors ligne | Lieux (prêtée par Objets) | 353 | 8C047E80 (mot 8C048728), 8C046F74 | faite (doc 463) |
| 31 | Monuments (Forêt 2, Grottes 2, Mines 2) actifs sans attendre Vol Opt, hors ligne | Objets | 403 | 8C0F213C TOMonumentAncient02_run_task (mot 8C0F21B0) | faite (doc 503) |
| 36 | Coup critique d'un joueur : chance sur 500 dans les quatre difficultés, hors ligne | Objets | 431 | 8C0477B8 take_physical_damage | faite (doc 551) |
| 37 | Invincibilité après un coup léger, en ligne : 60, 60, 30, 1 pas selon la difficulté | Objets | 431 | 8C1EEA7C player_phase_minor_hit_enter | faite (doc 551) |
| 38 | Resta : puissance + MST / 2 du lanceur, hors ligne | Objets | 432 | 8C0B965C TTecResta_on_hit_target (mot 8C271720) | faite (doc 552) |
| 39 | Rayon de 60 pour Deband, Shifta, Resta et Anti, à tous les niveaux, hors ligne (`--equilibrage gc`) | Objets | 433 | 8C0B99C0, 8C0B0AC8, 8C0BAEFC, 8C0ACC90 (init_params), 8C0D98CC curseur | faite (doc 553) |
| 40 | Anti : états soignés selon son niveau, hors ligne | Objets | 432 | 8C0ACA28 TTecAnti_on_hit_target (mot 8C2712E8) | faite (doc 552) |
| 41 | Megid d'un joueur arrêtée par la première cible, sauf gain de Megid (arme, FOnewearl), hors ligne (`--equilibrage gc`) | Objets | 434 | 8C0B59A4 TTecMegid_on_hit_target (mot 8C2715A8) | faite (doc 554) |
| 42 | Portée × 2 de classe (FOmarl, FOnewearl, FOmar), avec la règle 39 (`--equilibrage gc`) | Objets | 433 | 8C0B99C0, 8C0B0AC8, 8C0BAEFC, 8C0ACC90, 8C0D98CC | faite (doc 553) |
| 43 | Techniques interdites à une classe : plus lançables, même apprises, hors ligne (`--equilibrage gc`) | Objets | 435 | 8C1ECE98 player_tech_cast_conditions_met, 8C1ACC6C palette, 8C0DAFF4 curseur | faite (doc 555) |

## Limites

- La zone 8C2B7D34 est classée « hypothèse » au doc 40 de decomp. Les vidages la montrent nulle en jeu ; aucun mot n'y
  pointe. Si un jour une règle se comporte mal sans raison, regarder d'abord si le jeu y écrit.
- Le mot 8C2B7D60, au milieu du bloc, est pris par la règle 28 (doc 413) : les numéros 32 à 35 sont refusés.
- Le bloc n'existe que si l'extension est chargée. Sans elle, aucun code ne le lit.

## Essai dans Flycast (2026-12-21)

Image de la phase 250, Labo en jeu (étage 0) : les huit mots 8C2B7D40..8C2B7D5C valent `01010101`. Le talon a posé le bloc, et rien ne l'écrase jusqu'au jeu.

Contrôle de la zone (demande de la coordination ; decomp doc 40 la classe « hypothèse »). Même image, sans `--regle-off`.
Le banc fait un changement d'étage (Labo → étage 1, Temple de l'épisode 2), puis un combat : 18 ennemis au départ, 12 après,
donc 6 tués. Les 32 octets valent toujours 01 après le chargement et après le combat. À refaire après une quête, une mort et un
retour en ville (ligne dans `docs/TODO-essais.md`).

Second contrôle (image des phases 251 à 255) : les 32 octets valent toujours 01 après une mort du joueur et le retour à Pioneer 2.
