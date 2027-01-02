# Journal — pso-v2-ep2

## 2026-12-12 — Mise en place, phases 141–149 (côté DC dans pso-v2-decomp)

- Dépôt créé, disque GC extrait, export Ghidra GC, appariement GC ↔ DC, convertisseurs F1 à F8 (voir
  `docs/00-plan.md` et `git log`).
- Côté DC, les phases 140 et 142 à 149 ont été faites dans pso-v2-decomp (son `docs/journal.md`).

## 2026-12-12 — Déplacement du côté DC dans ce dépôt (phase 150)

Demande de l'utilisateur : « J'aimerais que toute la partie import de l'épisode 2 soit dans un autre dépôt
[...] Decomp reste dédié à la décompilation du jeu. »
- Copiés de pso-v2-decomp (commit `d09f6d5f`) : `tools/dc/` (10 outils + `ext_stub.s`), `ext/`,
  `analysis/zone-floor-index.csv`, `docs/dc/` (244, 245, 247–251, 253, 254, et `252-place-cdr.md` tiré de
  la doc 252), `specs/` des phases 140 et 142–149. Restent dans decomp : relink A et table des pointeurs.
- Chemins : chaque outil distingue `ROOT` (pso-v2-decomp, par le lien `decomp/` : preuves, `symbols/`,
  `build/`) et `EP2`/`HERE` (ce dépôt : `ext/`, outils voisins, `analysis/`). Docs : chemins réécrits.
- Contrôle (`../scratch/p150/verify.sh`) : voir ci-dessous.
  Deux passes (avant et après la réécriture des textes d'aide des outils), même résultat :
  zone144 `61f58180…`, enemy145 `4eb2cd8f…`, weapon146 `5c62518f…`, space147 `8e46096c…`, zones148 `20496674…`,
  GDI de base `b7a56546…`, GDI de démonstration `0a84b6ea…` (piste 3), paquet demo142 `9737a99b…` : **identiques**.
  `relocate.py inventory --check` identique (seul l'en-tête du CSV a changé de chemin). Relink A `cf11fa9e…` identique.

## 2026-12-12 — Première zone de l'épisode II sur le DC (phase 152, Z4 lot 1)

- Carte : `map_jungle04_00` du GC (seule des trois cartes libres avec des placements hors ligne), convertie par F7.
  Zone **0x12** (remplace la copie du Temple de la phase 148), tampon `d.rel` 0xE0000 (estimé 819 040).
- `relocate.py` : entrées `words` avec `"&symbole"` (option ; sans elle, mêmes octets). `ext/zone152/` : init de
  zone (lumière GC 0x1A/0x4A), tables de création (Temple + 0x0002, 0x000E, Dolmolm), musique `jungle.adx`
  (mot `8C336874`), sons du Dolmolm joués directement (ids 0x30044..0x30049 de `SE_JUNGLE.MLT`).
- Placements GC : 112 objets sur 254 (boîtes, téléporteurs remplacés ; herbe, rochers, pièges, porte retirés),
  69 ennemis (Gibbon → Evil Shark/Hildebear, Merillia → Dolmolm, Gee → Grass Assassin, Stelth → Sinow Beat,
  Gibbles → Chaos Bringer), 29 événements GC gardés.
- `tools/dc/zone152.py build` : GDI `pso/scratch/p152/gdi/`, piste 3 `ab55a6e1…` ; deux constructions, mêmes sha1.
  Budget (mesuré) : tas 3,11 Mo, VRAM 2,03 Mo, RAM son 0x1F08A0 (au-dessus de toute MLT du disque : à surveiller).
- Contrôle `../scratch/p150/verify.sh` : zone144, enemy145, weapon146, space147, zones148, GDI de base et de
  démonstration **identiques**. Essai Flycast et console : l'utilisateur. Doc : `docs/dc/255-zone-ep2-1.md`.

## 2026-12-12 — Étude de la RAM (phase 151) et mouvements 0x2001 (phase 153)

_Entrée écrite après coup, le 2026-12-20, d'après les commits et les docs._
- Phase 151, à la demande de l'utilisateur (« regarde si la différence de RAM pourrait avoir un vrai impact ») : étude
  sans image. Seuls les Fonds marins bloquent ; la RAM son est coûteuse ; la VRAM n'est pas un problème.
- Phase 153 : mouvements NJM 0x2001 et 0x2005 (quaternions) et caméras lus et écrits ; aller-retour identique à l'octet
  (DC 1 466, GC 4 551). `jungle01` et `seabed01/02` se convertissent.
- L'estimateur du tampon `d.rel` surestimait : corrigé, il tombe juste sur 5 vidages. Chiffres de la RAM remesurés.
- Docs : `docs/11-etude-ram.md`, `docs/09-cartes.md` §10. Outils : `tools/study/`.

## 2026-12-12 — Vrais ennemis de l'épisode II dans la Montagne (phase 154, Z4 lot 2)

Demande de l'utilisateur : importer les ennemis au lieu de les remplacer par ceux de l'Ep1.
- Lot A (worktree, `ext/enemy154a/`, `docs/dc/256a-gibbon.md`) : Ul / Zol Gibbon (0xD7), Gibbles (0xD8).
  Lot B (worktree, `ext/enemy154b/`, `docs/dc/256b-merillia-gee-berill.md`) : Merillia / Meriltas (0xD5), Gee
  (0xD9), Sinow Berill / Spigell (0xD4). Classes réécrites en C++ mwshc, essais qemu-sh4 (35, 40, 30, 36 cas).
- Intégration (`tools/dc/zone154.py`, `ext/zone154/`) : une table de création commune, les deux lots liés, BattleParam
  GC des deux lots ; les 69 ennemis du jeu GC hors ligne à leur vrai type, paramètres GC gardés (Gee en l'air).
  Plus de Dolmolm dans la zone 0x12 (il reste à la zone 16). Extension 98 560 + 2 560 octets.
- **RAM son (mesuré)** : 0x1EBEC0..0x1FFFC0 est pris par 5 anneaux de flux ADX (`mwSndOpenPort` du SDK, 23 vidages).
  La phase 152 et les démos des lots débordaient dessus. MLT commune : sons des ennemis de l'épisode I du Temple →
  un muet partagé (623 472 octets libérés), effet commun 0x30043 gardé, lots en 0x30050.. et 0x30060.., sons
  entiers à 11 025 Hz. Fin AICA 0x172040, marge 499 328. Docs 10, 11 et 255 corrigés.
- Budget (mesuré, modèle de docs/11) : tas 3,58 Mo (marge 149 748 avec la réserve), VRAM 2,28 Mo (marge 671 200).
- GDI `pso/scratch/p154/gdi/`, piste 3 `6cbffc19…` ; deux constructions, mêmes sha1. GDI de démo des lots supprimés.
- Contrôle `../scratch/p150/verify.sh` : zone144, enemy145, weapon146, space147, zones148, GDI de base et de
  démonstration, zone152 `ab55a6e1…` **identiques**. Selftests `enemy154a`, `enemy154b`, `zone152`, `zone154` : OK.
  Essai Flycast et console : l'utilisateur. Doc : `docs/dc/256-ennemis-ep2-2.md`.

## 2026-12-13 — Progression partagée multijoueur → solo (phase 155, I6)

Demande de l'utilisateur : « ce qui est débloqué en multijoueur (quêtes et accès aux zones supérieures) doit
s'appliquer également au solo. »
- **Drapeaux (mesuré)** : un seul tableau `quest_flags` (8C4EC1E0, 4 difficultés × 0x80 octets) pour les deux modes,
  sauvé dans `char_file_part2` + 0x44. En ligne (séquence 16), `quest_flags_save_to_char_file` sort, la sauvegarde
  en ligne écrit la fiche telle quelle et le retour au salon recharge l'ancienne copie : **rien n'est jamais sauvé**.
- Le téléporteur principal lit 0x17/0x20/0x2A en ligne, 0x18/0x21/0x30 hors ligne (comptes rendus au Principal,
  lus dans `map_city_off_e.bin` ; entrée des Ruines). Quêtes hors ligne (8C22F250) et difficultés (8C0EC750)
  dépendent des mêmes drapeaux. La liste des quêtes en ligne vient du serveur.
- Solution : `ext/progress155/` (576 octets, mot 8C2F91F0 de la table des sous-commandes). Chaque 6x75 posée par ce
  client en ligne, hors défi et bataille, recopie 18 drapeaux de progression dans la fiche, plus 0x17→0x18,
  0x20→0x21, 0x2A→0x30. Format de sauvegarde inchangé ; le serveur ne reçoit pas ces drapeaux (61/98 du DC v2).
- `tools/dc/progress155.py` : essai `qemu-sh4` 15/15, GDI `pso/scratch/p155/gdi/`, piste 3 `efe3315d…` ; deux
  constructions, même sha1. Aucun outil partagé modifié (pas de `verify.sh`). Essai Flycast et console :
  l'utilisateur. Doc : `docs/dc/257-progression-1.md`.

## 2026-12-13 — Progression partagée en patch SH-4 (phase 156, I6)

Demande de l'utilisateur : « Est-ce qu'on serait capables d'en faire un patch sh4 ? », puis « Oui » à un patch
newserv et à un exécutable patché sans extension.
- **Même code** que la phase 155 (`progress155.cpp`, inchangé), lié en **8C296E00..8C297024** (548 octets) : zone
  libre de l'exécutable, après les trampolines newserv (8C296BA0..8C296BCB) et le talon d'extension
  (8C296D00..8C296DDC). Zéros sur le disque et dans `pso-ram.bin`, aucun pointeur. Comparé au lien en 8CF80000 :
  4 mots différents, tous des adresses internes décalées. Un mot du jeu : 8C2F91F0 = 8C296F94.
- **Patch newserv** : `patches/newserv/ProgressionOnlineToOffline.s`, **2OEF** seulement (mot `Drea` en 8C2F3738 :
  la version de l'EP ; pas d'exécutable des autres versions). Notre chargeur (`tools/dc/newserv_patch.py`) :
  garde, mot de table d'origine ou déjà le nôtre, zone vide ou déjà la nôtre, copie, `ocbwb`, mot en dernier ;
  idempotent. L'assembleur de newserv (action CLI, pas le serveur) produit le même code B2 (684 octets).
- **Exécutable patché** : `tools/dc/progress156.py build`, GDI `pso/scratch/p156/gdi/`, piste 3 `e89cfc90…` ;
  exécutable relu = `dp_address.dec` + 514 octets de code + 3 du mot de table + 3 du mot GD-ROM. Deux
  constructions, même sha1.
- `qemu-sh4` : chargeur 6/6 ; les 15 cas de la phase 155 sur le code installé par le patch newserv et sur
  l'exécutable lu dans le GDI : 15/15 et 15/15 (contre-épreuve sans le mot de table : 10/15). Aucun outil partagé
  modifié. Essai serveur, solo sur disque non moddé, Flycast et console : l'utilisateur. Doc :
  `docs/dc/258-patch-progression.md`.

## 2026-12-13 — Connexion rapide (phase 157, I7)

Demande de l'utilisateur : « permettre de passer l'écran de sélection de connexion. En gros une fois qu'on
sélectionne le multijoueur, les deux écrans suivants sont acceptés tout de suite et ça utilise une des deux
connexions par défaut. »
- **Écrans** (preuves mwshc, textes lus dans `pso-ram.bin`) : « en ligne » → `TAdOnlineFeeNotice` (avis des
  frais, Oui/Non) → `TAdServerNotice` mode 1 (avis du serveur PSO, A) → `TAdIspSelect` (« Select an ISP. »,
  ISP1/ISP2, puis « Is this ISP OK? ») → `TAdServerRules` (Oui/Non) → numérotation. Les écrans intermédiaires
  (`TAdLoginPassword`, `TAdIspPassword`, `TAdHunLicence`, `TAdSerialEntry`) passent dans leur constructeur.
  Avec l'adaptateur haut débit, le choix du FAI est déjà sauté par le jeu.
- **Connexions** : les deux réglages FAI de la flash (`ntInf`, navigateur), lus par `network_config_init`.
  Acceptée si identifiant non vide et un numéro ; `isp_config_select_entry` recopie l'entrée dans l'entrée 2.
- **Patch** (`ext/connect157/connect157.cpp`, 336 octets en 8C297040, après la phase 156) : un mot de pool par
  écran (8C1E5E58, 8C23D304, 8C23DDB4 ; 8C260FA0 pour les règles, en option). Nos fonctions posent l'état
  « validé » du jeu, ou appellent la fonction d'origine (repli : FAI choisi incomplet, aucune connexion, mode 0).
  `--connexion 1|2` écrit un mot (8C29718C).
- `tools/dc/connect157.py` : GDI `pso/scratch/p157/gdi/` (connexion 1, avec la phase 156), piste 3 `d6eab4bc…` ;
  exécutable relu = attendu (832 octets en 63 plages) ; deux constructions, même sha1. `qemu-sh4` : 16 réglages
  OK, contre-épreuves OK, GDI 18/18 et 15/15 (156). Aucun outil partagé modifié. Essai Flycast et console :
  l'utilisateur. Doc : `docs/dc/259-connexion-rapide.md`.

## 2026-12-13 — Phase 157 : les règles du serveur passées aussi par défaut

Précision de l'utilisateur : « En gros on lance la connexion dès qu'on choisit le multijoueur ». Les écrans par
défaut de `tools/dc/connect157.py` deviennent `tout` (avis des frais, avis du serveur, choix du FAI et sa
confirmation, règles du serveur). Selftest OK (16 réglages, 15/15 pour la phase 156, contre-épreuves). GDI refait
deux fois : piste 3 `3936a666…` (835 octets changés en 64 plages, attendus).

## 2026-12-19 — Suite de tests de la V2 et des patchs (phase 158)

- `tests/` : 203 tests (données, code sous `qemu-sh4`, images et mémoire), lanceur `tests/run.py` (`--slow`, `-j`).
- Deux défauts trouvés et corrigés : IP.BIN effacé par `gdi_build.py` (cartes Ultime), drapeau 0x28 oublié
  (155, 156, newserv). GDI base, demo142, 155, 156, 157 et patch newserv refaits ; sha1 dans `docs/dc/260-tests-v2.md`.

## 2026-12-19 — Cadres de fenêtres arrondis (phase 159, I8)

Demande de l'utilisateur : étude des différences V2 / Ep1&2 (`docs/12-differences-et-candidats.md`), puis « Oui » à un
GDI de test avec les cadres arrondis.
- `tools/dc/ui159.py` : cadre GC dans les textures 1 et 10 de `F256_HYOUJI.PRS`, `F128_SHOPWINDOW.PVP` porté à 256
  couleurs, un octet de code (8C0DB44C, banque de la texture 1). Pas d'extension.
- GDI `pso/scratch/p159/gdi/`, piste 3 `288df134…`, relu. `tests/test_ui159.py` : 5 tests. Essai Flycast et console :
  l'utilisateur. Doc : `docs/dc/261-ui-arrondie.md`.
- Essai dans Flycast sur écran virtuel, par l'agent : menus, objets et boutique d'armes corrects (doc 261).

## 2026-12-19 — Comparaison à l'original et invariants (phase 160, lots 0 et 1)

- `run.py --image … --changements …` : compare 14 401 fonctions à l'original en moins de 10 s (12 processus), vérifie 16
  invariants, et liste ce que les essais n'ont pas vu. Moteur SH-4 écrit pour cela, contrôlé contre qemu.
- Recensement : 15 119 fonctions, 48,6 % bien testées, 46,7 % en partie, 4,7 % à préparer.
- demo142, 155, 156 et 157 passent avec leur manifeste. La suite compte 226 tests, 0 échec.
- Trouvé : la « zone libre » des patchs est lue par le dictionnaire japonais ; aucun effet vu sur 3 180 conversions.
- Doc : `docs/dc/262-invariants-1.md`.

## 2026-12-19 — Invariants de la sauvegarde et de la progression (phase 160, lot 4)

- 16 règles de plus, jouées sur les vraies fonctions avec une fausse carte mémoire. L'original et les patchs demo142,
  155, 156 et 157 les respectent. Suite : 231 tests, 0 échec, 3 sautés (disque GC absent du worktree).
- Faits d'origine notés : 0 meseta porté dans le fichier en ligne ; hors ligne, écriture forcée au sixième refus ;
  somme partielle du fichier Guild Card. Doc : `docs/dc/263-invariants-sauvegarde.md`.
- Montagne (phase 154) essayée dans Flycast par l'agent : les cinq familles fonctionnent, mais l'image plante (boîtes). Quatre défauts mesurés, causes trouvées, non corrigés (docs/dc/256 §8).

## 2026-12-19 — Le jeu piloté dans Flycast (phase 160, lot 9)

- `tests/jeu/` : Flycast sur écran virtuel, commandé par son Lua intégré. 92 visites de zones par disque, sans patch et
  avec 156 + 157 : aucune panne, aucun écart. Ruines 3 en Ultimate : bon décor dans les 3 variantes.
- Incident : `Enable = no` ne coupe pas le modem émulé. Un essai a joint un serveur public avec la console enregistrée.
  Depuis : espace réseau vide, et identité inventée pour tous les essais. Doc : `docs/dc/265-jeu-pilote.md`.
- En ligne, contre un newserv local isolé : connexion rapide sans aucun bouton ; Dragon vaincu en Hard, puis Grottes
  ouvertes hors ligne, avec le disque 156 comme avec le patch newserv. Sans patch : rien n'est gardé.

## 2026-12-19 — Montagne corrigée, avec l'interface arrondie (phase 161)

Demande de l'utilisateur : « Oui » à une image corrigée.
- Quatre défauts corrigés (caisses, tampon translucide, étage du joueur, nom sous le viseur) : `ext/zone161/`.
- GDI `pso/scratch/p161/gdi/`, piste 3 `9d5ceb70…`, relu. Suite : 236 tests, 0 échec.
- Flycast, sans contournement : 12 vagues, caisses, aller-retour en ville, aucun redémarrage. Console à essayer.
- Doc : `docs/dc/264-montagne-corrigee.md`.

## 2026-12-19 — Boss et annulation dans Flycast (phase 160, suite du lot 9)

- `tests/jeu/boss.py` : Dragon, De Rol Le, Vol Opt, Dark Falz (trois formes) jusqu'au drapeau de victoire, avec et sans
  patchs. Les points de vie sont mis à 0 par l'essai ; pas de coups réels.
- En ligne en Hard avec 156 : les quatre zones ouvertes hors ligne ensuite. Sans patch : Forêt seule.
- B pendant la numérotation : retour au titre, pas de rappel par le patch 157, reconnexion possible.
- Doc : `docs/dc/265-jeu-pilote.md` §7 et §8.

## 2026-12-19 — Menus et gameplay d'Ep1&2 (phase 162, étude)

- Trouvé : la fenêtre de cible GameCube remplit une jauge de PV de l'ennemi, puis la cache. Reprise facile sur DC.
- Les menus nouveaux (échange, blocage, réponse automatique, tableau) ne servent qu'à plusieurs. Le reste existe déjà.
- Gameplay : un bonus faible n'écrase pas un bonus fort ; Jellen et Zalure plus forts. Étude partielle.
- Doc : `docs/13-menus-et-gameplay.md`. Rien de construit.

## 2026-12-19 — Partie à deux dans Flycast (phase 160, suite du lot 9)

- `tests/jeu/multi.py` : deux consoles inventées dans la même équipe, newserv local isolé.
- Avec 156 : rejoindre un joueur avancé n'écrit rien dans la fiche ; un boss ne compte que pour les présents.
- Effet à connaître : on peut avoir les Mines hors ligne sans les Grottes. Doc : `docs/dc/265-jeu-pilote.md` §9.

## 2026-12-19 — Objets de la Montagne (phase 163)

Demande de l'utilisateur : « Oui » à l'étape 2 (porte, clé, pièges, caisses, anneau de soin).
- `ext/zone163/`, `tools/dc/zone163.py` : 10 types d'objets GC, 4 classes DC réutilisées, 6 sons.
- Trois pannes trouvées dans Flycast et corrigées : liste de textures absente, défilement de texture qui écrasait la
  mémoire, fumée des nids sans effet.
- GDI `pso/scratch/p163/gdi/`, piste 3 `6ab0361f…`, relu. Suite : 249 tests, 0 échec. Image 161 refaite à l'identique.
- Doc : `docs/dc/266-montagne-objets.md`. Console et sons à essayer.

## 2026-12-19 — Fin du lot 9 (phase 160)

- Extension 155 : en ligne puis hors ligne, même fiche et mêmes zones que le patch 156.
- Console sans connexion réglée, ou avec la 2 seule : la connexion rapide (157) rend bien la main aux écrans normaux.
- Doc : `docs/dc/265-jeu-pilote.md` §7 et §10.

## 2026-12-19 — Lots 3 et 5 : objets et réseau (phase 160)

- 43 règles de plus, 75 en tout, chacune avec une mutation témoin vue.
- Bogues d'origine trouvés : place de banque perdue après un retrait par une quête (8C15BAA0) ; interrupteurs C0 à FF
  de l'étage 17 faux chez un joueur qui arrive (8C01ACFC) ; bornes signées de 6x0A et 6x5F.
- Une commande réseau inconnue coupe la connexion ; une sous-commande inconnue est ignorée.
- Docs : `docs/dc/271-invariants-objets.md`, `docs/dc/272-invariants-reseau.md`.

## 2026-12-19 — Les quatre parcours de la Montagne (phase 164)

Demande de l'utilisateur : « Oui » aux autres parcours, puis « continue les intégrations sans m'attendre ».
- `tools/dc/zone164.py` : deux cartes, quatre jeux de placements GC, un étage chacun, un guide en ville.
- Vu dans Flycast : guide, portes, interrupteurs, minuterie, cible, sorties. Pas de fuite de mémoire vue.
- GDI `pso/scratch/p164/gdi/`, piste 3 `9586f549…`. Image 163 refaite à l'identique. Doc : `docs/dc/267-montagne-parcours.md`.

## 2026-12-19 — Rochers et herbe de la Montagne (phase 165)

- Les rochers barrent des passages jusqu'à la fin d'une vague : sans eux, la Montagne s'ouvrait trop tôt.
- `ext/zone165/rocks165.cpp`, `tools/dc/zone165.py`. `zone163.py` accepte plusieurs sources et une autre table.
- Vu dans Flycast : passage fermé, rochers brisés par une vague et par une cible, passage ouvert.
- GDI `pso/scratch/p165/gdi/`, piste 3 `4ee6ccf6…`. Image 164 refaite à l'identique. Doc : `docs/dc/268-montagne-rochers.md`.

## 2026-12-19 — À trois, départ du meneur (phase 160, lot 9)

- `tests/jeu/multi.py --depart` : la console du meneur s'éteint pendant le combat du Dragon. Les deux autres ont le même
  nouveau meneur, finissent le combat et ont la victoire dans leur fiche (156 ; non relue hors ligne). Doc : `docs/dc/265-jeu-pilote.md` §9.

## 2026-12-19 — Jungle Nord et Centre de contrôle (phase 166)

Demande de l'utilisateur : « N'attends pas mon signal pour continuer ».
- `tools/dc/zone166.py` : deux cartes GC et six parcours de plus, guide à deux niveaux, lumière par carte.
- Défaut du convertisseur corrigé (`tools/convert/maps.py`) : le premier bloc de chaque `.rel` de carte était perdu, sur
  toutes nos cartes. Au Centre de contrôle, il bloquait le jeu.
- Vu dans Flycast : les six parcours, leurs ennemis, portes et sorties ; la Montagne marche toujours.
- GDI `pso/scratch/p166/gdi/`, piste 3 `9b2094ca…`. Doc : `docs/dc/269-jungle-nord-cca.md`.

## 2026-12-19 — Lot 2 : combat (phase 160)

- 34 règles de plus, 109 en tout.
- Vu dans l'original : Foie, RaFoie, RaZonde et Megid sont plus faibles au niveau 16 qu'au 15 ; une cible disparue peut
  bloquer les cibles suivantes d'un coup. Doc : `docs/dc/270-invariants-combat.md`.

## 2026-12-19 — Lot 7 : moteur, ennemis, cartes (phase 160)

- 21 règles de plus, 130 en tout ; 264 classes sur 264 naissent, vivent et meurent sans fuite.
- Bogue d'origine utile à connaître : la recherche du sol rend le dernier sol de la liste, pas le plus proche (8C011B94).
- Doc : `docs/dc/274-invariants-moteur.md`.

## 2026-12-19 — Lot 6 : quêtes (phase 160)

- 17 règles de plus, 147 en tout ; les 21 quêtes du disque jouées à blanc jusqu'à leur réussite, mémoire rendue.
- Doc : `docs/dc/273-invariants-quetes.md`.

## 2026-12-20 — Lots 8 et 10 : menus et mutations (phase 160)

- 14 règles pour les menus, 8 de plus pour la sauvegarde : 169 en tout. Docs : `docs/dc/275-invariants-menus.md`, `276-mutations.md`.
- Campagne : 80,7 % des mutations vues ; menus 70,3 % et sauvegarde 73,8 %, les plus faibles.
- Bogues d'origine : menu créé deux fois (numéro de série), fichier illisible relu sans fin, compteur de sauvegardes décalé.

## 2026-12-20 — Jungle Est et Côte (phase 167)

- `tools/dc/zone167.py` : deux cartes GC et six parcours dans une deuxième quête, ajoutée au menu de la guilde.
- Mericarol et Gi Gue portés et vus en combat dans Flycast. Bois flotté de la Côte.
- Ennemis chargés selon la carte : la Jungle Nord passe de 301 à 512 Ko libres. Jungle Est : 133 Ko, la plus juste.
- GDI `pso/scratch/p167/gdi/`, piste 3 `ced3a4d4…`. Doc : `docs/dc/279-jungle-est-cote.md`.

## 2026-12-20 — Gal Gryphon (phase 168)

- `tools/dc/zone168.py` : boss et arène GC, variante 6 de la zone 0x12, choisis par le garde de la deuxième quête.
- Vu dans Flycast : démo d'entrée, attaques, mort, sortie. 579 Ko libres au plus bas, tout est rendu en ville.
- Défaut trouvé dans les images 152 à 167 : `SCENE` dépasse 712 entrées, des cartes versus sont perdues. Corrigé ici.
- GDI `pso/scratch/p168/gdi/`, piste 3 `ce0f7140…`. Doc : `docs/dc/281-arene-gryphon.md`.

## 2026-12-20 — Objets manquants et radar (phase 169)

- `tools/dc/zone169.py` : grande porte du Centre de contrôle, brouillard à interrupteur, repères du radar.
- Radar vide dans toutes les zones Ep2, signalé par l'utilisateur : rayon écrit à 0 par `convert_rrel`. Corrigé, vu partout.
- Interface et sabre invisibles à la Jungle Est 1 (liste transparente pleine) : le décor hors de l'écran n'est plus envoyé.
- Boîte des rochers de la phase 165 mal dimensionnée : corrigée.
- GDI `pso/scratch/p169/gdi/`, piste 3 `dec94584…`. Docs : `docs/dc/282-objets-169.md`, `283-decor-hors-ecran.md`.
- Suite : 368 tests distincts, 0 échec, 17 sautés.

## 2026-12-20 — Interface de combat GC (phase 171)

- `ext/ui171/`, `tools/dc/ui171.py`, `tools/dc/zone171.py` : plaques du joueur et des coéquipiers, palette d'actions, radar,
  barres des menus.
- Vu dans Flycast, seul et à deux consoles. VRAM : 36 864 octets de moins.
- GDI `pso/scratch/p171ui/gdi/`, piste 3 `9075f372…`. Doc : `docs/dc/284-interface-combat-gc.md`.

## 2026-12-20 — PNJ équipiers (phase 170)

Demande de l'utilisateur : réappliquer les patchs de PSO solo enhancement, et en ajouter pour les PNJ.

- `tools/dc/npc170.py` : quatre patchs du fork appliqués au disque ; nouveautés : réserve refaite en ville, le PNJ ranime le
  joueur (3 atomiseurs lunaires), mates et fluids malgré un état. Aussi en patch newserv (`NpcCompanions.s`).
- Vu dans Flycast avec un newserv local : disque, patch newserv, et témoin d'origine.
- Trouvé : la zone libre contient des pages que le jeu lit à l'initialisation de la saisie japonaise ; leurs débuts
  doivent rester à zéro.
- GDI `pso/scratch/p170/gdi/`, piste 3 `533592b3…`. Doc : `docs/dc/290-pnj.md`.

## 2026-12-20 — Ce qui ralentit le jeu : outil de mesure (phase 180, lot 1)

Demande de l'utilisateur : lancer le lot 1 ; le jeu ralentit sur une vraie Dreamcast ; étudier aussi un compilateur plus récent.

- `tools/dc/chrono180.py` : temps du processeur, de la puce graphique et images perdues, à l'écran.
- Ralentissement non reproduit dans Flycast. Sur le banc, Mines avec 3 PNJ et 9 monstres : environ 26 ms sur 33, hors son et
  réseau. Le processeur est le premier suspect ; la console doit trancher.
- Compilateur : 1 % de la logique à source égale. Réécrire le test des murs : 5 à 7 %.
- GDI `pso/scratch/p180/gdi/`, piste 3 `76d669a1…`. Doc : `docs/dc/300-chrono.md`.

## 2026-12-20 — Scènes de référence et filet (phase 180, lots 2 et 3)

Demande de l'utilisateur : lancer les lots 2 et 3 pendant l'essai sur console.

- 21 scènes (ville, 4 zones, Dragon ; 0, 1 ou 3 PNJ), rejouées sans erreur. Les copies du lot 1 étaient incohérentes : corrigé.
- `tests/profil.py`, `tests/jumeaux.py`, `tests/test_code_jumeaux.py`. 149 instructions abîmées sur 156 vues par l'ombre.
- Correction du lot 1 : les versions réécrites du test des murs ne sont pas identiques au bit près.
- Aux Ruines avec 3 PNJ, 61 % de la logique sert aux PNJ à chercher leur chemin. Candidat du lot 4.
- Doc : `docs/dc/301-filet.md`.

## 2026-12-20 — Test des murs plus rapide (phase 180, lot 4)

Demande de l'utilisateur : lancer le lot 4 sans attendre les chiffres de la console.

- `csn_vector_test_cell_polys` réécrite sur place. Même jeu au bit près sur les 21 scènes.
- Ruines, foule, 3 PNJ : logique simulée de 13,1 à 8,3 ms. Ailleurs : 0 à 10 % de l'image.
- Défaut évité : le jeu donne un rayon faux à la porte du salon. Le rejet par cercle l'aurait rendue traversable.
- Doc : `docs/dc/302-murs.md`.

## 2026-12-20 — Décor de l'arène du Gal Gryphon (phase 172)

- `ext/arena172/`, `tools/dc/zone172.py` : herbe, dalles, piliers et vent du GC ; les attaques du boss les emportent.
- Plantage trouvé et corrigé pendant l'essai : un nœud sans modèle doit garder son bit « caché ».
- GDI `pso/scratch/p172/gdi/`, piste 3 `85ed088d…`. Doc : `docs/dc/285-decor-arene-gryphon.md`.

## 2026-12-20 — Numéro de version « V2.5 » (phase 181)

Demande de l'utilisateur : une version de newserv qui corresponde à notre modification.

- Le disque annonce 0x2A au lieu de 0x26 (un octet). newserv, branche locale `feature/dc-v25`, le sépare des disques d'origine.
- Essayé à trois consoles, dans les deux sens. Un newserv sans la branche le déconnecte.
- Ensuite, à sa demande : option `ClientCustomizationOnly` dans newserv, pour les quêtes réservées à la V2.5. Un disque
  d'origine ne peut ni les voir, ni les lancer, ni les télécharger, même par une demande truquée.
- Doc : `docs/dc/303-version.md`.

## 2026-12-20 — Barba Ray et son tunnel (phase 173)

- `ext/enemy173/` (boss, écrevisses, tentacules, rayon), `ext/arena173/` (tunnel, quai, téléporteur), `tools/dc/enemy173.py`,
  `tools/dc/zone173.py`. Variante 7 de la zone 0x12, étage 5. Docs 286 et 287.
- Essais Flycast : trois défauts que l'essai qemu ne voyait pas, corrigés.
  1. Téléporteur posé à 285 de haut : le jeu donne aux créations la fiche **+ 4 octets** (8C01D694).
  2. Jeu figé à l'arrivée des écrevisses : `TObject` a `prev` en +8 (en boucle) et `next` en +0xC (8C0330E4) ; la doublure de
     l'essai avait la même inversion. Elle suit maintenant le jeu.
  3. Polygones géants après le bris d'une articulation : les os 0x62.. portent les sommets d'autres surfaces. On cache les
     surfaces 1 + 2i et 2 + 2i, comme De Rol Le.
- Mesuré : combat de 60 entrées de script, coque, articulation et mort par de vrais coups de sabre ; tas rendu en ville
  identique (2 109 696 ; 160 octets de moins tant que le joueur est empoisonné) ; tas libre pendant le combat 1,26 Mo.
- `zone154.NO_SKY` : carte sans fichiers de ciel. `is_boss_area` (168) accepte les variantes 6 et 7.

## 2026-12-20 — Deux études mises par écrit : newserv et les quêtes du Labo

Données d'abord dans la discussion seulement ; l'utilisateur a demandé de les garder. Aucun code, aucun essai en jeu.
- `docs/14-newserv-contenu-ajoute.md` : ce que newserv accepte d'une Ver.2 avec du contenu ajouté, et ce qu'il faut
  adapter (zones, monstres, butin, objets).
- `docs/15-quetes-labo.md` : les 18 quêtes 5-1 à 8-3. Huit n'ont que des monstres déjà dans la Ver.2 ; 5-1 est la
  première à essayer.
- Journal complété pour les phases 151 et 153.

## 2026-12-20 — Étude du butin du Temple VR

Demande de l'utilisateur : les objets exclusifs à Ep1&2 de la première zone de l'épisode II, et s'ils sont portables.
Étude sans code ni essai en jeu : `docs/16-butin-temple.md`.
- 28 objets absents de la Ver.2 sur 135. Les répliques FLOWEN'S SWORD et DB's SWORD ne tombent qu'au Temple.
- Les plus simples : ces répliques et les cinq BARRIER. YAMATO, ASUKA, RED SCORPIO et MAHU ont un genre d'arme que la
  Ver.2 n'a pas.

## 2026-12-20 — Phase 174 : le Gol Dragon et son arène

Docs : `docs/dc/288-gol-dragon.md`, `docs/dc/289-arene-gol-dragon.md`, `docs/09-cartes.md` (grands triangles).
- Boss complet, copies comprises ; arène avec écrans, colonnes et salle de démo. Variante 8, étage 4.
- Trois défauts trouvés dans Flycast ou en relisant la table du GC :
  1. Copie née dans une phase quelconque : le boss restait sous terre. `TObjEnemy` ne pose pas sa phase.
  2. Pans du sol absents sous le joueur : grands triangles jetés par le DC. Sol recoupé à la conversion.
  3. Rangs enfants non réservés dans la table de création, **déjà dans la phase 173** : 47 pour Barba Ray, 5 ici.
- Suite complète : 454 tests, 0 échec, 17 sautés. Barba Ray et Gal Gryphon revérifiés sur la nouvelle image.
- Écarts : pas de synchro en ligne, écrans sans vidéo en direct, objet rare pris sur la ligne du Dragon.

## 2026-12-20 — DARK BRIDGE essayée dans Flycast

Demande de l'utilisateur. Résultat : `docs/dc/251-arme-gc-1.md` §7.
- Achat, équipement, modèle en main, dégâts, changement d'arme, sauvegarde et rechargement : bons.
- Sur un disque sans l'arme : « ???? », sans plantage.
- À éclaircir : l'arme est bien plus lumineuse que sa texture.
- Pour les essais : un joueur déplacé par l'outil garde son ancien numéro de salle (+0x32 en Forêt) ; sans le corriger,
  aucun monstre n'est visé.

## 2026-12-20 — Liste de tous les objets GC absents de la Ver.2

Demande de l'utilisateur. Résultat : `docs/17-objets-absents.md`, `analysis/objets-absents.tsv`, outil `tools/study/objets_absents.py`.
- 327 codes sans équivalent exact ; 97 tombent en butin rare dans une zone. Le Temple redonne les 28 objets de la doc 16.
- Fabriques d'armes : table 8049EFD8 ; d'outils : 8049F280. Combinaisons : 8011C290. Cadeaux : 8011C1D8.
- 38 objets restent sans source trouvée, anneaux et rang S non comptés.

## 2026-12-20 — Plan du choix de l'épisode

Demande de l'utilisateur : écrire le plan, à exécuter plus tard. Résultat : `docs/18-choix-episode.md`. Rien n'est programmé.
- Moyen : la table étage → zone des quêtes (8C4F2450), remplie en jeu libre, étages numérotés comme sur le GC.
- Point d'accroche : les rangs 0 et 15 de `offline_game_init_table` (8C313BE8). Le jeu en ligne a sa propre table.
- Le `SetDataTableOff.rel` du GC donne les noms des placements Ep2, mais il dépasse le tampon du DC (0x1800).
- Vu en lisant, pas essayé : après une quête Ep2 hors ligne, `quest_floor_maps_active` reste à 2 en jeu libre. Grottes 1
  mènerait alors au Centre de contrôle. Remède dans le plan, lot 5. Essai ajouté à `docs/TODO-essais.md`.

## 2026-12-20 — Phase 175 : le Temple, Alpha et Beta

Doc : `docs/dc/291-temple.md`. Troisième quête « Ep.II VR Temple » : quatre parcours, jusqu'au Barba Ray.
- Presque tout existait dans la Ver.2. Un seul objet porté : la porte à quatre lampes.
- Fiches de combat de l'épisode II et sons déplacés le temps de la visite, remis en ville.
- Trouvé en construisant : un échantillon de son partagé était copié six fois ; textures de la clé et du plafond absentes.
- Trouvé dans Flycast : d'un étage à un étage plus bas, le jeu prend le départ du retour. Étages réordonnés.
- Les zones Ep2 ont leur nom dans les téléporteurs.
- Construction : les cartes se convertissent quatre à la fois.
- Suite complète : 471 tests, 0 échec, 17 sautés. Console et sons : non vérifiés.

## 2026-12-20 — Étude : porter le jeu GameCube sur Dreamcast

Demande de l'utilisateur. Résultat : `docs/19-portage-gc-vers-dc.md`, outil `tools/study/portage_inverse.py`. Rien n'est programmé.
- Chemin retenu : source DC + différences du GC. Écartés : traduction du PowerPC, C de Ghidra recompilé.
- Le jeu GC touche la machine presque seulement par 525 fonctions du SDK ; la plupart des appels vont à Ninja, présent sur DC.
  Environ 88 fonctions appellent GX et 6 écrivent des sommets directement : à réécrire.
- Premier essai à faire : la vitesse des zones Ep2 sur une vraie console. Multijoueur local retiré (choix de l'utilisateur).

## 2026-12-20 — Inventaire des règles GameCube

Demande de l'utilisateur. Résultat : `docs/20-regles-gc.md`, outil `tools/study/regles_tables.py`. Rien n'est programmé.
- Trouvé en comparant : le disque n'a pas l'équilibrage du Ver.2 d'origine. L'Enhancement Pack change 117 armes sur 233, les
  plafonds de stats et le butin rare d'Ultimate. Gains par niveau et EXP : d'origine.
- `BattleParamEntry` est en petit-boutiste sur GC aussi.
- Petit et utile : rares permis en quête, bonus fort conservé, mesetas gardés à la mort, repos, tekker à 100 %.
- Bogue Ver.2 vu en lisant : Rabarta n'emploie jamais sa formule du niveau 16 et plus (8C0B7AF0).

## 2026-12-20 — Phase 182 : le Vaisseau, Alpha et Beta

Doc : `docs/dc/296-vaisseau.md`. Quatrième quête « Ep.II VR Spaceship » : quatre parcours, jusqu'au Gol Dragon.
- Un seul objet porté : la porte, avec le code de celle du Temple.
- Mémoire son trop petite de 183 Ko : doublons retirés, quatorze sons allégés. À écouter sur console.
- Trouvé dans Flycast : le boss devenait intouchable après un combat dans la Beta. Le jeu réserve les identifiants des enfants
  d'ennemis d'après le numéro d'étage. Corrigé pour toutes les quêtes Ep2 (`zone154.children`).
- Suite complète : 483 tests, 0 échec, 17 sautés. Console et sons : non vérifiés.

## 2026-12-20 — Phase 184 : la Tour

Doc : `docs/dc/298-tour.md`. Cinquième quête « Ep.II Control Tower » : East et West, dix niveaux, l'Epsilon au sommet.
- Le disque GC n'a pas de placements pour cette carte : ils viennent des quêtes officielles 223 et 224 (copie locale de newserv).
- Quatre monstres réécrits (Delbiter, Recobox, Epsilon, Ill Gill), plus le Del Lily, variante de la fleur du DC.
- Vu dans Flycast et corrigé : le Delbiter portait le nom du Chaos Bringer, sa classe parente.
- Il reste environ 30 Ko d'extension.
- Suite complète : 513 tests, 17 sautés ; un échec, une attente du test des noms de zones à mettre à jour, corrigée et relancée. Console et sons : non vérifiés.

## 2026-12-20 — Phase 176 : quatorze objets du Temple

Demande de l'utilisateur. Doc : `docs/dc/292-objets-temple.md`.
- FLOWEN'S SWORD ×4, DB's SWORD ×2, YASHA, KAMUI, cinq BARRIER, et DARK BRIDGE reprise dans la même extension.
- Boutiques : trois armes et deux BARRIER par arrivage, à tour de rôle. Tout vendre d'un coup vidait la liste du reste.
- DARK BRIDGE : sa couleur vive vient du mélange additif de son modèle GC. Des armes d'origine ont le même.
- Deux épées du GC ont les mêmes index globaux de texture : index neufs, sinon le jeu les partage.

## 2026-12-20 — Phase 177 : unités Cure/…

Doc : `docs/dc/293-unites-cure.md`.
- Les six unités du GC. Elles empêchent leur état ; elles ne soignent pas un état déjà là, malgré leur description (code GC relu).
- Six mots de la vtable du joueur, aucun détour. Essai réel avec une Poison Lily, et contre-épreuve avec une autre unité.
- Construction d'image : cartes converties en parallèle, même somme. Suite : fichiers longs découpés.

## 2026-12-20 — Phase 178 : YAMATO, ASUKA, RED SCORPIO, MAHU

Doc : `docs/dc/294-armes-genres-absents.md`.
- Trois genres GC absents de la Ver.2 : classes Dagger, Rifle et Slicer à la place, avec leurs animations et portées.
- Une arme sans couleur de photon ne doit pas désigner de nœud photon : le jeu le peint en noir (MAHU).
- Premier essai faux : le scénario n'équipait rien et les monstres mouraient aux poings. Il vérifie maintenant l'arme en main.

## 2026-12-20 — Phase 179 : combinaisons d'objets

Doc : `docs/dc/295-combinaisons.md`.
- Moola et Parts of EGG BLASTER. Leurs résultats (SUMMIT MOON, AURA FIELD, EGG BLASTER) existaient déjà en Ver.2.
- Table du GC recopiée pour ces deux outils et comparée à chaque construction. Aucune nouvelle commande réseau.
- Base passée de `zone174` à `zone175` : l'image contient le Temple et les objets.

## 2026-12-20 — Phase 183 : amplificateurs et MERGE

Doc : `docs/dc/297-merge.md`. Base passée à `zone184`.
- Trois outils et trois boucliers à modèle. Portée de Resta × 2, Barta et Zonde × 1,3 : mesurés dans Flycast.
- Trouvé en jeu : `extension.py` laissait la table de sauts d'un « switch » viser le code d'origine. La copie y retournait sans
  rien dire. Corrigé, avec un test ; une autre fonction était touchée (`item_test_usage_flags`), sans effet visible.
- Suite complète : 538 tests, 0 échec, 17 sautés. À deux joueurs et sur console : non vérifié.

## 2026-12-20 — Phase 185 : AddSlot et deux cadeaux

Doc : `docs/dc/299-addslot-cadeaux.md`. Le plan du Temple (doc 16 §4) est terminé.
- AddSlot, Easter Egg et Jack-O'-Lantern, essayés dans Flycast, gardés après redémarrage.
- Christmas Present laissé : ses neuf objets servent à des mags absents de la Ver.2.
- Piège : un même code change de sens entre les deux jeux (030E0B à 030E15). Le contrôle compare maintenant les noms.
- Suite complète : 540 tests, 0 échec, 17 sautés. À deux joueurs et sur console : non vérifié.

## 2026-12-20 — Répartition entre les sessions

Demande de l'utilisateur : une session pour les objets, une pour les lieux, puis les petites règles et les statistiques de
l'Ultimate d'Ep1&2, en gardant les améliorations du jeu seul avec PNJ. Résultat : `docs/21-coordination.md`.
- Deux limites communes à régler tôt : la place dans l'extension, et les numéros de modèles d'objets sur un octet.

## 2026-12-20 — Phase 190 : choisir l'épisode hors ligne

Doc : `docs/dc/310-choix-episode.md`. Étape 1 du plan 18. Écran « Episode 1 / Episode 2 » avant la difficulté.
- Douze étages de l'épisode 2 en jeu libre, aux numéros du GC : neuf zones et trois boss. 81 fichiers de placements, une table de 2,4 Ko.
- Corrigé : après une quête Ep2 hors ligne, les étages de la quête restaient en place.
- Premier essai faux : table sans l'étage 0, donc une ville sans marchands ni téléporteur.
- Démarrer une partie directement dans la Jungle Est fige le jeu, faute de mémoire : seul un outil d'essai le fait. Par les
  téléporteurs, il reste 146 Ko libres.
- Défaut trouvé en voulant tuer le Gol Dragon : à l'étage 15, le personnage n'attaque pas, c'est le salon du jeu. Passé à l'étage 16, dont
  le jeu ne charge pas les placements : trois fonctions de plus. Les essais « l'arène se charge, le boss vit » ne l'auraient jamais montré.

## 2026-12-20 — Phase 191 : place dans l'extension, les fichiers

Doc : `docs/dc/311-place-extension.md`. Nos 200 fichiers passent dans `/PSO/EP2`, avec une petite table. Celle de 45 Ko (phase 168) disparaît.
Libre : 19 072 → 52 480 octets. Les boss pèsent 165 Ko et ne sont jamais ensemble : leur code dans un seul emplacement est l'étape suivante.

## 2026-12-20 — Étude : l'épisode 2 en ligne, seul avec des PNJ

Demande de l'utilisateur (« Oui » à l'étude). Résultat : `docs/22-ep2-en-ligne-pnj.md`. Rien n'est programmé.
- Bloquant : newserv ne connaît pas les placements Ep2 pour la V2 ; le premier coup sur un monstre inconnu déconnecte le joueur.
- Conseillé : une partie « Ep2 V2.5 » fermée aux autres, où le serveur relaie sans contrôler ; côté jeu, les accroches de la phase 190
  aussi en ligne.

## 2026-12-20 — Phase 186 : objets du Vaisseau

Doc : `docs/dc/304-objets-vaisseau.md`. Douze objets : GUILTY LIGHT, DB's SWORD 3070, GREENILL et REDRIA CARD, quatre amplificateurs,
quatre MERGE.
- Portée de Shifta et d'Anti × 2, Foie et Gibarta × 1,3 : mesurés dans Flycast, chacun avec son seul MERGE.
- ItemPMT à 512 octets de son tampon : à agrandir avant la zone suivante, avec les numéros de modèles.
- Suite complète : 540 tests, 0 échec, 17 sautés. À deux joueurs et sur console : non vérifié.

## 2026-12-20 — Phase 187 : place pour les objets, derniers amplificateurs

Doc : `docs/dc/305-place-amplificateurs.md`. Table des objets et numéros de modèles agrandis ; cinq armes, neuf amplificateurs, neuf MERGE.
- Les seize MERGE du GC sont là. Gains mesurés dans Flycast : × 2, × 1,3 ou × 1,2, comme sur GC.
- Premier lot dont des modèles dépassent le numéro 255 : vus en main, posés, repris.
- Plusieurs mesures à refaire : monstres au contact qui coupent l'incantation, lignes de menu décalées après une combinaison.
- Branche rebasée sur les phases 190 puis 191 ; image refaite avec elles.
- Suite complète sur la base 191 : 561 tests, 0 échecs, 0 erreurs, 17 sautés. À deux joueurs et sur console : non vérifié.

## 2026-12-20 — Partie « épisode 2 V2.5 » dans newserv (doc 22, lot 3)

Demande de l'utilisateur (« Oui »). newserv local, branche `feature/dc-v25`, commit `88e387b5`, non poussé. Doc 22 §7.
- Partie fermée aux autres, butin par la console, erreurs de carte relayées au lieu de déconnecter.
- Essai Flycast (`tests/jeu/ep2_solo.py`) : marquage, refus d'un deuxième joueur, `$npc`, coup sur un ennemi inconnu ; témoin conforme.
- Butin par le serveur : possible plus tard, avec les tables Ep2 de la session Objets et notre ItemPMT (doc 22).

## 2026-12-20 — Phase 192 : boss chargés à la demande

Doc : `docs/dc/312-modules.md`. Le code des trois boss Ep2 quitte l'extension : un fichier par boss, lu à l'entrée de l'arène.
- Outil : clé `modules` des manifestes, lien double pour trouver les relogements, relais pour les appels du code résident.
- 165 632 octets rendus à l'extension. Pas d'emplacement fixe : le module va dans le tas, le temps de l'arène.
- Flycast : trois boss tués, arène à arène, mort, quête, titre, Ultimate, épisode 1. Tas rendu à l'octet près en ville.

## 2026-12-20 — Phase 188 : armes restantes de l'épisode 2

Doc : `docs/dc/306-armes-ep2.md`. Neuf armes, Book of HITOGATA, et sa combinaison vers DANCING HITOGATA.
- Toutes en main et frappent dans Flycast. La combinaison marche ; gardée après redémarrage à froid.
- Corrigé : les combinaisons gardaient les codes GC des armes.
- Les classes barrées (NEI'S CLAW, ANGEL HARP, ZANBA) suivent le GC : pas un défaut.
- Reporté : SANGE & YASHA et GULD MILLA, qui demandent « Use » sur une arme.
- Rebasée sur la phase 192 ; suite : 568 tests, 0 échec, 17 sautés ; image complète (`zone192.py`) contrôlée.

## 2026-12-21 — Phase 189 : « Use » sur les armes

Doc : `docs/dc/307-use-armes.md`. SANGE & YASHA (neuve, 00030B) et GULD MILLA (déjà en Ver.2), comme sur GC.
- « Use » proposé pour SANGE, YASHA, HANDGUN:GULD, HANDGUN:MILLA ; grisé selon la seule combinaison.
- Corrigé en cours d'essai : le jeu grisait « Use » si l'arme utilisée n'était pas équipable (MILLA pour un homme).
- Flycast : les deux combinaisons, dans les deux sens ; attribut de l'arme équipée gardé ; gardées après redémarrage.
- Suite : 569 tests, 0 échec, 17 sautés ; image complète (`zone192.py`) contrôlée.

## 2026-12-21 — Phase 200 : objets de la Forêt (épisode 1) et morceaux de monstres

Doc : `docs/dc/308-objets-foret.md`. 15 objets : trois FLOWEN'S SWORD, RAINBOW BATON, huit morceaux (030D), Iritista,
Syncesta, Star Amplifier, et leurs 13 combinaisons du GC.
- Flycast : chaque outil donne son arme, les armes frappent, les morceaux portent leur nom ; gardés après redémarrage.
- L'outil contrôle maintenant le nom Ver.2 des pièces et résultats des combinaisons.
- Suite : 569 tests, 0 échec, 17 sautés ; image complète (`zone192.py`) contrôlée.

## 2026-12-21 — Phase 201 : armes des autres zones de l'épisode 1

Doc : `docs/dc/309-armes-ep1.md`. 18 armes des Grottes, Mines, Ruines et de Vol Opt.
- Flycast : toutes en main et frappent (HUmar, FOnewearl, RAmar) ; gardées après redémarrage.
- Hors lot : FATSIA, à cause de son bonus de MST.
- Suite : 569 tests, 0 échec, 17 sautés ; image complète (`zone192.py`) contrôlée.

## 2026-12-21 — Phase 193 : Olga Flow

Doc : `docs/dc/313-olga-flow.md` (lots : 313a forme 1, 313b forme 2, 313c démos). Étage 0xD du jeu libre Ep2, carte GC
map_boss06 (variante 18), par le téléporteur de fin de la Côte. Contrôleur du GC, deux formes, cinq démos, tube.
- Code en module (129 Ko, chargé dans l'arène) ; résident : 1 248 octets, il reste 213 280 octets à l'extension.
- Modèle coupé en deux fichiers, un par forme ; tas libre mesuré : 792 800 (forme 1), 454 720 (forme 2).
- Sons : banque du Dragon vidée, 15 sons de la forme 2 et 4 de la forme 1 laissés de côté ; marge AICA 4 Ko.
- Flycast : combat complet sans plantage (PV des formes mis à 0 à la main), sortie vers la ville. Défaut : carré noir
  autour du joueur pendant la forme 2.
- Écarts : pas de fin d'épisode (état 8) ni de TBoss6Thanks ; objets au sol non déplacés vers la salle 2.
- Suite : 593 tests, 0 échec, 17 sautés ; image complète (`zone193.py`) contrôlée.

## 2026-12-21 — Phase 202 : butin de l'épisode 2

Doc : `docs/dc/320-butin-ep2.md`. Tables GC ItemPTl/ItemRTl au format V2, entrées 40 à 79 de ITEMPT.AFS et ITEMRT.AFS
(même taille de fichier). Chargées en partie d'épisode 2 (quest_floor_maps_active 2 ou 3), relues à l'entrée d'une zone.
- rt_index GC posés dans 17 ennemis (154 à 193, Olga Flow compris) ; rt admis jusqu'à 0x63.
- Trois rares GC retirés, absents de la Ver.2 : FATSIA, Parasitic gene "Flow", Christmas Present.
- Flycast : épisode 1, Forêt : tables d'origine, Booma et loups lâchent (taux forcé à 100 % : 8 objets sur 15, comme
  attendu). Épisode 2, Montagne : tables + 40, taux identiques à ItemPTln4 du GC ; Ul/Zol Gibbon et Gibbles lâchent
  (5 objets sur 30).
- Rebasée sur la phase 193 : Olga Flow passe à 0x4E. Suite : 609 tests, 1 échec (essai qemu d'Olga, qui attendait 44 : corrigé, relancé, OK) ; image `zone193.py` contrôlée, marge 212 128.

## 2026-12-21 — Phase 203 : anneaux de couleur

Doc : `docs/dc/321-anneaux.md`. 48 boucliers (010253 à 010282 du GC ; DC 01024F à 01027E), 8 par couleur, fiche du GC.
Chacun montre le modèle de l'anneau DC de même couleur (`ring203.cpp`, retouches de TItemProShield_create et de
TItemProShieldModel).
- Flycast : sept anneaux neufs et le BLUE RING du DC équipés, modèle au bras ; gardés après redémarrage.
- Suite : 610 tests, 0 échec, 17 sautés ; image `zone193.py` contrôlée.
- ItemPMT : 29 248 octets sur 30 720. Extension : marge 211 776.
- Les armes de rang S passent en dernier, en étude seulement (accord de la coordination).

## 2026-12-21 — Phase 204 : place pour l'ItemPMT

Doc : `docs/dc/322-place-itempmt.md`. Tampon 0x7800 → 0x9800 (mot 8C15840C), avant les objets hors zone et les mags.
- Flycast, Olga Flow forme 2 (pire cas) : 436 800 octets libres, 8 192 de moins qu'avec l'image 203.
- Suite : 610 tests, 0 échec, 17 sautés ; image `zone193.py` contrôlée.

## 2026-12-21 — Phase 194 : le Labo

Le Labo du GC est la variante 1 de la ville : l'étage 0 du jeu libre de l'épisode 2 le choisit. 24 objets et 19 PNJ repris, retypés
en PNJ du DC. Six mots de réserve détournés : entretien du Principal, voitures volantes, zones de musique, points de retour (mort,
télépipe). Vu dans Flycast. Interruption par un redémarrage, reprise le même jour. Correction d'Olga Flow : demande de butin, indice
0x4F (0x4E a un taux de 0 dans l'ItemPTl). Doc `docs/dc/314-labo.md`.

## 2026-12-21 — Phase 205 : outils de combinaison hors zone

Doc : `docs/dc/323-outils-combinaison.md`. Photon Booster, Blue-black stone, Magic Water, Parasitic cell Type D (030E3E à 030E41)
et les cinq armes qu'ils donnent (variante 1 de leur groupe, modèle du DC). 10 combinaisons de plus (50).
- Flycast : les dix combinaisons faites, avec quatre classes ; gardées après redémarrage.
- La ligne FATSIA de Magic Water attend FATSIA.
- Suite : 610 tests, 0 échec, 17 sautés ; image `zone193.py` contrôlée.

## 2026-12-21 — Phase 195 : progression de l'épisode 2

Le téléporteur principal du Labo suit les drapeaux du GC (0x4B à 0x50), lus pour la difficulté courante ; ils sont libres sur la
Ver.2. Drapeaux « atteint » posés à l'arrivée. Garde de l'arène d'Olga (0x52) sur les deux classes de téléporteur de zone. Vu dans
Flycast. Doc `docs/dc/315-progression.md`.

## 2026-12-21 — Phase 206 : objets de collection, Photon Drop au butin

Doc : `docs/dc/324-objets-collection.md`. 26 outils sans usage (030E42 à 030E5B). Classe d'outil 0x1A des tables Ep2 :
Photon Drop, comme sur GC (avant : Cell of MAG 502). Doc 320 §5 corrigée : Olga Flow à 0x4F ; classe 255 des boss Ep2
sans effet, comme sur GC.
- Flycast : un Photon Drop lâché en Ep2 ; noms et menus vus.
- Suite : 615 tests, 0 échec, 17 sautés ; image `zone193.py` contrôlée.

## 2026-12-21 — Phase 207 : boucliers hors zone à modèle GC

Doc : `docs/dc/325-boucliers-modeles.md`. Six boucliers (01027F à 010284), modèles et textures du GC en fin d'archives,
pose du GC (801181C4 : RAGOL RING comme les anneaux). `shield207.cpp`, branchée dans TItemProShield_create.
- Flycast : les six équipés et vus ; gardés après redémarrage.
- Suite : 618 tests, 0 échec, 17 sautés (sur master 753f955) ; image `zone193.py` contrôlée, marge 209 920.

## 2026-12-21 — Phase 196 : épisode 2 en ligne, seul avec des PNJ

Lots 1 et 2 de la doc 22. Troisième ligne au menu de version du comptoir ; C1 porte 2 ; nos étages passent après les variantes du
serveur (rang 0 de online_floor_change_init_table). Vu dans Flycast avec newserv local : partie marquée, PNJ au Temple Alpha ;
témoin Ver.2 en épisode 1. Doc `docs/dc/316-ep2-en-ligne.md`. Aussi : doublon de test_zone164 retiré de test_zone167 et 168.

## 2026-12-21 — Phase 208 : cellules de mag et Christmas Present

Doc : `docs/dc/326-cellules-noel.md`. 11 cellules de mag et le Christmas Present (030E5C à 030E67). 100 combinaisons de plus
(mag équipé, niveau du mag) ; le mag garde ses stats. Christmas Present : table du GC, et retour dans les rares Ep2.
Armes de rang S : reportées (décision de l'utilisateur, plan O4).
- Flycast : ANGEL'S WING et MARK3 obtenus, données relues dans la sauvegarde ; deux cadeaux ouverts.
- Suite : 618 tests, 0 échec, 17 sautés ; image `zone193.py` contrôlée.

## 2026-12-21 — Étude 340 : cartes plus légères (Fonds marins)

Doc : `docs/dc/340-cartes-plus-legeres.md` (coordination, à la demande de l'utilisateur). Le `D.REL` n'est pas gardé en mémoire :
manque réel pour la carte seule 0,53 à 0,70 Mo. Modèles en double du `n.rel` partagés (G1, −622 Ko mesuré, rien de visible) ;
tampon d'objets réservé aux modèles non partagés (G2, −61 Ko) ; sans `d.rel` pour cette carte (E, −455 Ko, rendu plus lent).
Collision : rien à gagner sans réécrire du code DC. Pas encore essayé dans Flycast.

## 2026-12-21 — Phase 209 : mags du niveau 100

Doc : `docs/dc/327-mags-niveau-100.md`. Neuf mags du GC (types 0x39 à 0x41) : fiches, modèles, lignes d'ItemMagEdit.
Bornes 57 → 66 dans TItemMag. Évolution du niveau 100 du GC avant celle du niveau 50.
- Flycast : les neuf portés ; Varaha → Rati au niveau 100, gardé dans la sauvegarde.
- Suite : 609 tests, 0 échec, 17 sautés ; image `zone193.py` contrôlée, marge 206 336.

## 2026-12-21 — Phase 210 : FATSIA

Doc : `docs/dc/328-fatsia.md`. FATSIA en variante 1 de PLANTAIN LEAF, MST +20 par l'entrée de bonus (5, 0, 20, 0).
Combinaison Magic Water et retour au butin. Stats de mag −1 : comportement d'origine (8C1C924C), noté dans TODO-essais.
- Flycast : MST 670 pour 650 ; Magic Water → PLANTAIN HUGE FAN.
- Suite : 609 tests, 0 échec, 17 sautés ; image contrôlée, marge 206 304.

## 2026-12-21 — Phase 197 : ressources d'ennemis par étage

Mesure des Fonds marins d'abord : la carte haute ne tient pas (retour au titre ; doc 317a). Levier A : en jeu libre de
l'épisode 2, les sept classes de l'épisode 1 de la zone 0x12 ne sont chargées que si un placement de l'étage les emploie.
Levier D : hors ligne, plus de tampon de démo (128 Ko ; aucun fichier PSO_DEMO sur le disque). Jungle Est : 51 Ko → 402 Ko
libres ; +0,29 à +0,41 Mo par étage de la jungle. Doc `docs/dc/317-ressources-par-etage.md`.

## 2026-12-21 — Phase 211 : Parasitic gene "Flow"

Doc : `docs/dc/329-flow.md`. Outil 030E68 ; combinaisons vers DARK BRIDGE (Rod à Striker) ; celles vers DARK FLOW et
DARK METEOR attendent ces armes. Retour au butin : plus aucun rare retiré.
- Flycast : Rod +75 → DARK BRIDGE (MST 900) ; grisé à MST 650.
- Suite : 609 tests, 0 échec, 17 sautés ; image contrôlée, marge 206 272.

## 2026-12-21 — Phase 198 : modèles partagés dans les cartes

Leviers G1 et G2 de l'étude 340. `tools/convert/share.py` : un modèle que le GC réutilise n'est écrit qu'une fois (hors
défilement UV et animation de texture) ; le tampon de compilation va aux objets à modèles propres. Fonds marins haut :
`N.REL` 1 254 848 → 571 072 ; la carte tient (518 880 octets libres sans ennemis, au lieu du retour au titre). Gol Dragon
+109 Ko. Images inchangées. Suite : 619 tests, 0 échec, 17 sautés. Doc `docs/dc/318-modeles-partages.md`.

## 2026-12-21 — Phase 212 : DARK FLOW et DARK METEOR

Doc : `docs/dc/330-dark-flow-meteor.md`. Variantes 000212 et 000908 ; lignes Flow rétablies (165). Image de la chaîne
complète (`zone197.py`) : les phases 208 à 211 avaient été construites par `zone193.py`, sans 194 à 197 (marges corrigées).
- Flycast : DARK FLOW et DARK METEOR obtenues par la Flow, modèles vus.
- Suite : 615 tests, 0 échec, 17 sautés ; image zone197.py contrôlée, marge 203 744.

## 2026-12-21 — Phase 199 : les Fonds marins

Étages 10 et 11 du jeu libre de l'épisode 2 : variantes 19 à 22 (`map_seabed01/02_00/_01`), init de zone propre
(`ext/zone199`, `GSL_SEABED.GSL`), Delbiter et Recobox ; les autres familles sont retirées des placements en attendant leurs
phases. Téléporteur principal : ligne 10 après 0x52 ou 0x53 ; bas → Olga Flow ; Côte → Centre, comme sur GC. Tas libre :
827 424 (haut), 679 008 (bas). `/PSO/EP2` : 384 places. Suite : 624 tests, 0 échec, 17 sautés. Doc `docs/dc/319-fonds-marins.md`.

## 2026-12-21 — Étude 341 : Dolphin à côté de Flycast

Doc : `docs/dc/341-dolphin-cote-a-cote.md` (coordination, demande de l'utilisateur). Dolphin tourne sans fenêtre (Xvfb, réseau
vide, dossier utilisateur à part), manette par tube nommé, mémoire GC lue et écrite par le GDB stub (relais). Sauvegardes de
test de newserv (GPOJ) réencodées pour GPOP : personnage en ville. Même personnage des deux côtés : `$savechar`/`$loadchar`
bloqué côté GC (DHCP de l'adaptateur réseau) ; recopie des champs de la fiche faisable. Monstre non relevé.

## 2026-12-21 — Phase 230 : Dolmolm et Dolmdarl dans les Fonds marins

Classe de la phase 145 avec les fiches GC de l'épisode II, son nom et six sons dans `SE_TOWER.MLT` ; chargée après l'init des
Fonds marins (`ext/zone230`). Coût : 231 Ko de tas par étage (libre : 596 832 en haut, 447 808 en bas). Attribut de sol de
`csnVectorUnder` (out->mask, +0x18) corrigé chez le Delbiter, le Gi Gue et le Gibbles (tampon de cellules trop petit).
Doc `docs/dc/350-dolmolm-fonds-marins.md`.

## 2026-12-21 — Phase 215 : Sinow Zoa / Zele et Deldepth dans les Fonds marins

Doc : `docs/dc/333-fonds-marins-ennemis.md`. `tools/dc/zone215.py` reprend `zone230.py` (Dolmolm) : 0xDB et 0xE0 passent
dans `LIVE` ; `ext215_area_init` / `_release` enrobent celles de la 230 (une seule chaîne). Code des deux familles en module
(`ZONE215_CODE.BIN`, 35 424 + bss 1 344), chargé aux Fonds marins seulement. 0xE0 : aiguillage `ext215_e0_create` (Zoa aux
variantes 19 à 22, Epsilon ailleurs) ; fiches des Fonds marins à 0 enfant. Modèle de Deldepth chargé en haut seulement.
Sons dans `SE_TOWER.MLT` : Zoa banque 3, 0x50..0x56 ; Deldepth banque 4, 0x24..0x27 ; Tour et Dolmolm relus identiques.
- Image complète : contrôle OK ; extension marge 187 616 ; `/PSO/EP2` 264/384 ; tas pire cas 228 568 (haut), 142 556 (bas),
  soit environ 368 Ko et 305 Ko libres.
- Suite : 649 tests, 0 échec, 17 sautés. Pas encore vu dans Flycast.

## 2026-12-21 — Phase 231 : le Morfos

Réécriture du Morfos (ext/enemy231, 32 cas sous qemu-sh4), placée au bas des Fonds marins et chargée là seulement, après
l'init d'Objets (215). Tas libre, toutes familles chargées : 405 824 en haut, 240 480 en bas. Sons 0x66..0x6B dans
SE_TOWER.MLT (partage avec Objets noté). Doc `docs/dc/351-morfos.md`.

## 2026-12-21 — Phase 232 : points d'appel pour les quêtes du Labo

`ext190_quest_hook` (début, fin de quête) et `ext190_prompt_name_hook` (noms du téléporteur principal), nuls par défaut,
pour les quêtes du Labo d'Objets. Doc `docs/dc/352-crochets-de-quete.md`.

## 2026-12-21 — Phase 220 : banc d'essai GC (Dolphin) ↔ DC (Flycast)

Doc : `docs/dc/342-banc-gc-dc.md` (coordination, demande de l'utilisateur). Scripts de l'étude 341 repris dans le dépôt
(`tests/jeu/dolphin.py`, `tests/jeu/carte_gc.py`). `tools/fiche_gc_dc.py` : la fiche de personnage a la même disposition
sur GC et DC ; Tali (RAcaseal) recopiée de la mémoire GC à celle du DC, jouée sur DC. Dolphin va à la Montagne (étage 8)
par AreaDispatch et la demande de changement d'étage. `tests/jeu/banc_gc_dc.py` : même étage, même variante, mêmes
monstres aux mêmes positions. Ul Gibbon et Merillia : PV, ATP, EVP, DFP, ATA identiques ; mêmes dégâts (31 et 26).
Écarts signalés : ATP et ATA du joueur (20/41, 103/98) ; Ul Gibbon plus agressif sur DC (23 coups contre 13 en 5 400 trames).
- Suite : 633 tests, 0 échec, 17 sautés.

## 2026-12-21 — Phase 233 : cartes _02 du Temple et du Vaisseau

Variantes 23 à 26 de la zone 0x12 (`map_ruins01_02`, `map_ruins02_02`, `map_space01_02`, `map_space02_02`), pour les quêtes
5-3 et 6-3. Pas de placements _02 en jeu libre sur GC : jeu libre inchangé. Côte de nuit reportée. Doc `docs/dc/353-temple-vaisseau-02.md`.

## 2026-12-21 — Phase 216 : traducteur de quêtes GC -> DC, 5-1 au Labo

Doc : `docs/dc/334-quetes-labo-1.md`. `tools/dc/quest216.py` traduit un script GC (pile -> arguments en ligne au format de la
table DC, remplacés F904/F8D6/F8D8/F930/F80D/A8, retirés `set_episode`/`initial_floor`, neuf F8BC, refus des inconnus).
`tools/dc/zone216.py` reprend `zone215.py` : 5-1 (q421) au menu du Labo après la Tour, Labo + Temple Alpha, `gset 0x213`
ajouté à la réussite. `ext/zone216` : opcode F8BC, garde des drapeaux 0x42..0x63 (début, fin, copie de 8C177E6C par le mot
8C177EBC) ; début et fin par relais (sans la 232) ou par les crochets de la 232, choisi d'après la copie de zone190.cpp.
- Image complète : contrôle OK ; extension marge 186 912 ; **256 mots posés, limite du selftest atteinte** ; `/PSO/EP2` 265/384.
- Pas encore vu dans Flycast.

## 2026-12-21 — Phase 234 : Dolmolm et Morfos dans le module des Fonds marins

Selftest du talon au-delà de 256 mots (31e615e). Code des phases 230 et 231 dans `ZONE215_CODE` : −23 Ko au résident,
−24 Ko de tas aux Fonds marins (216 Ko libres en bas). Doc `docs/dc/354-module-fonds-marins.md`.

## 2026-12-21 — Doc 343 : écarts du banc GC/DC vérifiés

Doc : `docs/dc/343-ecarts-banc.md` (coordination). Même unité de temps des deux côtés (2 retraces par trame). Ul Gibbon :
19,0 ± 3,0 coups (GC) contre 18,2 ± 5,1 (DC) sur 5 400 trames : l'écart de la phase 220 était du bruit ; code comparé identique
sauf la touche à la réception du saut arrière. ATP du joueur : champs différents (GC sans le min de la table) ; vrai petit écart
de la table d'attaque de classe (RAcaseal GC 1/5/730, DC 1/3/680), noté pour les stats Ultimate (doc 21 §5).

## 2026-12-21 — Phase 217 : quêtes du Labo, séries 5 et 6

Doc : `docs/dc/335-quetes-labo-2.md`. `tools/dc/zone217.py` reprend `zone216.py` : les dix quêtes 5-1 à 6-5 par une même
chaîne, menu en chaîne (0x213 + 2k). Traducteur `quest216.py` étendu : question en bulle avant un choix (défaut vu dans Flycast
sur la 5-1), cartes _02 (23 à 26), étage 15 -> 0x10 (Gol Dragon), `scroll_text`, gel retiré, `particle`, deux défauts
d'origine (5-3, 6-4). Capsules -> `TObjComputer`. Arènes de Barba Ray et du Gol Dragon avec les placements de la quête.
- Image complète : contrôle OK, dix quêtes relues conformes ; marge 169 792 ; 256 mots ; `/PSO/EP2` 301/384.
- Pas encore vu dans Flycast.

## 2026-12-21 — Phase 218 : quêtes du Labo, série 7

Doc : `docs/dc/336-quetes-labo-3.md`. `tools/dc/zone218.py` reprend `zone217.py` : 7-1 à 7-5 à la suite, menu en chaîne.
Clés de la jungle : chaque `gget 0x46..0x48` lit aussi l'interrupteur du bouton (F82E). Gal Gryphon (7-5) avec sa sortie
vers le Labo. 7-2 : étiquette 0x14 ajoutée. Récompenses des séries 5 à 8 : codes GC -> DC (5 armes de 7-5 converties),
relues dans l'ItemPMT de l'image ; test qui échoue si l'une manque.
- Image : contrôle OK ; marge 193 856 ; 256 mots ; `/PSO/EP2` 306/384. Pas encore vu dans Flycast.

## 2026-12-21 — Phase 219 : quêtes du Labo, série 8, et bilan

Doc : `docs/dc/337-quetes-labo-4.md`. `tools/dc/zone219.py` reprend `zone218.py` : les dix-huit quêtes. Traducteur : `va_*`,
`olga_flow_is_dead`, `qexit`, compteurs. Fonds marins par variante (8-2 met le bas à l'étage 12). Tas de la 8-2 estimé :
176 et 197 Ko libres (seuil 150).
- Image : contrôle OK ; dix-huit quêtes relues conformes ; `/PSO/EP2` 309/384. Pas encore vu dans Flycast.

## Phase 250 — Bloc des règles GC (2026-12-21)

Doc : `docs/dc/370-regles-gc.md`. 32 octets en 8C2B7D40 (zone libre de l'exécutable, nulle dans les 23 vidages), écrits
par le talon : huit mots de `ext/regles250/core.json`. En-tête `ext/regles250/include/regles.h` (`regle(n)`).
`tools/dc/regles250.py` : `--regle-off N`, appelé par `zone216.configure`. Test : `tests/test_regles250.py` (7).

## Phases 236 à 240 — Petites règles GC de Lieux (2026-12-21)

Doc : `docs/dc/356-regles-lieux.md`. Règles 0 à 4 du bloc de la 250 : Shifta/Deband plus faible sans effet, repos
(Newman, androïde), pièges rechargés partout, Anti de groupe au niveau 2, formule haute du Rabarta (bogue du DC).
`ext/regle236` à `ext/regle240`, `tools/dc/regles236.py` (reprend la 234). Paquet +2 208 octets, 282 mots posés.
Test : `tests/test_regles236.py` (7). Pas encore vu en jeu.
## Phase 251 — Règle 16 : rares en quête hors ligne (2026-12-21)

Doc : `docs/dc/371-rares-en-quete.md`. GC 80106344 relu : rare permis hors défi (1 ou 4 joueurs) et sans tricheur ; ni
quête ni réseau. Ver.2 8C21A284 et sa copie dépliée 8C21A2E8 recompilées avec `is_in_quest == 0 || ext251_rare_in_quest()`
(`regle(16) && is_offline_game()`). Pas de troisième copie. Test : `tests/test_regles251.py` (3).

## Phases 252 à 255 — Règles 17 à 21 (2026-12-21)

Docs : `docs/dc/372` (mesetas à la mort, 8C023950), `373` (tekker : plafond 100 en 8C19D2DC, grind des rares en
8C19D198), `374` (antidote : cas 6 dans la copie de 8C1C93B8 de la phase 179), `375` (Scape Doll, 8C02AD64). Chaque
fonction recompilée de sa preuve ; modules `ext/regles252` à `255`, liés par `tools/dc/regles250.py`. Test :
`tests/test_regles25x.py` (8).

## Phase 260 — Image commune : tout le portage et les dix règles GC (2026-12-21)

`tools/dc/image260.py` reprend `zone219.py` (219 -> 218 -> 217 -> 234 -> 216 : quêtes du Labo, Fonds marins, bloc de la
250, règles 16 à 21 d'Objets) et ajoute les règles 0 à 4 de Lieux comme `regles236.py`. Jusqu'ici chaque session
construisait sa propre chaîne. Conflit trouvé : la 254 ajoute `include` (ext/regles254) à `ext/items176/core.json` ;
la copie de travail du Rabarta (240) refusait cette clé. `regles236.py` l'accepte et la garde en chemins absolus.
Image : contrôle OK, piste 3 sha1 d19a9e4dbdd2… ; extension 305 184 + bss 28 608, marge 189 472 ; 300 mots posés.
Test : `tests/test_image260.py` (2). Suite sur 1dc7189 : 754 tests, 0 échec, 17 sautés. Pas encore vu en jeu.

## Phase 256 — Équilibrage de l'Ultimate, tables d'objets : étude (2026-12-21)

Doc : `docs/dc/376-equilibrage-objets-etude.md`. Sans code. ItemRT Ep1 : médianes du doc 20 vérifiées (2,15 / 14,2 / 9,1 /
0,36), mais chance moyenne × 3,4 / 1,3 / 1,45 / 0,55. ItemPT et ItemRT se transposent tels quels (outils de la 202). ItemPMT :
218 armes sur 233 changées par le GC, 112 aussi par l'EP. Hors V2 : MST d'arme, tech_boost, niveaux max par classe,
réindexation des bonus de stats. Option proposée : `--equilibrage ep|gc`.

## Phase 235 — Vérification du Dolmolm et du Morfos (2026-12-21)

Doc : `docs/dc/355-verification-fonds-marins.md`. Aucun vrai écart, rien de changé.
- Banc GC/DC, 4 essais par côté (3 retenus pour le Morfos GC) : fiches identiques, mêmes dégâts (42, 75 ; 69, 73), même cadence.
- Gestes du Morfos vus dans Flycast : bras, tir, toupie, mur, recul.
- Ul Gibbon : 0x80000 GC = 0x100000 DC (décalage d'un rang des bits de sphère) ; le filtre GC 800195E8 n'a pas d'équivalent DC.

## Phase 241 — Étude : équilibrage de l'Ultimate, monstres et joueurs (2026-12-21)

Doc : `docs/dc/357-equilibrage-monstres-joueurs-etude.md`. Rien n'est programmé.
- L'EP ne change que l'Ultimate des monstres de l'Ep1 (PV × 1,85, DFP × 1,68). L'Ultimate GC : PV × 0,54, DFP × 0,22 de l'EP.
- L'Ep2 porté prend déjà les fiches GC hors ligne : en Ultimate, il est plus facile que l'Ep1 de l'EP.
- Joueurs : gains GC différents pour les 9 classes, courbe d'EXP plus basse après 110 (effet sur les sauvegardes, à décider),
  table d'attaque : 6 classes sur 9 changent.
## Phase 257 — Option « équilibrage GC » (2026-12-21)

Doc : `docs/dc/377-option-equilibrage.md`. `tools/dc/equilibrage.py` : `--equilibrage ep|gc|gc:LISTE`, `gc(difficulte)`,
`gc_any()`, appelé par `zone216.configure` (donc `image260`). Journal et `equilibrage.json`. Test : `tests/test_equilibrage.py` (5).

## Phases 258 et 259 — Butin Ep1 et ItemPMT du GC (2026-12-21)

Docs : `docs/dc/378` (ItemPT et ItemRT Ep1 selon `gc(difficulte)`, 3 rares sans équivalent vidés et listés) et `379`
(ItemPMT : 500 lignes communes reprises selon `gc_any()`, bonus de stats réindexés, 30 656 octets sur 38 912). Tests :
`tests/test_butin258.py` (3), `tests/test_pmt259.py` (5).

## Phases 242 à 244 — Équilibrage GC des monstres et des joueurs (2026-12-21)

Doc : `docs/dc/358-equilibrage-monstres-joueurs.md`. Sur `--equilibrage gc` (phase 257) : fiches des monstres de l'Ep1,
gains, table d'attaque et courbe d'EXP du GC. Tables des joueurs écrites dans l'exécutable du disque (clé `exe_data`).
- Image ep identique à l'octet près (piste 3 d19a9e4d…). Image gc : contrôle OK.
- Flycast : Ultimate, fiche 0x49 4550 → 1900 PV ; un niveau 150 du DC passe au niveau 161 (gains GC exacts).

## Phases 271 à 273 — MST, niveaux max et bonus de technique du GC (2026-12-21)

Docs : `docs/dc/391` à `393`. `ext/equilibrage271`, `tools/dc/equilibrage271.py`, liés seulement en `--equilibrage gc`
(appel dans `zone216.configure`). 271 : MST des 7 armes à deux bonus en seconde case, copie de 8C1C85FC. 272 : table GC
19 x 12 dans 8C16380C et dans la copie ext179 de 8C1C93B8 (un motif de plus, copie de travail d'items176 faite en liant,
`zone154.MANIFEST_EDITS`). 273 : 24 armes, gain ajouté à celui des MERGE (`ext273_power`), Grants. Test :
`tests/test_equilibrage271.py`.

## Phase 274 — Étude : armes de rang S (2026-12-21)

Doc : `docs/dc/394-armes-rang-s-etude.md`. Sans code. Cinq types GC (A5 à A9) au-delà de la borne 0x89 du Ver.2, qui y lit
un type encodé v2 ; proposition 0x89 à 0x8D. Spéciaux de rang S en data1[2] (GC), absents du Ver.2 ; effet GC à localiser.
Découpage 275 à 279.

## Phase 245 — Étude : Côte de nuit et Montagne _02 (2026-12-21)

Doc : `docs/dc/359-cote-de-nuit-montagne-02-etude.md`. Rien n'est programmé.
- Ni le jeu libre GC ni les quêtes du Labo ne les utilisent. Côte de nuit : 7 quêtes en ligne (événements, VR). Montagne _02 :
  mode défi Ep2, stage 3.
- La Côte de nuit est la Côte (mêmes rendu, collisions, textures) avec un autre ciel ; en quête, pas d'étage à trouver.
- Proposition : attendre une quête ; nouvelle source de quêtes à demander à l'utilisateur.

## Phase 246 — Étude : curseur de visée et carte en grand au style GC (2026-12-21)

Doc : `docs/dc/360-curseur-carte-etude.md`. Rien n'est programmé.
- Curseur : trois modèles GC (`bm_ply_lock_on_cursor.bml`) contre un modèle DC (8C2EE3B4) ; les couleurs suivent les boutons
  de la palette, donc restent celles du DC (doc 284 §3).
- Carte en grand : même fenêtre ; quatre icônes GC (L, R, flèches) et le cadre diffèrent.
- Proposition : photos côte à côte d'abord, puis modèles du curseur, puis icônes.

## Phase 246 — Photos GC et DC du curseur et de la carte en grand (2026-12-21)

Doc : `docs/dc/361-curseur-carte-photos.md`. Aucun code.
- Marque d'action : même forme, couleur selon la palette. Verrouillage GC pas encore vu (personnage GC sans arme).
- Carte en grand : flèches identiques (correction du doc 360) ; diffèrent le cadre, l'aide du zoom et la boussole.

## Phase 247 — Étude : opcodes des quêtes de la Côte de nuit (2026-12-21)

Doc : `docs/dc/362-cote-de-nuit-opcodes-etude.md`. Rien n'est programmé.
- Table GC des opcodes : 804C6E78 (768 paires). 115 opcodes neufs pour les 7 quêtes, dont 59 sans équivalent DC.
- Proposition : q229 seule d'abord (27 neufs, 19 sans équivalent), puis la carte (variante 27).

## Phase 275 — Armes de rang S : socle (2026-12-21)

Doc : `docs/dc/395-armes-rang-s-socle.md`. `tools/dc/srank275.py`, lié toujours (ep et gc ; appel dans
`zone216.configure`, crochet `zone154.TABLES`). Groupes 0x89 à 0x8D vides, « ???? » en 0x8E (ItemPMT). 13 demi-mots de
borne, `weapon_create_funcs` copiée ; aucun détour. Encodage v2 inchangé : aller-retour exact sous qemu. Un Ver.2 non
patché voit une arme « ???? » du genre. L'image `ep` n'est plus celle de la 260 : contrôle « ep = 260 + rang S ». Test :
`tests/test_srank275.py`.

## Phase 248 — q201 « Dream Messenger » : traduction (2026-12-22)

Doc : `docs/dc/363-quete-q201-traduction.md`. Code : `tools/dc/quest216.py`, `ext/quest248/`. Tests : `tests/test_quest248.py`.
- Décodage par étiquettes : 6 blocs de données recopiés. Labo inchangé à l'octet près.
- 36 opcodes GC : traduits, ou opcodes neufs F8BD..F8C4 (pile, flottants, joueurs, p_dead par registre), ou sans effet (visuels).
- q201 : 34 000 octets DC, 5 761 instructions. Branchement dans l'image : phase 249.
## Phase 285 — `sync_register2` (EF) des quêtes du Labo (2026-12-22)

Doc : `docs/dc/396-sync-register2.md`. Au GC, D9 et EF ont le même gestionnaire (valeur immédiate) ; au DC, EF lit un
registre. Une ligne dans `quest216.py` : EF → D9 si la valeur est immédiate. 64 instructions dans 424, 427 et 429 ; les
registres posés à 1 valaient 0 avant. Test : `tests/test_quest285.py`.

## Phase 276 — Armes de rang S : fiches, portées, variante 0 (2026-12-22)

Doc : `docs/dc/397-armes-rang-s-fiches.md`. `tools/dc/srank276.py`, `ext/srank276/core.json`, lié toujours (appel par
`srank275.configure`). Cinq fiches du GC (ids 0x338 à 0x33C, 12 étoiles, textes du GC), portées GC en 143 à 147. Trois
copies (8C158550, 8C158BC8, 8C1585BC) : variante 0 pour 0x70 à 0x8D, portées des groupes neufs. Test :
`tests/test_srank276.py`. Images ep et gc : contrôle OK ; ep diffère de la 285 par l'exécutable, ZONE168_CODE, ITEMPMT et
les dix textes.

## Phase 277 — Armes de rang S : modèles, photons, traînées (2026-12-22)

Doc : `docs/dc/398-armes-rang-s-modeles.md`. Table de items176.cpp : SWORDS, LAUNCHER, CARDS (modèles déjà portés), AXE
(modèle GC 31 ajouté en fin d'archives) ; KNUCKLE garde le modèle du genre. `ext176_find` : variante 0 pour 0x89 à 0x8D.
Index des archives comptés depuis `late_at` ; formule NMDM explicite, sortie identique. Test : `tests/test_srank277.py`.
Images ep et gc : contrôle OK ; ep diffère de la 276 par l'exécutable, ZONE168_CODE et les deux archives (une entrée de
plus chacune, les autres identiques).

## Phase 278 — Armes de rang S : spéciaux 1 à 16 (2026-12-22)

Doc : `docs/dc/399-armes-rang-s-speciaux.md` (§1). GC : base 8012AA5C, data1[2] → spécial ordinaire (5 à 16), effet
propre Jellen {11, 16} et Zalure {12, 32}, minuterie de regain pour HP- et TP-Revival ; pas de tirage au sort. Ver.2 :
cinq copies de `TItemWpnOriginalName` (constructeur, v49, v54, v58, apply_special) ; data1[2] = 0 garde le Ver.2.
`tools/dc/srank278.py`, `ext/srank278/`. Test : `tests/test_srank278.py`. Images ep et gc : contrôle OK ; ep diffère de la
277 par l'exécutable et ZONE168_CODE.

## Phase 249 — Côte de nuit et q201 dans l'image (2026-12-22)

Doc : `docs/dc/364-cote-de-nuit.md`. Outil : `tools/dc/zone249.py` (reprend `image260.py`). Tests : `tests/test_zone249.py`.
- Variante 27 : `map_jungle06_00`, lumière GC 0x22, init de la Côte, nom « Seaside at Night ». `ext/quest248` lié.
- q201 : Labo (garçon MaleChild parlant) et Côte de nuit (règles de l'étage 9, clés 0xC0 gardées, PNJ 0x33 retirés).
- Flycast : quête acceptée à la guilde, scène du garçon, Côte de nuit chargée. Pas finissable sans les PNJ 0x33.

## Phase 279 — Armes de rang S : sources, option ep/gc, essais (2026-12-22)

Doc : `docs/dc/399-armes-rang-s-speciaux.md` (§2, §3). Sources : F862 et F867 du GC posent data1[2] = 0 ; aucune quête
du Labo ne s'en sert ; rien à traduire. Stats : en ep, nos cinq types prennent les stats du groupe du Ver.2 de même genre
(`tools/dc/srank279.py`) ; en gc, celles du GC. Test : `tests/test_srank279.py`.

## Phase 286 — Essais Flycast du rang S et du butin gc sur l'image commune (2026-12-22)

Image `tools/dc/zone249.py`, en ep et en gc. Docs 378, 398 et 399 complétés ; TODO-essais. Pas de code.

## Phase 261 — Banc GC/DC corrigé ; l'image `--equilibrage gc` en combat (2026-12-22)

Doc : `docs/dc/380-banc-equilibrage.md`. Spec : `specs/261-banc-equilibrage/`. Relevés hors dépôt : `../scratch/p261/banc/`.
- Banc (`tests/jeu/banc_gc_dc.py`) : corrections du doc 343 §4 (ATP à périmètre égal, liste GC sans doublons, phase de
  l'attaquant, essais) ; épisode, difficulté (GC 805D1790), vague par position, coups donnés (bouton X, salle du joueur
  recopiée de la cible), stats forcées, plusieurs images DC par relevé. `dolphin.Console(dossier=)`. Doc 342 §4.1 corrigé.
  Tests : `tests/test_banc261.py` (6).
- Ultimate, Tali aux stats forcées (ATP 1500, ATA 2000), 4 essais par côté. Forêt 1 : l'image gc a les fiches, la table
  du joueur et les dégâts du GC (Booma 203 reçus, 364 à 368 donnés, 5 coups pour tuer) ; l'image ep : Booma 543 reçus,
  0 donné. Montagne : fiches et coups du joueur égaux (ep = gc = GC) ; Foie de l'Ul Gibbon 96 sur GC, 104 sur DC.
- Suite : 797 tests, 0 échec ; une erreur (test_enemy174, qemu au-delà de 120 s, machine chargée par Dolphin), relancé seul : OK.
- Écart restant : placements hors ligne de l'épisode 1, doublés par l'Enhancement Pack (Ver.2 et GC : moitié). Décision
  à prendre (doc 380 §5).

## Phase 280 — PNJ de q201 dans la Côte de nuit (2026-12-22)

Doc : `docs/dc/365-pnj-cote-de-nuit.md`. Code : `ext/npc280/`, `tools/dc/npc280.py` (appelé par `zone249.py`).
- Au GC, `TObjNpcEnemy` de q201 n'a pas de modèle dans la Côte de nuit : PNJ invisible et parlant.
- DC : `TObjNpcMaleBase` de la ville, rendu et ombres vides ; entrée 0x33 dans la zone 0x12 ; modèle chargé en variante 27.
- Flycast : les deux PNJ créés, champs du GC (présence par registre, mode, étiquette). Dialogue pas encore vu.

## Phase 281 — Puissance des techniques du GC (2026-12-22)

Doc : `docs/dc/366-puissance-techniques.md`. Outil : `tools/dc/tec281.py`, branché dans `tools/dc/zone249.py` en gc.
- Écart 104 / 96 de l'Ul Gibbon : Gi Zonde, base 240 sur DC, 200 sur GC ; même formule, même résistance.
- En gc : bases, pas et formes du GC écrits dans l'exécutable (17 plages). En ep, rien.
- Banc DC (image gc) : Gi Zonde à 96, comme le GC. Test : `tests/test_tec281.py`.

## Phase 282 — Arrivée de la Montagne en Ultimate sur GC (2026-12-22, étude)

Doc : `docs/dc/367-montagne-ultimate.md`. Pas de point d'arrivée propre à l'Ultimate : le GC en Ultimate arrive au
joueur 0 de `map_jungle04_00` (1180, 44, 1505), donc il charge la carte `_00` malgré la variante 1 écrite. Tables de
cartes et de placements (`SetDataTableOffUlti.rel`) identiques pour la zone 0x1A. Reste : contrôle au banc GC.

## Phase 283 — Placements hors ligne de l'épisode 1 du GC (2026-12-22)

Doc : `docs/dc/368-placements-hors-ligne.md`. Outil : `tools/dc/set283.py` (appelé par `zone249.py`, `--equilibrage gc`).
- L'Enhancement Pack a refait 12 fichiers d'ennemis hors ligne (Forêt 1 et 2, Grottes 1 et 2) et un `.EVT`. Le GC a
  ceux de la Ver.2 d'origine, octet pour octet. Les 13 fichiers sont repris du GC dès qu'une difficulté est en gc.
- Ennemis : Forêt 1 192 → 101, Forêt 2 274 → 170, Grottes 1 479 → 227, Grottes 2 338 → 177 (total 1 524 → 916).
- Banc DC, Forêt 1 en Ultimate : 2 Booma dans la vague, comme sur GC. Extension et code du jeu : inchangés.

## Phase 262 — Butin tiré par le serveur et objets portés en ligne (2026-12-22, étude)

Doc : `docs/dc/381-butin-serveur-etude.md`. Spec : `specs/262-butin-serveur/`. Mesures hors dépôt : `../scratch/p262s/`.
- newserv lit les AFS V2 et l'ItemPMT V2 de l'image tels quels, mais seulement 40 entrées (Ep1) de nos 80. Il tire le
  butin d'après sa carte : rien pour l'Ep2 sans un chemin à part (rt_index et étage de la 6x60). Export proposé : copie des
  quatre fichiers de l'image, hors dépôt. Un serveur = un équilibrage (gc).
- Risque d'aujourd'hui, partie V2.5 même en Ep1 : Grinder sur une arme ajoutée, outil « Use » porté, mag porté, achat
  d'un objet porté, disque 16+ (HUnewearl, RAmarl en gc) : exception de newserv, donc déconnexion. Lu, non essayé.
- Mode serveur : newserv permet les rares en quête (défi seul interdit). La règle 16 en ligne serait levée.
- Découpage 263 à 269 proposé ; six décisions pour l'utilisateur (doc 381 §5). Rien poussé, rien commité dans newserv.

## Phase 287 — `--equilibrage gc` par défaut (2026-12-22)

Décision de l'utilisateur : sans option, toute chaîne prend les tables du GC ; `--equilibrage ep` garde l'Enhancement Pack.
`tools/dc/equilibrage.py` (DEFAUT = "gc", aussi pour un outil lancé seul). Tests : `test_equilibrage` (défaut gc, ep
explicite) et `test_items176` (`fichiers()` construit en ep). Aucun test de Lieux à toucher : les siens posent déjà le
choix. Sur 5a62922, zone249 sans option = ancienne gc (58796721…), avec `--equilibrage ep` = ancienne ep (25d0d4ae…).
Docs 377 et 21.

## Phase 284 — Banc : variante imposée en épisode 1 côté DC (2026-12-22)

Doc : `docs/dc/369-banc-variante-ep1.md`. Défaut du banc, pas du jeu : en épisode 1, `quest_floor_maps_active` vaut 0 et
le banc n'imposait la variante qu'à 3. Les essais vides étaient en variante [0,1]. Corrigé (variante écrite à 0 aussi,
relue après chargement). Forêt 1 Ultimate : ep 4 Booma, gc 2 Booma, à chaque essai. Écart ouvert : le Booma frappe
toutes les 45 trames sur DC, 97 sur GC.

## Phase 296 — Socle du fichier PSO_V25__SYS (2026-12-22)

Doc : `docs/dc/411-sauvegarde-socle.md`. Spec : `specs/296-sauvegarde-socle/`. Module `ext/sauve296`, option
`--sauvegarde v25|v2` (`tools/dc/sauve296.py`, défaut v25).
- Fichier `PSO_V25__SYS`, 20 blocs : image d'origine + bloc d'extension 0xE84 (`P25S`, CRC-32). Trois mots posés (nom,
  blocs, saut de « CONTINUE » 8C03FA30), dix fonctions recompilées de leurs preuves.
- Conversion à sens unique au « CONTINUE » : lecture seule de `PSO______SYS`, écriture du nouveau. VMU pleine :
  `TAdVmuSpace`, rien d'écrit. Compteurs de matériaux estimés d'après les stats contre les gains de la Ver.2 d'origine
  (copie de 9 000 octets en gc), bornés à 250 / 150.
- Invariants FICHE et SAUVE paramétriques (nom, blocs, bloc scellé). `tests/test_sauve296.py`.
- Flycast (image gc) : conversion au « CONTINUE », ancien fichier identique à l'octet, nouveau de 20 blocs, rechargé ;
  VMU pleine : écran de place, rien d'écrit. Premier essai : la conversion était dans `frontend_check_vmu_space`,
  appelée seulement par « NEW GAME » ; corrigé par le mot 8C03FA30.
- Reste : banque (297, doc 412) et limite des matériaux (298, doc 413), session Objets. Suite : 881 tests, 0 échec.

## Phase 295 — Une sauvegarde propre à notre version (2026-12-22, étude)

Doc : `docs/dc/410-sauvegarde-etude.md`. Spec : `specs/295-sauvegarde-etude/`. Décision de l'utilisateur : fichier à part,
ancien intact, conversion à sens unique.
- Aujourd'hui : `PSO______SYS` (image 0x16FC, CRC-32, chiffrée avec une clé de la flash ; 15 blocs) et `PSO______2GC`
  (30 blocs). Nom = une chaîne (32 mots) ; tailles posées dans 8C17C53C. Banque : partie 2 +0x244, 60 × 0x18.
- Proposition : `PSO_V25__SYS`, image inchangée + bloc d'extension (banque 61 à 200, compteurs de matériaux, réserve),
  20 blocs. Lecture seule de l'ancien fichier au premier lancement.
- En ligne : la banque DC v2 ne part jamais (61/98 sans banque ; 6xBB/6xBD réservées à BB dans newserv). 200 places :
  aucun effet sur newserv.
- Coûts : socle M, banque M, matériaux M, matériau n° 6 M à G (déconseillé), classes G, armes à desceller G (format
  d'objet, pas la sauvegarde). Phases proposées 296 (socle, coordination), 297 et 298 (Objets). Six décisions (§6).

## Phase 288 — Règle 22 : soins des Monomate à Difluid selon la difficulté (2026-12-22)

Doc : `docs/dc/400-soins-difficulte.md`. Code : `ext/regles288/`. Spec : `specs/288-soins-difficulte/`.
- GC relu (8011680C, 801174B0, 8011747C, 80117448) : mates `a + d * (a >> 1)`, Monofluid `a + 25 d`, Difluid `a + 50 d`,
  Tri : plein. Ver.2 : fixes, sauf Ultimate (200/400, 150/350). Écart : Dimate en Ultimate, 500 au GC.
- 8C2584D8 et 8C258958 (v42 de TItemObjHpRecover / TpRecover) recompilées de leur preuve, détournées. Octet 22.

## Phase 289 — Règles 23 et 24 : arme rare trouvée (2026-12-22)

Doc : `docs/dc/401-armes-rares-trouvees.md`. Code : `ext/regles289/`.
- GC 80107650 : pas de grind ni de tirage pour lui ; 801070C0 : toute arme rare non identifiée.
- 8C219200 (grind et son tirage seulement sans la règle 23) et 8C219594 (`groupe > 12 || règle 24`) recompilées.

## Phase 290 — Règle 25 : rares vendus 10 mésètes (2026-12-22)

Doc : `docs/dc/402-prix-rares.md`. Code : `ext/regles290/`.
- GC 8010E180 : rare 80, non identifiée 8 ; la vente paie le huitième.
- 8C1C8370 sert aussi à l'achat, et nos boutiques vendent des rares (phase 176) : seule 8C164128 (liste de vente) est
  recompilée. Achat inchangé.

## Phase 291 — Règles 26 et 27 : mags (2026-12-22)

Doc : `docs/dc/403-mags.md`. Code : `ext/regles291/`.
- GC 8011318C : invincibilité bornée à 900 images (toujours 900, la formule part de 1 200). GC 80112904 : PV bas si
  PV < 10 % et baisse des PV depuis l'image précédente >= 20 % des PV max.
- 8C07DD04 et 8C07E398 recompilées ; PV précédents dans une table de 8 cases de l'extension (pas de champ libre dans le
  mag du Ver.2). Le test à 0 PV du GC n'est pas repris (la mort garde son effet).

## Phase 292 — Photons en pile de 99 (2026-12-22, étude, non fait)

Doc : `docs/dc/404-photons-pile.md`. Pile du Ver.2 par groupe seulement (8C074894), pile de 10 en dur à chaque site,
photons portés dans le groupe 0x0E (105 outils) ; en ligne, newserv et un Ver.2 sans extension bornent ce groupe à 1.
Le faire changerait le code des photons des sauvegardes et désaccorderait l'inventaire en ligne : on passe.

Tests des phases 288 à 291 : `tests/test_regles28x.py` (15 : forme, appelants, et les fonctions sous qemu-sh4, règle à
1 et à 0). `test_regles250` (exemple de numéro libre : 31) et `test_regles25x` (règles 16 à 21) ajustés.
Images (`../scratch/p288/`) : `defaut` (gc) track03 `ecabdff8e1ad5415307961daa231cd4a3f855fd9`, `ep` track03
`c70d48d05ab250d0b3ea7653ec0ff9b0b47f4988`, « contrôle : OK » toutes deux. Suite : 877 tests, 0 échec, 17 sautés.

## Phase 263 — newserv tolérant aux objets portés (2026-12-22)

Doc : `docs/dc/382-newserv-tolerance.md`. Spec : `specs/263-newserv-tolerance/`. newserv local `d4703b64` (non poussé).
- Marque `V25` sur toute partie d'un client 0x2A. ItemPMT de l'image lue à part (`ItemPMT-dc-v25.prs`, facultative).
- Grinder, mag, prix, notifications : table V2.5. Disques : borne laissée au jeu. Outil inconnu : laissé au jeu.
- 6x27, 6x28, 6x5E d'un V2.5 : erreur notée, sous-commande relayée, pas de déconnexion.
- Tests newserv : 17 sur 19, comme avant.

## Phase 264 — Tables de l'image pour un newserv local (2026-12-22)

Doc : `docs/dc/383-newserv-export.md`. Outil : `tools/dc/newserv_export.py`. Test : `tests/test_newserv_export.py`.
- Copie de l'ItemPT, l'ItemCT, l'ItemRT (80, 40, 80 entrées) et l'ItemPMT de la piste 3, sans conversion, avec un manifeste.
- Refus dans ce dépôt et dans decomp ; dans un newserv local, `--newserv` et noms non suivis.
- Image gc : newserv les charge sans erreur. Essais : dossier de lancement à part (`../scratch/p263/ns`).

## Phase 265 — Tables V2.5 dans newserv (2026-12-22)

Doc : `docs/dc/384-newserv-tables-v25.md`. newserv local `b623fd8d` (non poussé).
- AFS de 80 entrées : 40 à 79 lues en épisode 2 (ItemPT et ItemRT). Mesuré : 40 tables Ep2 par mode.
- Partie V2.5 : tables de l'image et ItemPMT V2.5 si elles sont chargées. Tests newserv : 17 sur 19, comme avant.

## Phase 266 — Butin Ep2 tiré par newserv, sans carte (2026-12-22)

Doc : `docs/dc/385-newserv-butin-ep2.md`. newserv local `645f6510` (non poussé).
- `V25_EP2_SOLO` hors quête : type par `rt_index`, zone par l'étage (doc 310), une fois par entité ; carte Ep1 non lue.
- Modes serveur permis si les tables de l'image sont chargées ; défaut CLIENT. Pas de boss de fin fabriqué.

## Phase 267 — Rares en quête en mode serveur (2026-12-22)

Doc : `docs/dc/386-rares-quete-serveur.md`. Décision : suivre le GC. Pas de code.
- newserv n'interdit un rare qu'en défi : en mode serveur, rares permis en quête en ligne, comme le GC.
- Mode CLIENT : règle 16 inchangée (hors ligne seulement).

## Phase 268 — Essais : objets portés et butin serveur en ligne (2026-12-22)

Doc : `docs/dc/387-essais-butin-serveur.md`. Essai : `tests/jeu/butin_serveur.py` (Flycast isolé, newserv local).
- Ep1 V2.5 : Grinder, Easter Egg, mag porté, disque 20, achat : connecté. Témoin d'avant 263 : cinq déconnexions.
- Ep2 : notification d'un rare porté ; mode serveur : ennemi (une fois), caisse, Barba Ray ; le jeu ne tire pas en double.
- Non vu : vrais combats, quête en mode serveur, objets au sol chez le client.

## Phase 269 — Caisses à contenu fixe de l'Ep2, butin tiré par newserv (2026-12-22)

Doc : `docs/dc/388-caisses-ep2-serveur.md`. Décision : donner au serveur nos cartes Ep2. newserv local `7c0524be` (non poussé).
- Le jeu tire ses variantes Ep2 lui-même : le serveur retrouve la caisse par étage, salle et position monde, parmi toutes
  les variantes (unique : 7,3 unités au plus près). Par l'index seul : faux dans 7 574 cas sur 10 203.
- 138 caisses à contenu fixe dans le jeu libre Ep2 (87 d'armes, 51 d'armures) ; 168 dans les quêtes du Labo et q201.
- `newserv_export.py --maps` : `setdatae2.rel`, 32 fichiers d'objets, 22 `n.rel`, manifeste ; test mis à jour.
- Flycast : Temple Alpha (variantes 9 et 10), caisses d'armes et d'armures : arme et armure au sol chez le client ;
  Vaisseau Alpha : six caisses ordinaires au hasard. Témoin sans cartes : mesetas, noté au journal du serveur.
- ctest newserv 17 sur 19, comme avant.

## Phase 300 — Cadence d'attaque du Booma : recul du joueur (2026-12-22, étude)

Doc : `docs/dc/420-cadence-booma.md`. L'IA du Booma est la même sur GC et DC (attaque, attente de 15 trames, recul
calculé). L'écart vient du joueur touché : sur GC, les phases « coup léger » et « coup fort » appliquent la vitesse de recul
(≈ 8 unités par coup), et le Booma doit le rejoindre ; sur DC, elles ne déplacent jamais le joueur, et un contact annule la
vitesse. Vu sans aucune écriture du banc. Proposition : règle générale du recul (bloc 5 à 15), pas codée.
Outil : `tests/jeu/cadence300.py` ; Dolphin permis sur :94 à :99 ; banc : `--ecran-gc`.

## Phase 320 — q216 « Singing by the beach » : traduction (2026-12-22)

Doc : `docs/dc/440-quete-q216.md` (partie commune aux phases 320 à 322). Code : `tools/dc/quest216.py` (ajouts),
`ext/quest320` (F8C5..F8D6), `tools/dc/quest320.py` (non branché). Test : `tests/test_quest320.py`.
- Script traduit, relu ; Labo et q201 identiques à l'octet. Pas dans l'image : PNJ Rappy 0x45, objets 0x24, 0x85, 0x220.

## Phase 321 — q239 « Beach Laughter » : traduction (2026-12-22)

Doc : `docs/dc/441-quete-q239.md`. Script traduit, relu. Pas dans l'image : PNJ 0x33 en Montagne, 0x45.

## Phase 322 — q494 « MAXIMUM ATTACK 2 Ver2 » : traduction (2026-12-22)

Doc : `docs/dc/442-quete-q494.md`. Script traduit, relu (va_call sur la pile, joueur dans un registre). Pas dans l'image :
objets de dix étages hors des règles.

## Phase 299 — Carte en grand et curseur de verrouillage au style GC (2026-12-22)

Doc : `docs/dc/414-carte-curseur-gc.md`. Code : `ext/carte299/`, `tools/dc/carte299.py` (branché dans `zone249.configure`).
- Carte en grand : titre GC (« Mountain Area », cinq langues), aide sur quatre lignes, boussole GC à la place de l'hexagone.
- Verrou : liseré noir du GC (`obj_f_blackcarsol`) derrière le modèle DC, identique au principal du GC. « zako » jamais
  dessiné sur GC : pas porté. Couleurs DC gardées.
- Coût : 4 336 octets d'extension, 11 mots. Vu dans Flycast (jungle Ep2). Pas vu : marque secondaire, autres langues.

## Phase 310 — Campagne d'essais automatiques dans Flycast (2026-12-22)

Doc : `docs/dc/430-campagne-essais.md`. Spec : `specs/310-campagne-essais/spec.md`. Images gc et ep de `zone249.py`,
hors dépôt (`../scratch/p310/`).
- Outils : `tests/jeu/appel_local.py` (appel d'une fonction du jeu hors ligne, talon sur le slot 1 de la vtable du
  joueur), `tests/jeu/campagne.py` (fiche, niveau et EXP, objets, techniques, octet de règle) ; `tests/test_appel_local.py`.
- Vus : règles 0 à 4, 16, 18 à 20, 22 à 27 (octet à 1 et à 0) ; quêtes 5-4 et 6-4 finies, 6-2 (r130 à la mort) ;
  271 à 273 en gc et en ep ; bloc des règles à 01 après une quête.
- Défauts notés, non corrigés : règle 17 (mésètes perdus à la mort, `player_mark_dead`), règle 21 (1 PV après la
  poupée sur une vraie mort). À vérifier : Rabarta 16 à 30 plus faible que le 15 (données du GC). Tempest non conclu.

## Phase 293 — Règles 17 et 21 sur une vraie mort (2026-12-22)

Deux défauts trouvés par la campagne 310. Règle 17 : 8C1EF6B8 mettait les mésètes à 0 sans condition ; le compte est gardé
quand le tas ne tombe pas (GC 801CA8A0). Règle 21 : le 6x31 qui suit la poupée remettait 1 PV ; 8C027910 rend maintenant
PV et PT pleins après la poupée (GC : drapeau 4, 801CA1F8). `tests/test_regles293.py`. Vu dans Flycast. Docs 372 et 375.

## Phase 301 — Règle 5 : recul du joueur touché (2026-12-22)

Doc : `docs/dc/421-recul-joueur.md`. Module `ext/regles301` : quatre mots des mises à jour des coups léger et fort.
- Écarts DC corrigés : vitesse jamais appliquée ; composantes négatives mises à 0 (8C0259F8) ; tout contact bloquait.
  Le test du GC est repris avec la sphère touchée, que 8C052AAC rend et que 8C052F94 jetait.
- Banc : 9,9 unités par coup, comme le GC (Booma, Savage Wolf). Obstacle non traversé.
- Cadence du Booma en Ultimate : 42 → 53 trames ; GC 102, même départ. Seconde cause trouvée : invincibilité après un coup, 30 trames
  sur DC en Ultimate, 60 sur GC hors ligne. Essai en mémoire à 60 : 103. Règle à proposer, pas codée.

## Phase 302 — Pas de puissance des techniques (2026-12-22)

Doc : `docs/dc/422-pas-des-techniques.md`. Corrige la phase 281, en équilibrage gc.
- Les huit pas de la 281 étaient écrits dans des fonctions détournées : jamais lus. Ils sont retouchés dans les copies recompilées ;
  GiFoie et Megid aussi. En jeu : 40 puissances sur 40 égales au GC (10 écarts avant, tous au niveau 15).
- Règle 4 : juste. 470 et 15 sont les valeurs du GC (`PsoV3.dol`).
- `extension.py` refuse une écriture dans une fonction détournée. Audit : aucune autre phase concernée.
- Pas du jeu (`tests/jeu/pas301.py`, doc 421 §3) : un pas toutes les deux images ; 30 par seconde sur DC, 25 sur notre GC (PAL).

## Phase 313 — q216 et q239 dans l'image (2026-12-22)

Doc : `docs/dc/433-quetes-cote-de-nuit-image.md`. Spec : `specs/313-quetes-cote-de-nuit-image/spec.md`.
- `tools/dc/quest320.py` branché dans `zone249.configure` ; q216 et q239 aux rangs 38 et 39, après q201.
- Rappy PNJ 0x45 : `ext/npc313` (fabrique du DC 8C15DE84, ressources du Rag Rappy ; fichiers du modèle posés seuls sur le
  disque). PNJ 0x33 (phase 280) : aussi en jungle en quête. Objets : 0x24 gardé ; 0x01, 0x85, 0x220 retirés (décor) ;
  règles le temps de ces quêtes seulement.
- Labo et q201 identiques à l'octet (123 fichiers comparés à l'image de master). Extension +1 920 octets (marge 138 944).
- Flycast : menu, scènes du Labo, Rappys créés et visibles (q216), vagues de PNJ en Montagne (q239). Pas de plantage.
- q494 : pas entrée. Départs absents sur 7 étages, objets de 4 types, étage 17 inconnu de la chaîne ; proposé en phase à part.

## Phase 303 — Règle 6, invincibilité après un coup léger (2026-12-22)

Doc : `docs/dc/423-invincibilite-coup.md`. Code : `ext/regles303`.
- Hors ligne : 60 pas même en Ultimate (30 sur DC) ; PNJ alliés 120 à 210. En ligne et en bataille : durée du DC gardée.
- Banc Forêt 1 Ultimate : 98 pas en moyenne entre deux coups ; GC 104 ; règle coupée 59.

## Phase 297 — Banque à 200 places (2026-12-22)

Doc : `docs/dc/412-banque-200.md`. Code : `ext/banque297/` (19 détours), ajouts à `ext/sauve296`. Test : `tests/test_banque297.py`.
- Tableau de 200 places dans l'extension. Places 1 à 60 dans l'image d'origine, 61 à 200 dans le bloc de la phase 296.
- Sauvegarde coupée, fiche vidée, fichier converti, bloc refait : les deux moitiés restent d'accord. Nombre recompté à la lecture.
- Quête (8C15BAA0) : le compte faux du doc 271 est corrigé, et l'objet pris ne revient plus au comptoir suivant.
- Liste de retrait de 200 lignes, mesurée : 34 688 octets de tas (11 744 avant). Elle tient.
- Images : gc 3c73d548… (marge 126 976), ep 59216633… (marge 140 096), « contrôle : OK ».
- Vu dans Flycast : liste de 200 lignes, retraits, dépôts, refus du 201e, sauvegarde et rechargement sans perte ni double (doc 412 §8).

## Phase 298 — Règle 28 : limite des matériaux (2026-12-22)

Doc : `docs/dc/413-limite-materiaux.md`. Code : `ext/regles298/`, un test de plus dans la copie de 8C1C93B8 (`ext/items176`). Test : `tests/test_regles298.py`.
- 250 matériaux pour les humains, 150 pour les autres. À la limite : objet grisé, sans message, comme au GC ; jamais consommé.
- Écart au GC : la précision compte dans la somme (six compteurs). L'estimation des personnages convertis suit.
- Compteurs du joueur local seulement, hors bataille et défi. Ils suivent même avec la règle à 0.
- Piège trouvé : un `case` ajouté à une preuve sans table de saut en crée une, que `extension.py` fait viser l'original.
  Contourné par un `if` ; les images n'ont aucun autre cas.
- Images : gc dc36dcc5… (marge 125 632), ep ae63bbc2… (marge 138 752), « contrôle : OK ».
- Vu dans Flycast : limites 250 et 150, objets grisés, PV permis, règle à 0, rechargement (doc 413).

## Phase 312 — Campagne d'essais automatiques, suite (2026-12-22)

Doc : `docs/dc/432-campagne-essais-2.md`. Spec : `specs/312-campagne-essais-2/spec.md`. Images gc et ep de `zone249.py`
(master 7cea5d0), hors dépôt (`../scratch/p312/`). Aucun changement du jeu ni des outils.
- Vus par le vrai chemin : règle 1 au salon (newserv local), règle 2 par la réanimation, règle 16 (rare tombée de caisses
  en quête), écrans du tekker, de « Use » et de la boutique (18, 19, 20, 25), 272 par le menu (gc et ep), portée du
  PARASOL (273), 6-2 échouée après une mort (r253), spéciaux de rang S k = 0 à 4, stats de rang S gc et ep, carte en grand.
- Défaut noté, non corrigé : règle 3 (Lieux) sans effet au vrai lancer, la liste de cibles d'Anti 2 est vide
  (8C0AF604). À vérifier : carte en grand refusée au Labo.
- Correction du doc 430 : Tempest marche (doc 399, phase 294) ; la 310 n'avait pas d'attaque spéciale dans la palette.

## Phase 304 — Règles 3, 5 et 6 en jeu (2026-12-22)

Doc : `docs/dc/424-essais-coups.md`.
- Règle 3 corrigée : Anti 2 soigne le groupe au vrai lancer (second seuil, au verrouillage 8C0D98CC). Portée d'au moins 60, comme le GC.
- Règles 5 et 6 sans défaut : coup fort égal au GC, PNJ allié, deux clients en ligne, règles de bataille.
- `extension.py` : une table de sauts ajoutée par une modification vise la copie.
- Carte au Labo : interdite aussi sur GC.

## Phase 314 — q494 : construite et chargée, hors de l'image pour le tas (2026-12-22)

Doc : `docs/dc/434-q494-image.md`. Spec : `specs/314-q494-image/spec.md`.
- Départs pris au jeu libre de la même carte (étages 2, 3, 5 à 9) ; 0xDE (témoin d'interrupteur) et 0x20F (scie) gardés ;
  0x225, 0x226 (poissons mécaniques, décor) retirés ; étage 0x11 (Tour) admis. Règles le temps de la quête seulement.
- Scie 0x20F hors de la Tour : table de méthodes vide, la console redémarrait à la CCA. Corrigé (`ext/zone184`).
- Flycast : menu, Labo, neuf étages chargés sans plantage. Tas libre au chargement : 15 Ko à la Jungle Est (étage 7),
  236 Ko à 1,1 Mo ailleurs. Seuil 150 Ko : q494 hors de l'image (`quest320.PENDING`).
- Proposé : étendre la phase 197 (classes Ep1 selon les placements) aux quêtes de la zone 0x12. Décision attendue.
- Image : Labo, q201, q216, q239 et menus identiques à la 313 ; seule l'extension change (marge 138 944, inchangée).

## Phase 305 — Les quatre caméras de q201 (2026-12-22)

Doc : `docs/dc/425-cameras-q201.md`.
- Caméras fixes sur des registres flottants : F8D4 pour toutes les quêtes, plus seulement celles de la phase 320.
- Trajet de caméra F8DB porté (opcode DC F8E8) : la scène qui l'emploie ne finissait jamais.
- Somme de q201 changée, le Labo inchangé. Vu dans Flycast.

## Phase 323, correctif — q431 « 7-1:From the Past » redémarrait la console (2026-12-22)

- Plantage livré depuis la phase 218, trouvé en portant q222. L'étage 5 de q431 n'a aucun ennemi : `zone217.quest_dat`
  écrivait une section 2 de 0 octet. Au départ de la quête, le jeu plante en chargeant les placements (`8C1501D4`). La copie
  de longueur nulle par `njMemCopy` est l'explication probable, lue dans le code, pas tracée.
- Corrigé : une section vide n'est plus écrite. Le contrôle de l'image refuse désormais une section vide, et n'admet
  l'absence des ennemis que si le GC n'en place aucun à cet étage.
- Flycast, par l'entrée du comptoir (drapeau 0x225 posé en mémoire) : avant, arrêt sur une exception SH4 ; après, Labo,
  étages 5, 6 et 7 chargés (placés par écriture mémoire, pas à pied).
- Seul `LABO431_J.DAT` change (32 828 -> 32 812 octets) parmi les fichiers de quêtes de l'image.

## Phase 315 — Classes Ep1 selon les placements aussi en quête ; q494 dans l'image (2026-12-22)

Doc : `docs/dc/435-tas-quetes-jungle.md`. Spec : `specs/315-tas-quetes-jungle/spec.md`.
- Vérifié : en quête, `quest_dat_load` a recopié les placements avant le premier étage (code ; Flycast, Labo 434 : 125
  placements à l'étage 5, dont 17 Sinow Berill, Sinow Beat gardé, 7 Sinow Berill créés et vivants).
- Vérifié : au DC, tout ennemi naît d'un placement de l'étage courant (4 appelants de `enemy_create_table_find`, opcode 8B
  compris). Aucun 8B dans les scripts de l'image ; q222 (hors image) : deux, sans effet hors placements.
- `ext197_load` vaut aussi pour `quest_floor_maps_active` 2 (deux lignes, code de Lieux). Gain en quête : 282 Ko par étage de
  jungle sans classe Ep1, 158 Ko avec Sinow Beat.
- q494 : Jungle Est 15 040 -> 297 344 octets libres ; neuf étages chargés, une vague de l'étage 7 vue. q494 dans `ORDER`.
- Labo, q201, q216, q239 identiques à l'octet (135 fichiers).
- Rebase sur master b937796 ; image reconstruite, contrôle OK. Suite : 1003 tests, 0 échec, 17 sautés.

## Phase 306 — Les « pas vus » contre le GC ; ciel de l'épisode 2 corrigé (2026-12-22)

Doc : `docs/dc/426-essais-gc.md`.
- Toutes les cartes de la zone 0x12 avaient le ciel de `map_jungle04_00` (`map_variations[zone]` lu hors du tableau). Corrigé, 4 mots du jeu.
- Caméras de q201 et Anti (portée 60 dès le niveau 2) : conformes à Dolphin.
- Pas fait : cadence du loup sur GC (aucun coup obtenu), coup fort en 60 Hz, q201 jouée en entier.
- Trouvé : décors `map_*d.dat` non portés (phase 307).
- Suite : 1005 tests, 0 échec, 17 sautés.

## Phase 308 — Le tampon de sommets débordait dans le tas (2026-12-22)

Doc : `docs/dc/428-tampon-sommets.md`. Spec : `specs/308-tampon-sommets/spec.md`.
- Cause : décor fixe translucide (`ext169_draw_static_objects`), sans garde-fou. 0x108320 octets pour 0xF0000 dans l'image tracée.
- Corrigé : `njEndVertex` et `njDirectDrawObject` limités, liste translucide agrandie aux dépens de la percée, même bloc.
- Flycast : point exact sain, interface visible. La Jungle Est (q494) cassait aussi le tas : saine.
- Reste : nappe de reflets de la Jungle Est absente à certains angles ; tenue sur console inconnue.
- Suite : 1010 tests, 0 échec, 17 sautés.

## Phase 323 — q222 « Seat of the Heart » dans l'image (2026-12-22)

Doc : `docs/dc/443-quete-q222.md`. Code : `ext/quest323/`, `tools/dc/quest323.py`, ajouts à `tools/dc/quest216.py`. Test : `tests/test_quest323.py`.
- 34 opcodes du GC de plus ; 10 opcodes neufs du DC, F8D7 à F8E0. Les autres quêtes gardent leur traduction à l'octet près.
- Joueur connu à l'exécution seulement : deux opcodes neufs appellent le gestionnaire du jeu avec la valeur du registre.
- Répliques par PNJ : le DC n'a qu'une table commune ; une table de plus et le mot 8C10DA00.
- Étage 15 du GC à 0xE : 0x10 est déjà la Côte de nuit. Progression par drapeaux 270 à 275, la branche d'origine de la quête.
- La quête demande le drapeau 0x52 (Gal Gryphon vaincu).
- Rebasée sur la 308 (fe20130) : image gc d44bb9f6… (marge 115 104), « contrôle : OK ». Traduction des autres quêtes inchangée.
- Flycast : menu, scène du Labo, les six autres étages chargés ; au moins 392 Ko de tas libre (un compagnon au Vaisseau).
- Côte de nuit : le débordement du tampon de sommets, trouvé ici, est corrigé par la 308. Arrivée refaite : tas sain, interface visible.

## Coordination — Règles restantes du doc 20 (2026-12-22)

Doc : `docs/dc/450-regles-restantes.md`. Accord de l'utilisateur (« Oui ») pour les §3, §4, §5, §7 et la réanimation à mi-PV.
- Relevé sur e8943ac : déjà portés en gc, monstres, placements hors ligne, butin, puissances et bonus d'arme, EXP et gains.
- Restent six lots : R1 réanimation (Objets, règle 29), R2 fin du bloc techniques (Objets, gc), R3 à R5 (Lieux, règles 7
  à 15, plus 30 et 31 prêtés), R6 échanges des quêtes 20 et 21 (Objets).
- Non portés sans nouvel accord : critique, monument, invincibilité en ligne, angle de vue, classes 9 à 11, 4 quêtes Ep1.
- 307 (décors) suspendue : question de l'utilisateur sur le volume envoyé à la puce à la Jungle Est (0x20DA20 pour 0x10F700).

## Phase 309 — Jungle Est : nappe de reflets et ordre des salles (2026-12-22)

Doc : `docs/dc/429-nappe-jungle-est.md`. Spec : `specs/309-nappe-jungle-est/spec.md`.
- La découpe seule ne suffisait pas. Zones nouvelles : salles dessinées de la plus proche à la plus lointaine. Reflets revenus.
- Bande qui sortirait de la liste : objet refusé avant l'écriture ; carte refusée à la construction au-dessus de 0x24000.
- Total envoyé à la puce relevé par étage : au-dessus de sa zone de VRAM sur les vues chargées ; jamais dans l'épisode 1 d'origine.

## Phase 350 — Règles 7 à 9 : Megid de Falz, monstres rares, pièges et plafonds (2026-12-22)

Doc : `docs/dc/460-regles-monstres-pieges.md`. Spec : `specs/350-regles-monstres-pieges/spec.md`. Lot R3 du doc 450.
- Sept fonctions recompilées, trois octets (8C2B7D47 à 8C2B7D49). Hors ligne seulement.
- Vu en jeu : pièges × 1, 2, 3, 6 et plafond. Falz et rares : qemu seulement.

## Phase 351 — Plafonds de stats du GC (2026-12-22)

Doc : `docs/dc/461-plafonds-stats.md`. Spec : `specs/351-plafonds-stats/spec.md`. Lot R4 du doc 450.
- Table 8C2933C8 du GC en équilibrage gc. Plafond de fiche : le plus haut des deux jeux, dans les octets libres de la table.
- Une fiche existante n'est ni marquée ni réduite (qemu). Sauvegarde en jeu : à essayer.

## Phase 324 — q222 jusqu'à sa récompense, balayage de q239 et du Labo (2026-12-22)

Doc : `docs/dc/443-quete-q222.md` §10 et §11. Code : `tools/dc/quest216.py`. Test : `tests/test_quest323.py`.
- Défaut : caméra NaN après la scène d'arrivée au Temple. Un registre passé par `va_call` gardait des bits d'entier. Corrigé ;
  seule q222 change.
- q222 menée du Labo au guichet dans Flycast, avec des raccourcis : 5 000 mésètes annoncés, drapeau 0x111.
- Balayage : 54 étages de q239 et q421 à q438, tas sain. q239, étage 11 : 29 984 octets libres, mais la quête n'y va pas (phase 325).
- Reste : la quête à pied, la Tour, la branche Kireek.

## Phase 325 — Réanimation hors quête à la moitié des PV (2026-12-22)

Doc : `docs/dc/444-reanimation.md`. Spec : `specs/325-reanimation/spec.md`. Lot R1 du doc 450, règle 29.
- 8C02C998 et 8C029A04 recompilées. Moitié des PV, PT inchangés, 4 difficultés ; la poupée rend toujours tout.
- Flycast : vraie mort, 4 difficultés, règle active et coupée. Reste : l'essai à deux.

## Phase 352 — Combat : règles 10 à 14 (2026-12-22)

Doc : `docs/dc/462-regles-combat.md`. Spec : `specs/352-combat/spec.md`. Lot R5 du doc 450, première partie.
- Bonus % et Shifta, Jellen/Zalure, poison, précision à distance, piège d'androïde. Hors ligne seulement.
- Défaut trouvé : le piège d'androïde faisait 0 dégât dans les zones de l'épisode 2. Corrigé par la règle 14.
- Reste : gel et choc (15 et 30).

## Phase 316 — Budget de la zone de paramètres du TA (2026-12-22)

Doc : `docs/dc/436-budget-ta.md`. Spec : `specs/316-budget-ta/spec.md`. Code : `ext/temoin316/`, `tools/dc/temoin316.py`. Test : `tests/test_temoin316.py`.
- Zone de la puce : 0x10F700 par banc, lue (vidage d'origine et Flycast). Kamui l'agrandit jusqu'à 0x14F700 au plus.
- Sonde hors image (Flycast 32 Mo) : liste opaque détournée en RAM, décodée, renvoyée à la puce ; volume rangé estimé par le modèle de lxdream.
- Jeu d'origine, 27 cartes : au pire 0x67984 rangés (Mines 2), 38 % de la zone.
- Nos cartes : Jungle Est 0x17F3B0 à 0x184900, Jungle Nord jusqu'à 0x19D4C8, Côte de nuit 0x1771A4 : au-dessus de 0x14F700.
  Côte et arène v8 entre les deux. Les autres tiennent.
- Remèdes chiffrés : distance 800 (−38 à −57 %, tout sous 0x10F700) ; 1500 sans effet à la Jungle Est ; UV16 −9 % ; bandes idéales −18 à −24 %.
- Témoin console `--temoin-ta` (absent par défaut) : `TA n o TAILLE` en haut à droite ; vu dans Flycast.
- Première passe refaite : le garde-fou 308 des modèles compilés sautait l'opaque détourné (sous-comptage).
- Suite : 1046 tests, 0 échec, 21 sautés.

## Phase 326 — Fin du bloc techniques : PT, classes, MST (2026-12-22)

Doc : `docs/dc/445-techniques-fin.md`. Spec : `specs/326-techniques-fin/spec.md`. Lot R2 du doc 450, en `gc` seulement, sans octet.
- Coût en PT du GC (8C0ADF80 recompilée), bonus de classe des techniques d'attaque, MST entière d'un joueur dans les dégâts.
- 8C047E80 n'est ni recompilée ni détournée : un mot (8C047F98) et une constante (8C0480A0).
- Dolphin contre Flycast : Foie et Grants, mêmes dégâts et mêmes PT.
- Vu en passant, pas porté : les soins ajoutent MST/2 sur GC, la MST entière au Ver.2.

## Phase 353 — Gel et choc : règles 15 et 30 (2026-12-22)

Doc : `docs/dc/463-gel-choc.md`. Spec : `specs/353-gel-choc/spec.md`. Fin du lot R5 du doc 450.
- Chance de 75 % moins la résistance, contre un ennemi. Le choc touche aussi les humains, 300 images. Hors ligne seulement.
- Deux mots changés dans 8C047E80, sans la détourner ; 8C046F74 recompilée.
- Reste : un vrai coup de monstre, vu en jeu.

## Phase 327 — Les huit armes de Montague (2026-12-22)

Doc : `docs/dc/446-armes-montague.md`. Spec : `specs/327-armes-montague/spec.md`. Lot R6 du doc 450, première moitié.
- Huit armes ajoutées à Rifle, Dagger, Claw et Slicer, ids 33D à 344. Fiches, noms et modèles du GC.
- S-BERILL'S HANDS : le second objet du modèle est l'autre main ; dessiné à gauche. RAPPY'S FAN et GAL WIND gardent leur objet lancé.
- Griffes de Booma au nœud 48, comme sur GC. Traînée de main gauche ôtée aux armes qui n'en ont pas (dont RIKA'S CLAW).
- Dolphin contre Flycast : mêmes tables d'ATP. Quatre écarts de portée, notés.

## Phase 328 — Les 20 recettes de Montague (2026-12-22)

Doc : `docs/dc/447-recettes-montague.md`. Spec : `specs/328-recettes-montague/spec.md`. Lot R6 du doc 450, fin.
- Quêtes 20 et 21, cinq langues : 8 recettes ajoutées en anglais, 14 ailleurs (le Ver.2 n'y en a que 6), 15 pour la 21 allemande.
- La 21 allemande a un défaut d'origine : le SHIELD OF DELSABER ne s'obtient jamais. Recette refaite à côté.
- Code d'origine gardé à l'octet ; une étiquette déplacée (426).

## Phase 370 — Essais des points « pas vus » (2026-12-22)

Doc : `docs/dc/470-essais-pas-vus.md`. Spec : `specs/370-essais-pas-vus/spec.md`. Aucun code.
- Quête 21 en anglais et en allemand, menus des huit armes, vente, coûts en PT, plume de RAPPY'S FAN : bons.
- Reverser ne vise pas un PNJ mort : c'est le Ver.2 d'origine. `NpcRevive` (phase 170) le permet, mais n'est pas dans l'image.

## Phase 354 — Les cartes de l'épisode 2 tiennent dans la zone du TA (2026-12-22)

Doc : `docs/dc/464-budget-ta.md`. Spec : `specs/354-budget-ta/spec.md`. Remède au doc 436.
- Distance de vue 800 (700 aux Jungles Nord et Est), coupe élément par élément, brouillard court aux couleurs du GC, bandes recousues.
- Pire vue : 0,90 de 0x10F700 (Jungle Nord), contre 1,52. Quêtes q201, q216, q222, q239 et q494 comprises.
- Arène du Gol Dragon : 1,14 à 0,85, en recoupant moins son sol (phase 174).
- Défaut corrigé : la zone 0x12 lisait un pointeur comme numéro de brouillard ; l'arène devenait noire après une jungle.
- La construction refuse une carte qui voit plus loin que 800 (exception écrite : Vaisseau, 1500 d'origine).

## Phase 317 — PNJ équipiers dans l'image commune (2026-12-22)

Doc : `docs/dc/437-pnj-image-commune.md`. Spec : `specs/317-pnj-image/spec.md`. Demande de la coordination.
- Les patchs de la phase 170 (equipiers, experience, armes, ranimer) sont dans l'image de `zone249.py`, par défaut.
  `--pnj off` les retire : la piste 3 est alors celle d'avant, à l'octet. `--pnj LISTE`, `--pnj-atomiseurs N`.
- Une unité de l'extension (`tools/dc/pnj317.py`), et non plus le dictionnaire japonais. 11 mots, 1 760 octets ; marge 95 040 (master 9391d4c).
- Atomiseur du PNJ hors quête : la règle 29 donne la moitié des PV, Ultimate compris. Doc 290 corrigé.
- Flycast : Reverser et Moon Atomizer relèvent un PNJ mort ; le PNJ relève le joueur ; réserve refaite en ville ; arme gardée.
- Pas vu en jeu : ExpShare ; un PNJ qui court de loin.

## Phase 307 — Décors des cartes de l'épisode 2 (2026-12-23)

Doc : `docs/dc/427-decors.md`. Spec : `specs/307-decors/spec.md`. Demande de la coordination, suite du doc 426.
- Les `map_*d.dat` du GC sont chargés dans la zone 0x12 : particules, lumières, sons, radar, quelques objets. 24 fichiers.
- Le radar ne montre une salle qu'une fois visitée, comme sur GC (comparé dans Dolphin).
- Tas : 197 Ko libres au pire (q201, étage 16). TA et cadence inchangés. Quêtes identiques à l'octet. Extension : 960 octets.
- Laissés : rais de lumière (0x85, modèle à charger), brouillards (0x07), poissons et autres classes absentes du DC.

## Phase 355 — Rais de lumière des jungles (2026-12-23)

Doc : `docs/dc/465-rais-de-lumiere.md`. Spec : `specs/355-rais-lumiere/spec.md`. Suite de la phase 307.
- Objets 0x85 des jungles : constructeur du DC, modèle, échelle et défilement du GC. Teinte mesurée contre Dolphin, même caméra.
- Piège : `cnk_scroll_uv_by_texture_id` fige le jeu avec un modèle converti (bloc de matière avant la bande).
- Tas : 195 Ko libres au pire (q216, Jungle Est). TA 0,79. Cadence : −0,6 image en Jungle Est. Extension : 1 024 octets.

## Phase 371 — Étude des classes HUcaseal, FOmar et RAmarl (2026-12-23)

Doc : `docs/dc/471-classes-gc-etude.md`. Spec : `specs/371-classes-gc-etude/spec.md`. Aucun code.
- Faisable. Équipement et mags suivent les drapeaux ; le travail est dans les tables à 9 lignes, les modèles et l'écran de choix.
- Les modèles 9 à 13 du DC sont les apparences spéciales : les nouvelles classes prennent les lignes 14 à 16.
- FOmar dépasse la place des modèles d'un joueur (39 328 sur 38 144). newserv remplace la classe pour tout DC, V2.5 compris.
- Cinq lots proposés (372 à 376), quatre décisions à prendre.

## Phase 372 — Classes GC : tables et stats (2026-12-23)

Doc : `docs/dc/472-classes-gc-tables.md`. Spec : `specs/372-classes-gc-tables/spec.md`. Option `--classes-gc`.
- Le jeu accepte les classes 9 à 11, avec base, gains, plafonds et attaque du GC. Corps provisoires ; création en 374.
- Absentes en `--equilibrage ep` et avec `--sauvegarde v2` (décisions de l'utilisateur).
- La fin de Dark Falz lisait ses tables par classe, sans borne : couvert. Le bruit de pas dépend aussi de la classe.
- Extension : 11 392 octets, marge 81 664.

## Phase 356 — Image témoin pour la console (2026-12-23)

Doc : `docs/dc/466-image-temoin.md`. Image de master 6828eee avec `--temoin-ta`, et fiche de parcours. Aucun code nouveau.
- Accès rapide par les quêtes d'essai, vérifié dans Flycast, sauf la Côte de nuit.
- Jungle Nord remesurée posée au sol : 0,92 de la zone du TA, et non 0,90. Limite de 0,9 dépassée, sans débordement.

## Phase 357 — Plaques noires du sol de l'arène du Gol Dragon (2026-12-23)

Doc : `docs/dc/467-plaques-sol-arene.md`. Étude seule, aucun code changé.
- Cause : Flycast, réglage par défaut, trie par triangle et dessine une couche du dessous après celles du dessus. Prouvé à images égales.
- Le jeu demande le tri par pixel à la puce : la console ne devrait pas avoir ces plaques.

## Phase 373 — Classes GC : modèles et textures (2026-12-23)

Doc : `docs/dc/473-classes-gc-modeles.md`. Spec : `specs/373-classes-gc-modeles/spec.md`.
- Vrais corps de HUcaseal, FOmar et RAmarl, 18 costumes et 25 peaux. Huit tenues comparées à Dolphin.
- FOmar tient dans la tranche d'un joueur sans l'agrandir : bandes refaites, 12 sommets retirés à une coiffure.
- `/PSO/EP2` était plein : 448 places.
- TA à quatre joueurs en Jungle Nord : 0,96, avec ou sans les classes GC. Tas : 805 Ko libres au plus bas.
- Extension : 33 632 octets de plus, marge 48 032.

## Phase 390 — Test global de l'image commune, DC contre GC (2026-12-23)

Doc : `docs/dc/480-test-global-dc-gc.md`. Spec : `specs/390-test-global/spec.md`. Demande de l'utilisateur. Aucun code de jeu.
- Image de master 6828eee. 23 arrêts (16 Ep2, 6 Ep1, Ultimate) dans Flycast et Dolphin : même étage, même variante, même endroit.
- Aucune panne. Monstres et fiches identiques au GC, Normal et Ultimate. Sauvegarde 296, en ligne Ep2, quête q201 : bons.
- Écarts : murs d'Olga Flow absents, ciel de Barba Ray noir, joueur sombre en plein air Ep2, décor du CCA, portes des Fonds marins,
  terminal de la Côte, couleur du mag.
- Planche contact, film côte à côte de 7 min 50, une vidéo par arrêt : `../scratch/p390/`.
- Outils de test : `tests/jeu/tour390.py`, `quete390.py`, `console390.py`.

## Phase 374 — Classes GC : écran de création et sauvegarde (2026-12-23)

Doc : `docs/dc/474-classes-gc-creation.md`. Spec : `specs/374-classes-gc-creation/spec.md`.
- Douze classes à l'écran de choix, ordre du GC. Portraits du GC ; descriptions et hexagones écrits par nous.
- Menus de costume et de peau : pages de dix, car 18 et 25 choix sortaient du cadre.
- HUcaseal, FOmar et RAmarl créés, sauvés et relus dans Flycast.
- Marge de l'extension : 39 872 octets.

## Phase 377 — Couleur du mag dans la fiche recopiée du GC (2026-12-23)

Doc : `docs/dc/477-mag-fiche-gc.md`. Spec : `specs/377-mag-fiche-gc/spec.md`.
- Mag de Tali rouge sur DC : défaut de `tools/fiche_gc_dc.py`, pas du jeu. Corrigé dans l'outil ; vert dans Flycast.
- La synchro et le QI du mag recopié étaient faux aussi.

## Phase 391 — Dolphin sur la carte graphique par VirtualGL (2026-12-23, coordination)

- Cause de la lenteur du banc GC : Xvfb n'a pas de carte graphique, Dolphin dessinait en OpenGL logiciel (llvmpipe).
- VirtualGL installé par l'utilisateur. `vglrun -d egl` dessine sur la carte par EGL, sans serveur X sur la carte ;
  l'image est recopiée dans Xvfb. Rien ne s'affiche sur le bureau, espace réseau vide inchangé.
- Écran titre, mêmes réglages : 100 % de vitesse (max 1160 %) avec VirtualGL, 76 % sans. En jeu, la tournée 390 était à 0,2 fois.
- `tests/jeu/dolphin.py` passe par `vglrun -d egl` s'il est présent ; `PSO_DOLPHIN_GPU=0` garde le rendu logiciel.
  Banc essayé : Dolphin démarre, intro photographiée. Essais : `../scratch/p391/`.
- Flycast aussi : `tests/jeu/pilote.py` lance `vglrun -d egl /usr/bin/flycast` si VirtualGL est présent ;
  `PSO_FLYCAST_GPU=0` garde llvmpipe. Écran titre, avance rapide, cœurs 0-3 : 125 images/s en logiciel, 170 à 184 sur la
  carte (RTX 5070 Ti, OpenGL 4.3, lu dans flycast.log). Même image à l'œil. Le processeur ne dessine plus.

## Phase 375 — Classes GC en ligne : newserv (2026-12-23)

Doc : `docs/dc/475-classes-gc-reseau.md`. Spec : `specs/375-classes-gc-reseau/spec.md`.
- newserv local, `feature/dc-v25`, commit `4a6c42fd`, jamais poussé. Les V2.5 voient les trois classes ; un disque d'origine voit
  HUcast, FOnewm et RAmar, aussi sur les cartes de guilde.
- L'image commune annonce encore 0x26 : les V2.5 ne se reconnaissent pas sans la phase 181. Décidé ensuite : phase 378.

## Phase 376 — Classes GC : mesures et fin du lot (2026-12-23)

Doc : `docs/dc/476-classes-gc-mesures.md`. Spec : `specs/376-classes-gc-mesures/spec.md`.
- Défaut trouvé en q216 : équipiers GC invisibles. Le jeu copiait 97 Ko de petits modèles pour les reloger, avec 88 Ko libres.
  `ext/petits376` les reloge sur place, dans toutes les images. Équipe chargée, 192 480 octets libres.
- TA, Jungle Nord à quatre : 0,997, contre 0,979 avec les classes d'origine. Au-dessus de 0,9 dans les deux cas : phase 358 de Lieux.
- Fin de Dark Falz et vestiaire vus. `fiche_gc_dc.py convertir --classes-gc`.

## Phase 378 — L'image commune annonce toujours 0x2A (2026-12-23)

Doc : `docs/dc/478-version-0x2a.md`. Spec : `specs/378-version-0x2a/spec.md`. Décision de l'utilisateur.
- `ext/version378`, dans toutes les images de `image260`. Essai à trois consoles bon, sans écriture en mémoire.
- Un serveur qui ne connaît pas 0x2A peut refuser le disque. Une image sans classes GC reçoit quand même les classes 9 à 11 :
  `ext/repli378` les y ramène à HUcast, FOnewm et RAmar.

## Phase 379 — Étude des apparences spéciales du GC (2026-12-23)

Doc : `docs/dc/479-apparences-speciales-etude.md`. Spec : `specs/379-apparences-speciales/spec.md`. Aucun code.
- Deux seulement manquent à la Ver.2 : Flowen (5) et Elly (6). Elles tiennent dans la tranche par joueur.
- Des deux côtés, elles ne s'affichent qu'en ligne, sur une fiche marquée ; seul un serveur les donne. Décidé par l'utilisateur : par le serveur seulement, jamais hors ligne.

## Phases 400 à 402 — Flowen et Elly (2026-12-23)

Doc : `docs/dc/500-flowen-elly.md`. Spec : `specs/400-flowen-elly/spec.md`.
- PLR et PLS, lignes 17 et 18. `$edit npc flowen|elly` pour un disque V2.5 ; newserv local `d58515f9`, jamais poussé.
- Pour garder l'apparence en équipe : « Quit Game » au salon, puis revenir. Règle de toute Ver.2.
- Douze classes, deux apparences : 24 cas bons. q216 à quatre : équipe chargée.
- TA, Jungle Nord à quatre : 1,005 au pire (0,979 avec les classes GC, même essai). À voir avec la phase 358.
- Tas pendant le chargement, q216 à quatre : 0 refus sur quatre arrivées, 100 128 octets au plus bas (87 840 avec les classes GC).

## Phase 403 — Monuments actifs d'emblée, règle 31 (2026-12-23)

Doc : `docs/dc/503-monuments.md`. Spec : `specs/403-monument/spec.md`. Demande de l'utilisateur.
- `ext/regles403`, un mot (8C0F21B0). Hors ligne seulement. Dernier octet du bloc 8C2B7D40 : il n'en reste plus de libre.
- Aucun script de quête ne touche les drapeaux 40 à 48. La porte des Ruines reste dans la salle de Vol Opt : on ne saute rien.
- Flycast : les trois monuments touchés avant Vol Opt, puis Vol Opt vaincu, sceaux levés, Ruines 1 chargées.

## Phase 404 — Étude : recruter un PNJ au guichet de la guilde (2026-12-23)

Doc : `docs/dc/504-recruter-pnj-etude.md`. Spec : `specs/404-recruter-pnj/spec.md`. Aucun code.
- En ligne : le guichet envoie `$npc N`. Le niveau du joueur se règle chez le client (mot 8C110B74), les stats suivent.
- Une quête qui commence détruit les PNJ. newserv ne vide jamais `npc_types` : places prises pour rien.
- Attend l'accord de l'utilisateur.

## Phase 358 — Distance de vue réglée pour quatre joueurs (2026-12-23)

Doc : `docs/dc/468-vue-quatre.md`. Spec : `specs/358-vue-quatre/spec.md`.
- Jungle Nord à 590, Jungle Est à 600, Vaisseau à 1400, Fonds marins à 520 et 540. La construction refuse une carte au-delà de sa limite.
- Les sondes 316 à 355 ne tournaient pas la caméra : leurs maxima étaient trop bas. Mesures refaites à quatre sur toutes les cartes.
- Tout est sous 0,9 sauf un coin de la Jungle Est : 0,961, sans débordement. La distance n'y change presque rien.

## Phases 405 à 407 — Recruter un PNJ au guichet de la guilde, en ligne (2026-12-23)

Doc : `docs/dc/505-guichet-pnj.md`. Spec : `specs/405-guichet-pnj/spec.md`. Décisions de l'utilisateur : doc 504 §12.
- `ext/guichet406` : « Quests / Recruit a partner », neuf PNJ, aussi pendant une quête. Le guichet envoie `$npc N`.
- PNJ au niveau du joueur (`--guichet-niveau modele` pour l'autre choix), posé derrière lui.
- Défaut trouvé : un PNJ resté loin bloquait les quêtes au Labo. Les PNJ ne comptent plus dans « membres prêts ».
- newserv local `cba4b098`, jamais poussé : places des PNJ libérées au début d'une quête.
- Flycast : Pioneer 2 et Labo, bons.

## Phase 330 — Joueur sombre dans l'épisode 2 (2026-12-23)

Doc : `docs/dc/490-joueur-sombre.md`. Spec : `specs/330-lampes-ep2/spec.md`.
- Les lampes posées dans les cartes de l'épisode 2 sont réglées pour le repère du GC (Y et Z opposés). Le DC éclairait le mauvais côté.
- `ext/lampes330`, un mot (8C0EE074), 96 octets. Direction lue en jeu égale à celle du GC au CCA et à la Montagne.
- Dolphin du banc bridé à la vitesse réelle (`EmulationSpeed = 1.0`) : sur la carte graphique, la vitesse libre rendait les
  appuis de manette trop longs en temps de jeu et faisait rater les menus (remarque de Lieux, phase 330). En rendu
  logiciel, rien ne change : Dolphin reste sous la vitesse réelle.

## Phase 408 — Recruter un PNJ au guichet de la guilde, hors ligne (2026-12-23)

Doc : `docs/dc/508-guichet-hors-ligne.md`. Spec : `specs/408-guichet-hors-ligne/spec.md`.
- Même menu et mêmes PNJ qu'en ligne ; le guichet crée lui-même la commande 6x69.
- Hors quête seulement (décision de l'utilisateur) : une quête crée ses équipiers à une place fixe. Vu : « Magnitude of Metal », place 3.
- Flycast : Pioneer 2 et Labo, bons.

## Phase 331 — Eau de l'épisode 2 (2026-12-23)

Doc : `docs/dc/491-eau.md`. Spec : `specs/331-eau/spec.md`.
- Le GC brouille la texture d'eau avec un bruit animé ; le DC montrait la texture brute, donc de longues stries blanches.
- Bruit cuit dans la texture à la conversion : même taille, aucun coût TA, tas ou mémoire vidéo. Huit banques de textures changées.

## Phases 409 et 410 — S-BERILL'S HANDS #1 et Berill Photon (2026-12-23)

Doc : `docs/dc/509-berill-photon.md`. Spec : `specs/409-berill-photon/spec.md`.
- #1 : 00030E, id 345, modèle de #0. Berill Photon : 030E69, id 346, en boutique une fois sur 30.
- Combinaison du GC, sans condition : #0 équipée + Berill Photon → #1.
- Au GC, #1 est camouflée hors attaque. Au DC : presque transparente (opacité 0,2).
- Le fondu d'arme du Ver.2 pose `CONSTANT_ATTR`, pas `CNK_CONSTANT_ATTR` : une arme opaque n'y devient jamais transparente.
- `fiche_gc_dc.py` : les armes de Montague y manquaient depuis la 327.

## Phase 332 — Ciel de Barba Ray (2026-12-23)

Doc : `docs/dc/492-ciel-barba-ray.md`. Spec : `specs/332-ciel-barba-ray/spec.md`.
- Les calottes du ciel se voient de l'intérieur ; le GC les dessine sans trier les faces, le DC les jetait. Converties à deux faces.
- TA à quatre : 0,467 -> 0,471. Aucun code, aucune mémoire en plus.

## Phase 333 — Murs du puits d'Olga Flow (2026-12-23)

Doc : `docs/dc/493-murs-olga-flow.md`. Spec : `specs/333-murs-olga-flow/spec.md`.
- Un BML avec textures doit avoir l'octet 9 à 1 : sans lui, seul le premier modèle se charge. Tube et rochers corrigés par `bml.write`.
- Le carré gris de l'intro était la roche vue à travers les murs absents.
- Anneaux découpés et compilés comme le tunnel de De Rol Le : combat à 30-31 images/s à quatre, TA 0,668, tas 562 Ko au plus bas.
- Restent : forme 2 à 21 images/s (déjà avant), rectangle blanc d'une attaque, rochers à voir à l'écran.

## Phase 411 — Butin de l'épisode 1 : trois rares et Photon Drop (2026-12-23)

Doc : `docs/dc/511-butin-ep1-corrige.md`. Spec : `specs/411-butin-ep1/spec.md`.
- RICO'S EARRINGS, C-bringer's Right Arm, Delsabre's Left Arm : mêmes codes qu'au GC, noms différents. Ils tombent, et prennent la fiche du GC.
- Classe d'outil 0x1A : Photon Drop dans les deux épisodes. Le disque ne tire jamais cette classe.
- newserv avait le même défaut dans les deux épisodes : corrigé sur une branche locale, à fusionner.

## Phase 412 — Heart Key et AMORE ROSE (2026-12-23)

Doc : `docs/dc/512-heart-key.md`. Spec : `specs/412-heart-key/spec.md`.
- Heart Key (030E6A) : boutique d'outils, une fois sur 31 ; six combinaisons du GC (172 en tout).
- AMORE ROSE (00051A) : modèle du GC, lancée comme MAHU ; de retour dans l'Easter Egg (7/100). Plus aucun cadeau du GC ne manque.
- Flycast : trois combinaisons par le menu, la rose sur deux classes.

## Phase 413 — Gallon's Shop : étude (2026-12-23)

Doc : `docs/dc/513-boutique-gallon-etude.md`. Aucun code.
- Sans pile, le sac de 30 cases ferme les paliers à 50 et 99 Photon Drops et les trois rangs ES. Restent l'échange simple et le +5 %.
- Il manque au Ver.2 surtout un opcode pour choisir un objet du sac. Quatre décisions attendent l'utilisateur.

## Phase 334 — Téléporteurs de la Jungle (2026-12-23)

Doc : `docs/dc/494-teleporteurs-jungle.md`. Spec : `specs/334-teleporteurs-jungle/spec.md`.
- La structure orange du Centre de contrôle est le téléporteur principal 0x020A, jamais posé. Ajouté, avec son menu : étages 6, 8, 9.
- Les téléporteurs de la Jungle avaient l'aspect de la Forêt : modèle du GC, rouge ou bleu selon le placement (jeu libre).
- Distance de dessin gardée à 400 (GC : 550) : sinon la Jungle Nord passe 0,9 de TA.
- La boîte bleue est le terminal, à traiter avec celui de la Côte. La porte sans lueur est un choix (doc 282).

## Phase 414 — Gallon's Shop en ligne : complément d'étude (2026-12-23)

Doc : `docs/dc/513-boutique-gallon-etude.md` §9. Spec : `specs/414-boutique-gallon-en-ligne/spec.md`. Aucun code.
- newserv accepte des quêtes traduites en version DC (216, 494, 223, 224 ; essai sur une copie). Il faut un numéro différent de la version GC.
- q223 se traduit déjà sans opcode neuf, hors compteurs. q224 demande une carte non portée, `map_seabed01_02`.
- Pile de 99 : neuf lieux à changer dans le jeu, une conversion sans retour, une limite propre à la V2.5 dans newserv.

## Phase 415 — Photons du GC en piles de 99 (2026-12-23)

Doc : `docs/dc/515-pile-99.md`. Spec : `specs/415-pile-99/spec.md`. Test : `tests/test_pile415.py`, `tests/jeu/pile415.py`.
- Photon Drop, Sphere, Crystal : codes du GC, piles de 99 au sac et en banque. Conversion au chargement, sans retour.
- Piège : le ramassage détruisait l'objet au-delà de 10 (8C0E7714, méthode virtuelle absente du relevé 414). Vu en jeu, corrigé.
- newserv : branche locale `phase415-photon-stack`. À déployer avec l'image, avec les tables et `ItemStackLimits`.

## Phase 335 — Terminal à écran vert (2026-12-23)

Doc : `docs/dc/495-terminaux.md`. Spec : `specs/335-terminaux/spec.md`.
- La boîte bleue du Centre de contrôle et le terminal gris de la Côte : même objet, qui a un autre modèle dans ces zones sur GC.
- Le dessin Easy du DC éclaire tout sommet à normale, même « sans lumière » : `tools/convert/unlit.py` réécrit ces sommets.
- Jungle Est remesurée à son pire point : 0,939 (0,961 avant).

## 2026-12-24 — test_pnj instable (coordination)

`test_jeu_pilote.test_pnj` échouait une fois sur deux depuis le 23 (« 9 not less than 9 : poison »). Le jeu n'est pas en cause :
le PNJ prend son mate une ou deux images après la mise des PV à 40 %, et le test lisait le sac après. Lecture déplacée avant.
5 passages sur 5 bons. Le lien avec Flycast 2.7-2 n'est pas prouvé. Doc 290 §4.

## Phase 416 — Compteurs de quête et The East Tower en ligne (2026-12-24)

Doc : `docs/dc/516-compteurs-east-tower.md`. Spec : `specs/416-compteurs-q223/spec.md`. Test : `tests/test_quest416.py`, `tests/jeu/tour416.py`.
- Les 16 compteurs du GC sont dans la réserve de `PSO_V25__SYS` ; opcodes F8E1 et F8E2 (`ext/quest416`).
- Première quête servie par newserv à la V2.5 : numéro 9223, hors de l'image. Le guichet en ligne du Labo la propose et la lance.
- Fin de la Tour : le script attend un joueur **qui court** (`get_player_state` = 3) après la mort de l'Epsilon. C'est ainsi au GC.
- `$qcall` de newserv (commande AB) déconnecte un client Dreamcast : ne pas s'en servir.

## Phase 417 — Gallon's Shop en ligne (2026-12-24)

Doc : `docs/dc/517-boutique-gallon.md`. Spec : `specs/417-boutique-gallon/spec.md`. Test : `tests/test_quest417.py`, `tests/jeu/boutique417.py`.
- q204 servie par newserv sous le numéro 9204. Six opcodes neufs, F8E3 à F8E7 et F8E9 (`ext/quest417`).
- Au DC, `item_delete2` (B6) n'agit qu'à l'image suivante : un script qui supprime « jusqu'à -1 » sans pause inonde le serveur et perd la connexion.
- Le Ver.2 n'a pas d'objet emballé : service d'emballage retiré des menus.

## Phase 336 — Portes des Fonds marins (2026-12-23)

Doc : `docs/dc/496-portes-fonds-marins.md`. Spec : `specs/336-portes-fonds-marins/spec.md`.
- Les Fonds marins avaient la porte du Temple : les deux portes du GC (épaisse, fine) la remplacent, avec leurs lampes et leur son.
- Épaisse ou fine se déduit de la place dans la salle : placements et quêtes inchangés.
- L'ancien son était celui du Mericarol.
- Onze portes en vue aux pires points : une seule face dessinée, et une image au-delà de 250 unités, pour rester sous 0,9 de TA.

## Phase 337 — Vues des comptoirs du Labo (2026-12-23)

Doc : `docs/dc/497-guichet-labo.md`. Spec : `specs/337-guichet-labo/spec.md`.
- Le décor noir au guichet du Labo : la caméra prenait les vues de Pioneer 2. Les sept comptoirs étaient touchés.
- Le GC a une deuxième série de vues pour le Labo : reprise, un mot du jeu modifié.

## Phase 338 — Restes d'Olga Flow (2026-12-24)

- Carrés blancs de la forme 1 : quatre images de particules du GC manquaient au DC ; elles empruntent quatre places dans l'arène.
- Une planche de 16 vignettes dans une place d'une vignette bloque le jeu : chaque image va dans une place de même genre.
- Forme 2 : 21 → 31 images/s à quatre en combat. Les objets de la salle, tous centrés, n'étaient jamais écartés ; ils sont découpés.
- Rochers de la forme 2 : vus. Doc 498.

## Phase 339 — Fonds marins hauts, carte _02 (2026-12-24)

- `map_seabed01_02` est la variante 28 de la zone 0x12, pour la quête 224. Doc 499.
- À quatre, avec les placements de la quête : TA 0,704, tas 492 Ko.
- Mesurer une carte de quête : forcer la variante ne change pas les placements, choisis au début de la partie.
- Avant la carte : les pièges des cartes _02 du Temple et du Vaisseau avaient un facteur 0 (doc 462).

## Phase 418 — The West Tower en ligne (2026-12-24)

Doc : `docs/dc/518-tour-ouest.md`. Spec : `specs/418-tour-ouest/spec.md`. Test : `tests/test_quest416.py`, `tests/jeu/tour416.py --quete 224`.
- q224 servie par newserv sous le numéro 9224, sur la carte de la phase 339. Aucun opcode neuf.
- Hopkins exige The East Tower finie. Les deux tours ouvrent tous les services de son père dans Gallon's Shop.
- Les objets de carte ne sont pas dans la table des entités : les chercher dans l'arbre des tâches (`tour416.taches`).

## Phase 419 — SEALED J-SWORD se descelle (2026-12-24)

Doc : `docs/dc/519-descellement.md`. Spec : `specs/419-descellement/spec.md`. Test : `tests/test_descelle419.py`, `tests/jeu/descelle419.py`.
- 23 000 victimes, puis « Use » : TSUMIKIRI J-SWORD. Compteur dans les octets du troisième attribut, comme au GC et dans newserv.
- La sauvegarde n'était pas l'obstacle : ces octets sont déjà gardés partout. L'ancien avis « non en ligne » (doc 20) tombe.
- Une épée qui a déjà trois attributs les garde et ne compte pas.

## Phase 340 — Mesures du TA avec les bons placements (2026-12-24)

Doc : `docs/dc/520-mesures-variantes.md`. Spec : `specs/340-mesures-variantes/spec.md`. Outil : `tests/jeu/ta340.py`. Tests : `tests/test_ta340.py`, `tests/test_budget354.py`.
- Carte et placements imposés ensemble, chaque jeu mesuré : la Côte montait à 1,004 et la Jungle Est à 1,007.
- Vue raccourcie : Jungle Nord 460, Jungle Est 520, Côte 650, Vaisseau 1200 et 1300, Fonds marins bas 480. Tout est sous 0,9, sauf la Jungle Est (0,926, exception 0,961).
- Une vue varie d'environ 0,04 d'un passage à l'autre : viser une marge de cet ordre.

## Phase 341 — Quatre quêtes hors ligne de l'épisode 1 (2026-12-24)

Doc : `docs/dc/540-quetes-ep1.md`. Spec : `specs/341-quetes-ep1/spec.md`. Tests : `tests/test_quest341.py`, `tests/jeu/quete341.py`.
- 15 Soul of a Blacksmith, 16 Letter from Lionel, 19 The Retired Hunter, 22 Soul of Steel : au menu, dans les cinq langues, ouvertes aux conditions du GC.
- Les placements du GC servent tels quels ; seuls les scripts sont traduits.
- Traducteur : un bloc à opcode inconnu passait pour des données. Il est maintenant refusé ; aucune quête intégrée n'était touchée.
- `proof_functions` ne suffit pas : sans `hooks`, la fonction refaite n'est jamais appelée. Seul l'essai en jeu l'a montré.

## Phase 420 — Gestes des armes du GC (2026-12-24)

Doc : `docs/dc/530-armes-gc.md`. Spec : `specs/420-armes-gc/spec.md`. Test : `tests/test_armes420.py`, `tests/jeu/armes420.py`.
- Cartes, poupées, projectiles, bazookas, ondes de DARK FLOW, nappe de DARK METEOR, pièces mobiles, portées de visée du GC.
- La vtable d'un objet DC est à +0x18. Un essai sous qemu qui range lui-même la vtable ne voit pas une mauvaise place.
- Un nom importé peut tromper : `dc_player_attack_get_type` (8011E55C) dit « spécial valable », pas « type d'attaque ».
- Matériau : le drapeau 0x10 remplace la couleur, 0x20 l'ajoute. Le jeu jette un triangle entier qui sort de l'écran.

## Phase 421 — Cadre des menus au style GC (2026-12-24)

Doc : `docs/dc/531-cadres-gc.md`. Spec : `specs/421-cadres-gc/spec.md`. Test : `tests/test_cadre421.py`, `tests/jeu/menus421.py`, `tests/jeu/fleche421.py`.
- Fond rayé, plaque du menu Start, reflet des cadres, carte assombrie, flèche du salon un peu plus grande. `obj_f_blackcarsol` y prend la couleur du joueur : ce n’est pas un liseré noir. Couleurs du curseur inchangées (avis de l'utilisateur).
- `njDrawTriangle2D(p, n, 0x60, pri)` attend des triangles séparés, pas une bande. Pour un quadrilatère : `njDrawPolygon2D`, sommets dans l'ordre du contour.
- `// @flags -O4 -cw_inline noauto` : le compilateur ne recopie plus les petites fonctions. Coût final : 1 664 octets.

## Phase 423 — Code froid compilé sans recopie en ligne (2026-12-24)

Doc : `docs/dc/533-code-froid.md`. Spec : `specs/423-inline-selectif/spec.md`. Banc : `tests/jeu/cadence423.py`.
- `-cw_inline noauto` sur 15 sources froides : marge 2 816 -> 8 256 octets. Code chaud identique, cadence identique.
- Essai « tout froid » : marge 56 544, 0,15 % d'images en moins dans Flycast. Choix laissé à l'utilisateur.
- `_nj_vsync_count_` (8C58C960) avance d'un par image dessinée, pas par trame. Pour la cadence, compter les trames de l'émulateur.

## Phase 342 — Mesures du TA restantes, Letter from Lionel jouée en entier (2026-12-24)

Doc : `docs/dc/541-mesures-quetes-boss.md`. Spec : `specs/342-mesures-quetes-boss/spec.md`. Outils : `tests/jeu/ta340.py`, `tests/jeu/lionel342.py`.
- Boss, Tour et cartes _02 : 0,712 au plus. Côte de nuit : 0,909, ramenée à 0,821 par une vue de 650.
- Labo 431, 432 et 435, Jungle Est : 126 à 130 Ko de tas libre, sous les 150 Ko. Signalé, non traité.
- Quête 16 jouée jusqu'aux 4500 Meseta ; le jeu pose lui-même le drapeau de fin.
- Olga Flow : tenir le joueur pendant la mort de la forme 1 annule le passage en salle 2. Attendre avant de mesurer.

## Phase 392 — Deuxième test global, DC contre GC (2026-12-24)

Doc : `docs/dc/482-test-global-2.md`. Spec : `specs/392-test-global/spec.md`. Demande de l'utilisateur. Aucun code de jeu.
- Image de master a100582. 29 arrêts des deux côtés (les 23 de la 390, six pires vues de la 340), six arrêts de classes GC. Aucune panne.
- Les sept écarts de la 390 sont corrigés. Classes GC, TSUMIKIRI J-SWORD, Heart Key, pile de 99 : bons. q204, q223, q224 en ligne : bons.
- Défaut : une salle du Vaisseau Beta _01 presque noire sur DC (déjà sur l'image de la 339). Écarts mineurs : eau des Fonds marins
  opaque, brume du CCA, balises d'un pont de la Jungle Nord, lointain vert menthe de la Jungle Est.
- TA à quatre : Jungle Est 0,942 (sous 0,961), tout le reste sous 0,9. Tas : 207 Ko au plus bas. Extension : 8CFFA4C0.
- Rendu des deux émulateurs sur la carte graphique (VirtualGL). Photos et film : `photos/test-global-392/`.
- Outils de test : `tests/jeu/tour392.py`, `tests/jeu/lancer392.py`.

## Phase 424 — Gallon's Shop : le lot de l'échange (2026-12-24)

Doc : `docs/dc/534-gallon-echange.md`. Le jeu était bon : l'essai de la 392 lisait le sac pendant que les Photon Drops partaient, un par image.
Trois échanges rejoués : 99 → 0, BLUE BARRIER, Heart Key et Monofluid reçus. `boutique417.py --lot` attend le lot et le contrôle.

## Phase 422 — Écrans de titre, de menus et de création du GC (2026-12-24)

Doc : `docs/dc/532-ecrans-titre-creation.md`. Spec : `specs/422-ecrans-gc/spec.md`. Code : `ext/ecrans422`, `tools/dc/ecrans422.py`. Test : `tests/test_ecrans422.py`.
- Titre avec cercles magiques, « EPISODE I&II » et « DREAMCAST EDITION » ; menus d'avant-partie ; création en turquoise. Coût : 3 584 octets, VRAM des textures −919 552 octets.
- `njQuadTextureStart` lit le mélange de couleurs : le régler avant. Fermer chaque série avant d'en ouvrir une autre, sinon seule la dernière se voit.
- Les filets des menus sont dans un fichier du disque (`AdDrawLineTask.prs`), même moteur au GC. Le jeu 3 du DC ne sert jamais.
- `game_mode` : écrire l'écran voulu en 8C42D604 et 1 en 8C42D610 y mène directement (2 titre, 0xA carte mémoire, 0xB mode, 0xC épisode, 0xE connexion).

## Phase 425 — Bancs d'essai plus solides (2026-12-24)

Doc : `docs/dc/535-bancs-solides.md`. `pilote.py` : Xvfb choisit l'écran (`-displayfd`), verrou par nom de partie. Aucun code de jeu changé.
- Deux suites se gênaient par l'écran :97, mais aussi par le dossier de partie : la deuxième effaçait celui de la première.
- Mutations de Gol Dragon : une seule était lente (combat sans fin). Limite de qemu comptée en temps de processeur.

## Phase 343 — Sinow Berill sans Sinow Beat, banc de charge de la mémoire (2026-12-24)

Labo 431, 432 et 435, Jungle Est : environ 121 Ko de tas rendus, extension −32 octets. Banc `tests/jeu/charge343.py` : quatre personnages,
toutes les vagues, arrivées et techniques ; 0 refus de `syMalloc`, creux le plus bas 103 Ko (q494). Sans le correctif : 22 Ko.
Règle adoptée le 2026-12-25 : 0 refus, creux ≥ 64 Ko, bloc ≥ 32 Ko. Doc : `docs/dc/542-charge-memoire.md`.

## Phase 425b — Deux défauts du choix d'écran (2026-12-24)

Doc : `docs/dc/535-bancs-solides.md`, dernière partie. Test : `tests/test_pilote425.py`.
- L'outil fermait le tuyau de `-displayfd` avant la fin de ligne : Xvfb mourait juste après avoir dit « prêt », surtout machine chargée.
- D'un espace réseau à l'autre, Xvfb volait l'écran d'un essai en cours : un `flock` par écran dans `/tmp/.pso-ecrans/`.

## Phase 426 — Les trous du deuxième test global (2026-12-24)

Doc : `docs/dc/536-trous-test-global.md`. Spec : `specs/426-trous-392/spec.md`. Aucun code de jeu.
- q201 hors ligne jouée jusqu'aux 1 000 Meseta (`tests/jeu/reve426.py`). Sauvegarde : conversion et banque de 200 objets relues. En ligne Ep2 : bon.
- Une zone de quête (`TObjQuestCol`) ne se déclenche qu'à l'entrée : un robot immobile dedans attend pour rien.
- Les positions des déclencheurs se lisent sur les objets vivants, pas dans le `.dat`.

## Phase 427 — Échanges à deux en ligne (2026-12-24)

Doc : `docs/dc/537-echanges-a-deux.md`. Spec : `specs/427-echanges/spec.md`. Essai : `tests/jeu/echange427.py`. Aucun code de jeu.
- Pile, Heart Key, BLUE BARRIER, DARK FLOW : bons chez les deux joueurs et au serveur.
- SEALED J-SWORD : le compteur arrive en retard (100 au lieu de 104). La pose n'envoie qu'un numéro, et chaque console compte seule.
  Recréer l'arme avant de la poser suffit (essayé par l'outil). Décision à prendre.
- `banc_gc_dc.dc_monstres` prenait l'autre joueur pour un monstre.

## Phase 428 — Coupure pendant l'échange de Gallon (2026-12-24)

Doc : `docs/dc/538-coupure-gallon.md`. Spec : `specs/428-coupure-gallon/spec.md`. Étude seule.
- La coupure ne fait rien perdre : le script finit sur la console et le lot est sauvé. START pressé aussitôt : 99 → 65 pièces, sans lot.
- Conseil : ôter la pause de la boucle dans la quête 9204 (serveur seulement). Décision à prendre.

## Phase 428b — Échange de Gallon en une image (2026-12-25)

Doc : `docs/dc/538-coupure-gallon.md` §6. Choix de l'utilisateur. La boucle de retrait n'a plus de pause : les 99 pièces et le lot ensemble.
- Trois échanges normaux : 99 → 0 et un lot. Treize coupures avec START : 99 sans lot, ou 0 avec le lot, jamais entre les deux.
- Quête 9204 à refaire et à reposer sur le serveur (hors du dépôt).

## Phase 429 — SEALED J-SWORD posée avec son vrai compteur (2026-12-25)

Doc : `docs/dc/539-pose-epee.md`. Spec : `specs/429-pose-epee/spec.md`. Essai : `tests/jeu/pose429.py`.
- L'épée part au sol comme une partie de pile : objet entier (6x5D), puis retrait de l'original. 112 octets, deux mots changés.
- Vu à trois consoles : pose par le menu, reprise, repose ; à deux : mort du porteur. Le même compteur partout, serveur compris.
- L'image commune garde l'arme en main à la mort (lot PNJ, doc 437) : la chute n'est vue qu'avec la règle d'origine rendue par l'outil.

## Phase 428c — Quantité du lot de Gallon (2026-12-25)

Doc : `docs/dc/538-coupure-gallon.md` §7. Un lot empilable arrivait avec la quantité 0, gardée dans la sauvegarde. La quête 9204 pose 1.
- Essais avant et après, lot seul, carte relue : 0 puis 1. Sur une pile de 5 : 6.
- q137 et q231 ont le même défaut dans leur script : notées, pas touchées.

## Phase 344 — Écarts du test global 392 (2026-12-25)

Doc : `docs/dc/543-ecarts-392.md`. Porte à faisceau des Jungles (0x0202) visible : deux faces et texture débloquée, extension 0 octet.
- Salle noire du Vaisseau Beta : pas un défaut, noire aussi sur GC. Le banc GC à variante imposée garde les objets d'une autre carte.
- Brume du CCA : particules du GC, non portées. Olga Flow en combat : TA 0,665 au plus. Jungle Est : 0,945.

## Phase 345 — Étude : l'épisode 2 à plusieurs humains (2026-12-25)

Doc : `docs/dc/544-ep2-plusieurs-humains.md`. Aucun code de jeu, rien d'essayé à deux.
- Identifiants des ennemis identiques à ceux du serveur sur 24 jeux sur 28 ; Fonds marins : enfants du Sinow Zoa comptés en trop.
- Client estimé à 1,7 à 2,8 Ko, pour 4 576 octets libres. Boss en dernier. Premier jalon proposé : The East Tower à deux.

## Phase 430 — Où gagner de la place dans l'extension (2026-12-25)

Doc : `docs/dc/550-place-extension.md`. Spec : `specs/430-place/spec.md`. Étude seule.
- Environ 43 Ko récupérables sans toucher au tas des zones : table de `/PSO/EP2` compactée (14), noms de textures en condensé (20), ancienne
  table des gains sur le disque (8,8). Calculé, pas construit.
- Les modules marchent au titre et en ville (essai Flycast). Titre et création : environ 7,5 Ko de plus.
- Code mort de l'exécutable : non conseillé. 16 des 40 grands blocs jamais atteints par la lecture du code servent en jeu.
- `/PSO/EP2` : 435 fichiers sur 446 places.

## Phase 346 — Banc à deux consoles (2026-12-25)

Doc : `docs/dc/545-banc-a-deux.md`. Outil : `tests/jeu/deux346.py`. Aucun code de jeu.
- Deux consoles d'épisode 1 s'accordent sur six étages : identifiants, dégâts, PV, interrupteurs. Un état faussé exprès est vu.
- Le jeu n'envoie pas la place des monstres : jusqu'à 222 unités d'écart, déjà en épisode 1.

## Phase 347 — Deux humains dans une partie d'épisode 2 (2026-12-25)

Doc : `docs/dc/546-ep2-a-deux.md`. Extension +160 octets, aucun mot du jeu, serveur local `phase347-ep2-multi` (2bd0b495).
- Le serveur envoie des nombres au hasard et une marque dans la commande 64 ; chaque console en tire les mêmes cartes. Étages 1 à 11 d'accord.
- Défaut corrigé : au début d'une quête, chaque console retirait ses cartes avec son propre hasard.
- Un disque d'origine ne voit pas la partie. Écarts gardés : Mothmants, Recons, Pan Arms, comme le jeu d'origine.

## Phase 436 — Table de /PSO/EP2 réduite en mémoire (2026-12-25)

Doc : `docs/dc/556-table-fichiers.md`. Spec : `specs/436-table-fichiers/spec.md`.
- 12 octets par fichier au lieu de 44. Place libre dans l'extension : 18 560 octets au lieu de 4 576.
- Défaut du jeu d'origine trouvé : la liste de 512 textures de `pvm_texname_buffer_alloc` n'est jamais mise à zéro. Un reste dans l'entrée 240 et
  l'entrée en ville ne finit pas. Reproduit sur l'image 429. Corrigé.
- Banc de charge 343 : 0 refus, creux 106 464, plus grand bloc 104 576.

## Phase 437 — Ancienne table des gains lue sur le disque (2026-12-25)

Doc : `docs/dc/557-gains-disque.md`. Spec : `specs/437-gains-disque/spec.md`.
- Place libre dans l'extension : 27 488 octets, soit 8 928 de plus qu'après la 436.
- Vraie fiche `PSO______SYS` convertie dans Flycast : les six comptes de matériaux sont exacts. Sans le fichier, deux sont faux.
- Banc de charge 343 : 0 refus, creux 106 464, plus grand bloc 83 808. `/PSO/EP2` : 436 fichiers sur 446.

## Phases 431 à 435 — Règles GC mineures (2026-12-25)

Docs : 551 (étude, 36, 37), 552 (38, 40), 553 (39, 42), 554 (41), 555 (43 et bilan). Spec : `specs/431-regles-mineures/spec.md`.
- Bloc d'options de 48 octets : numéros 36 à 43. 32 à 35 refusés (EXT298_PORTE).
- 36 critique sur 500 ; 37 invincibilité en ligne ; 38 Resta à MST / 2 ; 39 rayon 60 ; 40 Anti selon son niveau ; 41 Megid à une cible ;
  42 portée × 2 des classes ; 43 techniques interdites. Hors ligne, sauf 37. 39, 41, 42 et 43 : `--equilibrage gc` seulement.
- 1 536 octets en tout. Essai Flycast de 38, 40 et 43 ; les autres sous qemu.
- Angle de vue de 77° abandonné par l'utilisateur : 1,050 de la zone du TA à quatre personnages.

## Phase 348 — Les deux Tours à deux (2026-12-25)

Doc : `docs/dc/547-tours-a-deux.md`. Essai : `tests/jeu/tours348.py`. Aucun code de jeu ; condition « un joueur » des quêtes levée.
- The East Tower et The West Tower finies à deux consoles, 12 comparaisons sur 12 en accord pour chacune.
- Trois et quatre joueurs, trajet à pied et demande de Hopkins à deux : pas vérifiés.

## Phase 349 — La pointe du TA en Jungle Est (2026-12-25)

Doc : `docs/dc/548-pointe-ta.md`. Aucun code de jeu ; `tests/jeu/charge343.py` corrigé.
- 0,961 et 0,972 : la caméra rejoint les joueurs que le banc vient de téléporter. Les règles 36 à 43 ne sont pas en cause.
- Caméra en place : 0,836 au plus (95 monstres), 0,890 avec les 22 monstres réels massés devant elle.

## Phase 359 — Le Temple Alpha en jeu libre, à deux (2026-12-25)

Doc : `docs/dc/549-temple-libre-a-deux.md`. Extension : 0 octet. newserv local `phase359-ep2-maps` (0f793c0a2), jamais poussé.
- Le serveur lit les cartes, ennemis et vagues de notre disque. Étages 1 et 2 vidés à deux, le second arrivé en cours de partie, sans erreur du serveur.
- Deux écarts du jeu d'origine : bits d'un monstre achevé par les deux à la fois, et Rappy en fuite chez une seule console.
- Caméra en vraie partie (question de la 349) : 0,742 de TA au plus dans les cas mesurés.

## Phases 360 à 363 — Toutes les zones de l'épisode 2 en jeu libre, à deux (2026-12-26)

Docs : 558 (Vaisseau), 559 (CCA, Jungles), 560 (Montagne, Côte), 561 (Fonds marins). Étape 4 du doc 544. Extension : 0 octet.
- Étages 3 à 11 vidés à deux, le second arrivé en cours de partie, sans écart ni erreur du serveur. Au moins un passage à attaque ordinaire par zone.
- 363 seule change le client : 17 mots du jeu. Un joueur qui arrive ne fait plus planter l'autre console (objets au sol, défaut d'origine).
  Tampon des paquets reçus pendant un chargement : 56 Ko au lieu de 128.
- En ligne, carte 21, en plein combat : creux de 70 816 octets, 0 refus, tampon rempli à 15 176 sur 57 344.
- Des cartes du GameCube ont 2 à 4 monstres qui ne sortent jamais : liste au doc 561 §6, pas corrigé.
- À mesurer avant d'ouvrir : q494 en ligne, trois et quatre joueurs.

## Phase 364 — Le Telepipe en épisode 2 (2026-12-26)

Doc : `docs/dc/562-telepipe-ep2.md`. Extension : 288 octets, reste 25 504 ; 10 mots du jeu. Serveur inchangé.
- Revenir de la ville par un Telepipe plantait en épisode 2, depuis la phase 310 : le jeu gardait la zone (18) au lieu de l'étage.
- Retour vérifié aux étages 1 à 11, hors ligne et à deux en ligne.
- L'appareil de la ville affichait un nom de l'épisode 1 (« CAVE 3 » à l'étage 5) : il donne maintenant celui de l'épisode 2.
- Caméra : Telepipe, retour à la vie et arrivée dans une foule, à quatre : TA 0,746 au plus.

## Phase 365 — Le Gol Dragon à deux en ligne (2026-12-26)

Doc : `docs/dc/563-gol-dragon-a-deux.md`. Extension : 32 octets, reste 25 472 ; un mot du jeu. Serveur inchangé.
- Le chef de l'étage envoie chaque action du boss et de ses copies dans le paquet 6x19, que le serveur relaie déjà.
- Six cas à deux, 0 écart d'action, 0 erreur au serveur : entrée ensemble, arrivée en plein combat, chef qui part ou s'éteint.
- Défaut trouvé et corrigé : l'arrivant soignait le boss de ses dégâts passés.
- **Défaut trouvé en phase 366b** : le chef qui sort et revient soigne le boss. Pas d'image de cette phase pour les boss à plusieurs.

## Phase 366 — Barba Ray à deux en ligne (2026-12-26)

Doc : `docs/dc/564-barba-ray-a-deux.md`. Extension : 0 octet, reste 25 472. **Cartes du serveur à refaire avec cette image.**
- Le chef envoie chaque action dans le paquet 6x19, avec les points du boss ; les écrevisses ont les mêmes identifiants partout.
- Sept cas à deux, 0 écart, 0 erreur au serveur, dont un joueur tué, ranimé, tué encore et revenu du Labo.
- La fiche du boss réserve 47 enfants au lieu de 19, comme au GC. Les identifiants du Gol Dragon montent de 28.
- `newserv_export.py --verifier` contrôle que l'image et les cartes du serveur vont ensemble.
- **Défaut trouvé en phase 366b** : le chef qui sort et revient soigne le boss. Pas d'image de cette phase pour les boss à plusieurs.

## Phase 366b — Le chef qui revient dans l'arène (2026-12-26)

Doc : `docs/dc/564-barba-ray-a-deux.md` §8. Extension : 0 octet, reste 25 472. Serveur et cartes inchangés.
- Barba Ray et Gol Dragon : le chef de la partie qui sortait puis revenait soignait le boss chez les deux joueurs.
- Celui qui mène garde maintenant le rôle tant qu'il est dans l'arène ; chaque paquet porte son numéro.
- Gol Dragon : l'arrivant ne lance plus son propre combat pendant sa démo d'entrée.
- Douze cas à deux, 0 écart d'action, 0 erreur au serveur ; points du boss et des copies relevés sur les deux consoles. Suite : 1337 essais, 0 échec.

## Phase 367 — Gal Gryphon à deux en ligne (2026-12-26)

Doc : `docs/dc/565-gal-gryphon-a-deux.md`. Extension : 0 octet, reste 25 472. Serveur et cartes inchangés.
- Le chef envoie l'entrée du script, la place, la vitesse et la cible dans le paquet 6x19 ; même règle « qui mène » que les deux premiers boss.
- Neuf cas à deux, 0 écart d'action, 0 erreur au serveur, dont un joueur tué, ranimé, tué encore et revenu du Labo.
- Mémoire dans l'arène quand B rejoint en plein combat : creux 305 312, 0 refus. Suite : 1337 essais, 0 échec.

## Phase 440 — Objets au sol et mag en épisode 2 (2026-12-26)

Doc : `docs/dc/572-objets-au-sol-ep2.md`. Extension : 32 octets, reste 25 440. Serveur et cartes inchangés.
- Les objets au sol disparaissaient quand on revenait sur un étage de l'épisode 2 : le jeu passait la zone (18) au lieu de l'étage. Corrigé.
- Même confusion pour le mag, dont l'effet « salle de boss » ne partait jamais en épisode 2. Corrigé.
- Hors ligne et à deux, épisodes 1 et 2 : tous les objets sont revus. Banc 343 : 0 refus, creux 106 464 octets.
- Inventaire des 204 fonctions qui lisent la zone. Reste, hors objets : l'arène d'Olga Flow n'est pas comptée comme salle de boss.

## Phase 367b — Olga Flow : la forme 2 prend enfin les coups (2026-12-26)

Doc : `docs/dc/313b-olga-forme2.md`, « Correction ». Extension : 0 octet, reste 25 440 avec la phase 440. Serveur et cartes inchangés.
- Drapeaux de sphère laissés à la valeur GC depuis la phase 193 : forme 2, mags et mines intouchables, boss imbattable même hors ligne.
- Vaincu hors ligne en Normal et en Ultimate ; l'image d'avant échoue au même essai. `tests/test_spheres.py` contrôle toutes les sphères de `ext/`.

## Phase 368 — Olga Flow à deux en ligne (2026-12-26)

Doc : `docs/dc/566-olga-flow-a-deux.md`. Extension : 32 octets, reste 25 408. Serveur et cartes inchangés.
- Celui qui mène envoie l'état du combat, chaque action des deux formes, les chutes de rochers et les mines ; même règle « qui mène » que les autres boss.
- Qui arrive en plein combat entre directement dans la bonne salle, face à la bonne forme, avec ses points.
- Douze cas à deux, 0 écart d'action, 0 erreur au serveur. Mémoire quand B rejoint en forme 2 : creux 263 744, 0 refus. Suite : 1343 essais, 0 échec.
- L'arène d'Olga Flow compte maintenant comme salle de boss. **L'étape 5 du doc 544 est finie** ; l'étape 6 attend l'accord de l'utilisateur.

## Phase 369 — Règles écrites pour les zones de l'épisode 1 (2026-12-26)

Doc : `docs/dc/567-regles-de-zone.md`. Extension : 128 octets, reste 25 280. Serveur et cartes inchangés.
- En ligne, en épisode 2, un piège de dégâts d'androïde valait 0. Il a maintenant la formule du Ver.2 et le facteur de zone du GC.
- Chez les boss de l'épisode 2 : pièges, vol d'expérience et changement de caméra refusés, comme au GC. Sons des pièges rendus.
- Photon blasts : rien à corriger, le paramètre tiré de la zone n'est lu par aucun des deux jeux.

## Phase 441 — Objets tombés sur les planchers hauts (2026-12-26)

Doc : `docs/dc/573-planchers-hauts.md`. Extension : 0 octet. Serveur et cartes inchangés.
- Au Vaisseau, le butin des planchers à plus de 100 de haut tombait sous le sol. Le jeu cherche maintenant le sol de 300 plus haut, comme au GC.
- Calcul sur toutes les cartes : aucun sol bas n'est sous un plancher haut, donc rien d'autre ne change de place.
- Vaisseau, Jungle, Forêt et Caves, hors ligne et à deux : chaque objet est sur son sol. L'image d'avant en laisse 17 sur 38 sous le plancher.
- Vu dans Dolphin : au GC, un monstre tué sur un plancher haut ne lâche rien (22 loups, 0 objet). Règle gardée ; choix à faire par l'utilisateur.

## Phase 438 — Le butin de l'épisode 2 à deux en ligne (2026-12-26)

Doc : `docs/dc/570-butin-a-deux.md`. Aucun changement du client, du serveur ni des cartes.
- Étages 1 à 11, B qui rejoint en cours de partie : même objet sur les deux consoles et au serveur, mésètas égaux, 0 « Ignored error ».
- Magasins du vaisseau : 117 achats et ventes, 42 sortes, mêmes sacs partout.
- Deux défauts trouvés et corrigés à part (phases 440 et 441). Deux limites de newserv notées, sans effet sur les objets.

## Phase 439 — Telepipe et Ryuker, les cas restants (2026-12-26)

Doc : `docs/dc/571-telepipe-restes.md`. Aucun changement.
- Ryuker au bouton, Telepipe du sac, Telepipe en quête : tout marche, hors ligne et à deux.
- `vr494` interdit le Telepipe par son propre script, comme au GC.

## Phase 442 — L'Ultimate de l'épisode 2 à deux en ligne (2026-12-27)

Doc : `docs/dc/574-ultimate-a-deux.md`. Aucun changement du client, du serveur ni des cartes.
- Quatre boss vaincus à deux, ensemble et avec B qui arrive ; étages 4, 7, 10 et 11. 0 écart, butin identique, 0 refus de mémoire.
- Un défaut trouvé chez Barba Ray, corrigé en phase 443.
- À trancher : en Ultimate en ligne, l'onde de sabre d'Olga Flow tue en une fraction de seconde (règle 37, fidèle au GC).

## Phase 443 — Barba Ray : les écrevisses d'une console en retard (2026-12-27)

Doc : `docs/dc/575-ecrevisses-en-retard.md`. Extension : 0 octet, reste 25 280 ; module de zone : +96 octets. Serveur et cartes inchangés.
- La console en retard sort ses dernières écrevisses avant de changer d'action.
- B retardé exprès : l'ancienne image perd 47 écrevisses sur 110, la nouvelle aucune, en Ultimate et en Hard.

## Phase 370 — Les zones de l'épisode 2 à trois et quatre en ligne (2026-12-27)

Doc : `docs/dc/568-ep2-a-quatre.md`. Bancs : `quatre370.py`, `dubwitch370.py`, `sonde370.py`. Aucun changement du jeu.
- Onze étages vidés à quatre consoles, arrivées en plein combat, chef éteint en route ; trois étages à trois consoles.
- Carte 21 (Fonds marins, 11) à quatre : creux et bloc un peu sous la règle du doc 542, sans refus. Tampon : 18 436 octets au plus sur 57 344.
- Dubwitch détruit en l'absence d'un joueur : debout chez lui à son arrivée. Défaut du jeu d'origine, vu aussi en épisode 1. Non corrigé.

## Phase 371 — Les boss de l'épisode 2 à quatre en ligne (2026-12-27)

Doc : `docs/dc/569-boss-a-quatre.md`. Banc : `boss371.py`. Aucun changement du jeu.
- Les quatre boss vaincus : B, C et D arrivent en plein combat, le chef s'éteint, mêmes suites d'actions partout. Un passage par boss.
- Creux le plus bas : 263 552 octets (Olga Flow). Dans la règle.

## Phase 372 — Tampon des paquets à 40 Ko (2026-12-27)

Doc : `docs/dc/577-tampon-40-ko.md`. Quatre mots du jeu ; extension, serveur et cartes inchangés.
- Carte 21 à quatre : creux de 80 832 octets au moins (62 464 avant), 0 refus. À deux : 88 064.
- Plus grand bloc à quatre : 28 384. Exception acceptée par l'utilisateur, pour cette carte à quatre seulement.

## Phase 373 — q494 en ligne, Jungle Est (2026-12-27)

Doc : `docs/dc/578-q494-en-ligne.md`. Banc : `quete373.py`. Aucun changement du jeu.
- À deux et à quatre : étage vidé, 0 écart, 0 refus, creux de 152 896 octets au moins. Dans la règle ; les 47 Ko estimés étaient faux.
- Un Merikle ou un Mericus tiré au sort peut différer entre le jeu et le serveur : le butin suit le type du serveur. Non corrigé.

## Phase 450 — Les quêtes GC en ligne pour la V2.5 : étude (2026-12-27)

Doc : `docs/dc/590-quetes-gc-en-ligne-etude.md`. Outil : `quest450.py` (inventaire). Aucun changement du jeu ni du serveur.
- 140 quêtes GC passées par nos outils : 67 déjà au DC, 26 déjà faites (23 hors ligne seulement), 1 telle quelle, 22 avec un manque de l'outil,
  10 avec un opcode neuf, 14 bloquées (défi Ep2, GBA, emballage, carte).
- En ligne aujourd'hui : 70. Premier gain : servir les 23 quêtes de l'image et q124, après la fusion des branches Ep2 de newserv.
- Sept lots proposés, avec leurs critères.

## Phase 374 — Boss à quatre : restes (2026-12-27)

Doc : `docs/dc/580-boss-a-quatre-restes.md`. Banc : `boss371.py --forme 2 --meurt C|A --ta`. Aucun changement du jeu.
- Un joueur, puis le chef, tué, ranimé, tué encore, rentré en ville, revenu ; arrivées pendant la forme 2 d'Olga Flow ; TA à quatre dans les arènes.
- 0 refus de mémoire, TA de 0,847 au plus. Mêmes actions sur toutes les consoles, sauf une manquée une fois par B chez Olga Flow, non revue au passage suivant.

## Phases 375 et 376 — Merikle et Mericus (2026-12-27)

Doc : `docs/dc/581-merikle-mericus-tirage.md`. Le jeu ne change pas : l'erreur était dans newserv, qui inversait les deux espèces tirées au sort.
- newserv, branches locales : `phase376-mericarand` (182274856) et `phase376-ep2-maps` (da66c6c6e). Pas poussé.
- Vérifié sur un vrai client GameCube en ligne (Dolphin) et sur la V2.5 à deux : les trois espèces concordent.

## Phase 460 — Rares de l'épisode 2 par classe (2026-12-27)

Doc : `docs/dc/600-butin-par-classe-etude.md`. Outil : `tools/dc/sections460.py`, option `--butin-sections classe|gc`, « classe » par défaut.
- Seule `ITEMRT.AFS` change. Mêmes rares accessibles à chaque difficulté, mêmes objets et mêmes taux par monstre. Extension : 0 octet.
- En jeu, Ultimate, Temple : HUmar Skyly, RAmar Purplenum, FOmarl Pinkal ; le tirage du jeu et celui du serveur donnent le rare attendu.
- `newserv_export.py --verifier-tables` compare les tables d'un serveur à celles de l'image. Serveur : tables à réexporter, code inchangé.

## Phase 451 — Réunion des branches newserv (2026-12-27)

Doc : `docs/dc/591-newserv-reunion.md`. Aucun changement du jeu. newserv local seulement, rien poussé, `feature/dc-v25` inchangée.
- Branche `phase451-reunion` (129215cda) : `feature/dc-v25` + `phase347-ep2-multi` + `phase359-ep2-maps`. Aucun conflit ; arbre égal à 0f793c0a2.
- `phase419-unseal` y est déjà. `phase376-ep2-maps` laissée : son seul commit en plus est le correctif Mericarol de la phase 376, en cours.
- ctest : 17 sur 19 ; les deux échecs (outil `bindiff` absent, 15 rejeux) sont les mêmes avec le binaire de base. Cartes : égales à l'image.

## Phase 452 — Les quêtes traduites servies par newserv (2026-12-27)

Doc : `docs/dc/592-quetes-servies.md`. Outil : `quest452.py`, tests `test_quest452.py`. Aucun changement du jeu ni du serveur.
- 24 quêtes servies à la V2.5 (q9000 + n) : les 23 de l'image, lues à l'octet dans l'image, et q124 traduite ici.
- 24 relues sans erreur (script, données, étages, langue) et par newserv ; index du serveur d'essai sans erreur.

## Phase 453 — Banc en ligne des quêtes servies (2026-12-27)

Doc : `docs/dc/593-banc-quetes-servies.md`. Banc : `quete453.py`. Aucun changement du jeu ni du serveur.
- 21 quêtes sur 24 passent à un joueur : menu, prise, tous les étages, mémoire dans la règle (creux 132 896 au plus bas), 0 refus, 0 erreur serveur, fin.
- À deux : q201, q421, q436 passent.
- Ratées : q222 (refusée par son script, drapeau 0x52 absent de la fiche), q216 (guichet sans effet à la fin), q239 (le script repart au retour). Rien corrigé.

## Phase 462 — Plusieurs rares par monstre, une table par classe (2026-12-27)

Doc : `docs/dc/602-plusieurs-rares-etude.md`. Remplace l'échange de la phase 460 ; mêmes options, les deux épisodes.
- Un monstre a une liste de rares. Trois sections HU, trois RA, trois FO, une table par classe : toutes ses armes et tous les objets neutres.
- Taux : meilleur taux du GC pour les classes, plafonné à 87,5 % par monstre (37 cas) ; Whitill a tout, au total du GC. Réglage : `ext/rares462/taux.json`.
- `ext/items176/loot462.cpp` : 384 octets, reste 24 928. Entrées d'`ITEMRT.AFS` de 4 Ko, un mot du jeu, 2 Ko de tas en plus. `gc` : tables d'avant, à l'octet.
- newserv : 8 lignes (`RareItemSet`), branche `phase462-multi-rares`. Nouveau binaire et tables réexportées, ensemble.
- En jeu : tirages du client et du serveur, à deux dans les deux modes, 0 écart.

## Phase 445 — Butin tiré par le serveur : Fonds marins et Olga Flow (2026-12-27)

Doc : `docs/dc/579-butin-serveur-fonds-marins.md`. Client et cartes inchangés. newserv : branche `phase445-ep2-seabed-drops`, `5f9fddf0b`.
- Étages 10, 11 et 13 : aucun butin en mode serveur. Trois octets corrigés ; du butin tombe en `shared` et en `duplicate`, à deux.
- Erreur de la phase 438 : ses essais « serveur » tiraient en fait chez le client. Refaits, 0 écart ; doc 570 corrigé.

## Phase 377 — q224 à la Tour, terminaux de q424 et q429, Gi Gue, Olga Flow (2026-12-27)

Doc : `docs/dc/583-suites-377.md`.
- q224 à deux : Merikle, Mericus et Mericarol d'accord entre le jeu et le serveur. Del Lily à la Tour : réglé par la phase 454.
- q424 et q429 : terminaux venus des capsules rendus muets (un figeait le joueur, un donnait du temps sans limite). Les deux quêtes se finissent. Version complète : phase 379.
- Gi Gue : sa phase n'était pas posée à la création ; dans la mémoire d'un Gi Gue mort, il mourait en naissant sur une seule console. Une ligne.
- Olga Flow : le dernier ordre est rejoué par l'arrivant, ou coupé chez une console en retard. Sans effet durable, rien à changer.
## Phase 454 — Épisode des quêtes servies et zones GC du serveur (2026-12-27)

Doc : `docs/dc/594-episode-quetes-servies.md`. Banc : `menu454.py`. Aucun changement du jeu. newserv local seulement, rien poussé.
- newserv `phase451-reunion` + `phase376-mericarand` (57e29f36d) ; puis `phase454-episode` (d60ba7885) : clés `V25Episode` et `V25FloorAreas`.
- Menu : partie épisode 2, les 23 quêtes de l'épisode 2 seulement ; partie épisode 1, q9124 seule. Banc 453 : q201, q437, q124 réussies.
- quest452 écrit l'épisode et les zones GC (inverse de `GC_AREAS`). Numéro 459 : sans effet, newserv range par numéro de fichier.
- Suite : 1378 tests, 0 échec.
- Puis fusions newserv 445 et 462 (819e295c1). Image 377 : cartes égales, tables réexportées. Butin serveur à deux, étage 10 : réussi.

## Phase 455 — Les trois quêtes ratées au banc 453 (2026-12-27)

Doc : `docs/dc/595-quetes-ratees.md`. Bancs : `quete453.py` étendu, `drapeau455.py`. Aucun changement du jeu, des outils ni du serveur.
- q222 : drapeau 0x52 posé par la fonction du jeu (`quest_flag_set_or_send`) ; réussie, +10 000 mésètas, drapeau 0x111.
- q216 : écran noir = caméra après téléportation, pareil au GC ; pas de fin au guichet (GC aussi) ; réussie, fin « sans objet ».
- q239 : étages 5 à 8 = une scène qui renvoie à 16 (GC aussi) ; le banc la mène à son terme ; réussie, fin « sans objet ».
- Comparé au GC dans Dolphin (sous Xvfb, réseau vide). Aucun défaut des quêtes GC d'origine.
- Suite : 1380 tests, 0 échec.

## Phase 463 — Dégâts croisés entre consoles (2026-12-27)

Doc : `docs/dc/603-degats-croises.md`. Étude ; aucun changement du jeu ni du serveur.
- L'écart de 1 ou 2 points vient du jeu d'origine : 6x0A porte le total des dégâts, et deux coups simultanés se croisent. Le coup suivant répare.
- Disque d'origine : 5 écarts sur 12 coups ensemble, 0 sur 10 à tour de rôle. Un des deux coups croisés est perdu.
- `quatre370.py` n'excuse plus que les écarts expliqués exactement par les paquets. Correctif du jeu chiffré à 172 octets, non posé, non conseillé.
- Autre écart vu : un arrivant en retard d'un coup, l'état des monstres reçu étant plus vieux que ce coup (doc 603 §6 bis). Reste une faute.

## Phase 456 — Les 22 quêtes D (2026-12-27)

Doc : `docs/dc/596-quetes-d.md`. Outils : `quest216.py`, `quest417.py`, `quest450.py`, `quest452.py` ; banc `quete453.py`. Aucun changement du jeu ni du serveur.
- Traducteur : zones de l'épisode 1, clé par fichier (q210, q219), opcodes communs (E7, E8, EC, F855, F856, F873 ; F8EF retiré), registres
  connus à l'exécution (F82B/F82C → EC, opcodes d'un octet → F8D8/F8D9), étiquettes vides → ret ajouté, donnée orpheline finale.
- 9 quêtes servies (q073, q082, q125, q141, q147, q220, q237, q219, q295). Aucune traduction déjà faite ne change ; q124 : 6 `leti 0`.
- Banc à un joueur : 7 réussies. q141 et q220 veulent deux joueurs. Suite : 1398 tests, 0 échec. À deux : aucune ; partie de l'épisode 1 à deux impossible (serveur,
  « more enemies than the client has »), q295 sans fin, q219 pose le drapeau 0x213.
- Restent : PNJ du Labo (q000, q210, q233, q234, q501, q502, q504 ; tables seules, coût au coordinateur), q497 à q500 (carte
  `map_seabed02_02`), q087 (objet 0x152), q999 (quête d'amateur).

## Phase 457 — PNJ du Labo de remplacement (2026-12-27)

Doc : `docs/dc/604-pnj-labo.md`. Outil : `quest452.py`. Aucun changement du jeu ni du serveur.
- Six entrées (type GC, salle) → type DC, comme Paganini. q000, q210, q502 servies.
- Banc à un joueur : q000 et q502 réussies ; q210 sans fin mesurable (cadeau d'objets par un PNJ, pas de guichet).
- Correction : une quête qui ne désigne que le Labo est de l'épisode 2 (q295 servie en épisode 1 à la phase 456 ; rejouée, réussie).
- Restent : q501 (téléporteur de boss au Temple), q233 et q234 (objets), q504 (PNJ 0x26).
- Les 33 quêtes déjà servies identiques à l'octet, sauf le JSON de q295.
- Suite : 1407 tests ; 5 échecs de `test_image_reconstruction` (dossier `p158/work` partagé avec une autre suite en même temps), repassés seuls avec `PSO_WORK` à part : 6 sur 6.
## Phase 378 — Quêtes joignables (2026-12-27)

Doc : `docs/dc/584-quetes-joignables.md`. Bancs : `joindre378.py`, `quete453.py --arrivee`. Aucun changement du jeu ni du code de newserv.
- `quest452.py` reprend le `Joinable` du GC : 14 quêtes joignables. q437 ne l'est pas : 52 000 octets libres à l'arrivée du quatrième, étage 11.
- Une arrivée coûte environ 65 Ko, un moment, aux consoles déjà en jeu.
- q421 finie pour de vrai avec un joueur arrivé en cours.

## Phase 464 — Partie de l'épisode 1 refusée quand B rejoint (2026-12-27)

Doc : `docs/dc/605-partie-ep1-refusee.md`. Banc : `marque464.py`.
- La case du salon vaut 2 pour « épisode 2 » (phase 347), et newserv la tire de 0 à 9 en épisode 1. Une fois sur dix, la console joue l'épisode 2. Aucune fusion en cause.
- newserv : 6 lignes, branche locale `phase464-ep1-mark`. Jeu : la marque demande aussi 1 à côté du 2 (`zone190.cpp`) ;
  l'un ou l'autre suffit en épisode 1. Reste 24 896 octets d'extension.

## Phase 458 — Quêtes servies à deux (2026-12-27)

Doc : `docs/dc/606-quetes-a-deux.md`. Aucun changement du jeu. newserv : fusion locale de la 464 (`phase458-reunion`).
- Réussies à deux : q125, q147, q237, q000, q502, q219. Creux du tas au pire 274 304 ; 0 refus.
- q073, q082 et q295 sont pour un joueur seul : `quest452.SOLO` ajoute `V_NumPlayers == 1` à q082 et q295 (q073 l'avait déjà).
- Drapeau 0x213 de q219 : faute du banc. B gardait les conditions, alors A prenait 5-1. Le banc vérifie maintenant la quête envoyée.
- q141 : script et conversion bons (parole forcée : « Great job »). Deux restes : guichetier non atteint par le bouton A,
  `qexit` (77) qui ne ramène pas au salon en ligne.

## Phase 379 — Terminaux complets des quêtes du Labo (2026-12-27)

Doc : `docs/dc/585-terminaux-complets.md`. Outil : `tools/dc/terminaux379.py` ; banc `tests/jeu/terminaux379.py`.
- Le code des terminaux vient des scripts de zone du GC, lus sur le disque et ajoutés à 15 quêtes. Étiquettes et registres neufs, drapeaux 0x191 à 0x1D6. Autres quêtes identiques à l'octet.
- 57 terminaux sur 57 en jeu ; « Disconnect VR link » 8 sur 8.
- Terminal des arènes de l'épisode 2 : modèle jamais chargé, puis invisible faute de fichier. Corrigé : 24 octets d'extension, 2 fichiers.
- Mémoire : 10 à 17 Ko par quête. À quatre, q435 garde 101 952 octets, q432 104 480.
- Ultime : noms et textes de la version normale au Temple et au Vaisseau.
- Suite (2026-12-28), à deux et après de vrais combats : q421 finie, q425 avec Barba Ray battu. TA à quatre dans son arène : 0,466. « Disconnect VR link » ne marche que pour le premier joueur, défaut du script GC, gardé (doc 585 §5 bis).

## Phase 444 — Ultimate de l'épisode 2 à quatre en ligne (2026-12-28)

Doc : `docs/dc/576-ultimate-a-quatre.md`. Banc : `quatre444.py`. Aucun changement du jeu ni du serveur.
- Quatre boss et étages 7, 10, 11 (cartes 21 et 22), arrivées en plein combat, départ du chef : tout finit, butin identique, 0 refus de mémoire.
- Mémoire sur l'image de master : au pire 78 976 libres et un bloc de 76 768 (carte 21, arrivée de D). Règle tenue.
- Joueur caché et sans action à l'arrivée : défaut d'origine (changer d'étage pendant le fondu d'apparition). Documenté ; `enligne.aller` attend.
- Mericarol : en Ultimate sa bombe est aussi une mort subite, comme au GC. Le banc la retire, le jeu non.
- Coups croisés : deux cas de plus reconnus par le banc (arrivant qui copie le chef ; drapeaux du 6x0A).

## Phase 459 — Finir une quête depuis le script : chiffrage (2026-12-28)

Doc : `docs/dc/607-sortie-de-quete.md`. Étude seule, rien n'est posé.
- Le DC a déjà la sortie : 8C2087E0 `sub6x73_handler` (fondu, puis `is_in_quest = 0` et rechargement), comme le guichet.
- Voie recommandée : un opcode neuf qui pointe sur ce gestionnaire, avec le décodeur sans argument 8C16C6F0. Deux mots de table,
  0 octet d'extension. Autre voie, sans rien au jeu : `qexit` → F85C (dialogue du guichet).
- 13 quêtes servies ont `qexit`, dont 9 où c'est la vraie fin ou un refus.
- q141 : par le côté, à 26 ou 40 et derrière, la guichetière n'est jamais visée (phase 1). La distance n'est pas en cause.

## Phase 380 — « Disconnect VR link » pour tous les joueurs (2026-12-28)

Doc : 585 §5 ter. Écart voulu avec le GC, où seul le premier joueur peut partir.
- `get_client_id` avant `go_floor` dans 8 quêtes : deux octets chacune, rien d'autre ne change.
- À deux, q421 et q425 (arène) : A et B partent et reviennent, consoles d'accord.

## Phase 465 — Sortie de quête : opcode F8EA (2026-12-28)

Doc : `docs/dc/609-opcode-sortie.md`. Voie B du doc 607, choisie par l'utilisateur.
- Jeu : deux mots de table (F8EA → 8C2087E0, décodeur 8C16C6F0), 0 octet d'extension ; manifeste `ext/quest465`.
- Outil : `qexit` → F8EA dans les quêtes servies, `77` gardé dans l'image (refaite seulement si égale à l'octet).
  22 scripts servis changent, aux seuls sites de `qexit`.
- En ligne : q141 finie à deux par le script, q222 et q220 refusent proprement, q295 et q438 finissent hors quête, drapeaux gardés.
  L'autre joueur reste dans la quête. Hors ligne : Labo inchangé.
- q141 : la guichetière n'était pas visée car les bancs se posaient à 22 ; la visée va jusqu'à 20 (15 + 5). Rien à corriger.

## Phase 467 — Gouvernement de l'épisode 1 en ligne (2026-12-28)

Doc : `docs/dc/611-gouvernement-ep1.md`. Outils seuls (`quest452`, `quest216`) ; rien au jeu ni au serveur.
- Tri de la liste du doc 596 §5 : 20 quêtes ont un fichier DC d'origine, déjà en ligne (verdict A du doc 590), non servies en double.
  q105 à q107 n'existent pas.
- Servies : q181 à q186 et q188 (Gouvernement 2-2 à 4-4). Règles : classes absentes tolérées quand le GC ne les crée pas non plus
  (0x57 à la ville, 0xA2/0xA3 aux Ruines 1), `get_player_room` en registre par F8D6, récompense de q185 rattachée à l'étiquette absente 0x14 (comme 7-2).
  Les 36 quêtes déjà servies identiques à l'octet.
- Banc : 7 sur 7 finies à un joueur ; q183 et q186 réussies à deux. 0 refus de mémoire.
- Reste q180 : bloc abîmé lu comme du code ; outil seul, environ 15 lignes.

## Phase 446 — Opcodes du GC, neuf quêtes de plus (2026-12-28)

Doc : `docs/dc/612-opcodes-gc.md`. Code : `ext/quest446` (F8EB à F8F2, 1 408 octets), `tools/dc/quest446.py`. Bancs : `quete453.py`, `opcodes446.py`.
- Débloquées (essais : doc 612 §7) : q087, q203, q211, q229, q230, q232, q235, q236, q488. Restent q127, q207 (PNJ à modèle absent) et q202 (GBA).
- « palettex » est une action de quête sur le bouton X, pas un effet de couleur.
- Deux pertes silencieuses vues en jeu seulement : les affiches du Labo (q211) et les particules F8F3 (q229, q232). Corrigées pour ces quêtes.
- En ligne, le joueur local est lu à l'exécution dans les neuf quêtes. Les quêtes déjà servies le figent encore à 0 : à décider.
- `quatre370` reprend les deux règles d'écart de `quatre444`.
- F8EA est à la phase 465 : `sincos` passe en F8F2 à la fusion. Prochain opcode libre : F8F3.
- Nouvelle règle des quêtes (mémoire et TA à un joueur et ses PNJ) : `quete453.py --ta`. Pire TA 0,813 (Labo de q211), pire tas 136 032, 0 refus.

## Phase 468 — Blocs abîmés en donnée, q180 (2026-12-28)

Doc : `docs/dc/613-blocs-abimes.md`. Outils seuls, 0 octet de jeu.
- Règle : un bloc jamais nommé dont un saut vise une étiquette au-delà de la table est une donnée (`quest216.broken_blocks`,
  relecture `quest452.jump_targets`). q180 servie et réussie à un joueur ; les 43 autres identiques à l'octet.
- Chiffrage (essais hors dépôt) : q504 finie avec 4 PNJ de la ville gardés et 0x33 gardé aux Fonds marins (outil seul) ; q501 jouée
  jusqu'à Barba Ray (écrit d'abord « Gal Gryphon », corrigé en 469), mais l'étage 0xF (Gol Dragon ; le salon au DC) est retiré.

## Phase 466 — Textes Ultimate des terminaux, écran du choix de l'épisode (2026-12-28)

Doc : `docs/dc/610-ultimate-terminaux-ecran-episode.md`. Outils : `terminaux379.py`, `episode466.py`. Bancs : `terminaux2_379.py`, `quete453.py --pnj 3`.
- Terminaux du Temple et du Vaisseau : noms et textes d'Ultimate comme au GC, dans 8 quêtes ; 7 à 9 Ko par quête, 0 octet d'extension.
- Choix de l'épisode : « SELECT EPISODE », sous-titre et textes du GC, cinq langues ; 704 octets d'extension, 0 octet de VRAM.
- « Disconnect VR link » : C et D partent et reviennent à quatre (q421 en Ultimate, arène de Gol Dragon).
- TA à quatre : Gol Dragon 0,85, Gal Gryphon 0,64. Avec un joueur et 3 PNJ : q421 0,447, q430 0,772 au plus ; creux 680 928 et 395 584.
## Phase 469 — q504 et q501 servies (2026-12-28)

Doc : `docs/dc/616-q501-q504.md`. Outils seuls, 0 octet de jeu.
- q504 : 4 PNJ de la ville dans `NPCS_457` ; 0x33 gardé aux Fonds marins pour les quêtes servies seulement (`zone199.QUEST_LIVE`).
- q501 : l'étage 0xF du GC est le Gol Dragon, pas Olga Flow (doc 613 corrigé). Les arènes s'allument par la variante : l'étage 15
  passe à 0x10 comme q087 (`quest446.FLOOR15`), arrivées de boss par quête.
- Les deux réussies à un joueur ; les 44 autres identiques à l'octet ; installées dans `scratch/p458/ns`.

## Phase 381 — Fonds marins bas, carte _02, et q497 à q500 (2026-12-28)

Doc : `docs/dc/608-seabed-bas-02.md`. Banc : `quatre381.py`.
- `map_seabed02_02` : variante 29, avec Deldepth. 446 fichiers dans `/PSO/EP2`, table portée à 464 places, alerte à 456.
- Défaut trouvé : Gibbles, Mericarol et Gi Gue n'apparaissaient pas en quête hors de leur carte du jeu libre. Corrigé pour toutes les
  quêtes de l'épisode 2 (q434, q502, q494 et q222 étaient touchées). Jeu libre inchangé.
- q497 jouée jusqu'au bout à deux : terminal du départ, 440 monstres sur 440, terminal de la fin, réussite.
- Second défaut : avec des PNJ recrutés, le départ restait bloqué (le script attendait leur « Yes »). Corrigé dans les seules boucles d'attente
  de 21 quêtes ; les PNJ de script de q230 ont le même type que les recrutés, d'où cette limite.

## Phase 382 — Validation globale DC contre GC (2026-12-28)

Doc : `docs/dc/617-validation-dc-gc.md`. Bancs : `tour382.py`, `creation382.py`.
- Toutes les zones et tous les boss des deux épisodes, menus, création, à deux, quêtes, PNJ, sauvegarde : aucun défaut bloquant.
- Petits défauts : trouée dans la falaise de la Montagne Ultimate (déjà là en 392) ; débordement à Dark Falz (dans le jeu d'origine).
- Jungle Est, première salle : vert au lieu de bleu, vient des zones de brouillard retirées (doc 427), pas du banc.
- Huit boss menés jusqu'à la victoire, création de personnage validée jusqu'en ville, suite complète verte. À refaire après la 447 : Morfos et Gi Gue.

## 2026-12-28 — Relectures de journaux de newserv (phase 471)

16 sur 16 au lieu de 1 (adresse IP ignorée, pas d'autosauvegarde pendant une relecture), dans un commit séparé.

## Phase 447 — Défauts des quêtes GC déjà servies (2026-12-28)

Doc : `docs/dc/614-defauts-quetes-servies.md`. Outils : `quest452.py`, `quest216.py`, `enemy154b.py`. Bancs : `quete453.py` (places de départ), `quatre381.py`.
- Le joueur local est lu à l'exécution dans 34 quêtes déjà servies ; particules gardées dans q219, q222, q237, q239 et q494.
- Monstres retirés à tort, rendus : q211 et q494 (2 Gi Gue chacune), q438 (4), q235 (1).
- Défaut trouvé : les Morfos placés aux Fonds marins hauts n'étaient jamais créés (q087, q235, q494, q502). Corrigé par la règle de la phase 381, en quête
  seulement ; 32 octets d'extension.
- 45 fichiers servis changent. Jeu libre inchangé.
- Mesures à 1 joueur et 3 PNJ sur sept étages : 0 refus, creux au plus bas 125 568, TA au plus 0,768. Tous les monstres rendus sortent en jeu ou ont
  les mêmes placements qu'un étage vérifié.
- Coupure des bancs après 91 min 37 s expliquée (horloge de la bibliothèque modem). Corrigée dans les bancs seulement ; à voir sur console.

## Phase 448 — PNJ à modèle de q207 et q127 (2026-12-29)

Doc : `docs/dc/615-pnj-a-modele.md`. Code : `ext/npc448/`, `tools/dc/npc448.py`. Client : +544 octets d'extension, +832 de bss.
- q207 : pâtissières (GC 0xFD) par la classe du DC `TObjNpcCloakroomBase`, dans la jungle aussi. Un fichier de modèle de plus sur le disque.
- q127 : PNJ à modèle d'ennemi (GC 0x33) par le PNJ Rappy du DC, modèle changé à la création. Un seul mot du jeu change.
- F92D (voiles de couleur) chiffré, pas livré : 608 octets au plus, un rectangle plein écran.
- Banc : `temple359.sans_vague` accepte un étage sans vague.

## Phase 449a — débordement du tampon des noms de textures (2026-12-29)

Doc : `docs/dc/532-ecrans-titre-creation.md`, § 9. Code : `ext/ecrans422/ecrans422.cpp`.
- Les 34 textures des écrans de la phase 422 avaient un nom factice de 7 octets. Le jeu y recopiait le vrai nom et écrasait « Items » et « fe_obj_komo.nj ».
- Seul effet vu : le titre du menu d'objets de quest417. Les 61 images gardées depuis la 422 sont dans ce cas ; aucune mesure faussée.
- Correction : tampon de 32 octets, test `test_noms_des_textures`. Suite : 1494 tests, 0 échec, 17 sautés.

## Phase 449 — voiles de couleur des quêtes (2026-12-29)

Doc : `docs/dc/621-voiles-de-couleur.md`. Code : `ext/voile449/`, `tools/dc/quest216.py`. Client : +640 octets d'extension, +32 de bss.
- F92D du GC devient F8F3. 23 quêtes servies changent de script, aucun `.dat`. Image et fichiers servis à livrer ensemble.
- TA sous le voile, un joueur et trois PNJ : 0,848 au plus (Labo de q494). Le voile seul coûte 0,001 à 0,002.
- Banc `voiles449.py` : voile tenu, scènes lancées par étiquette, PNJ recréés quand le script les retire, étages sans monstre.

## Phase 474 — étude des armes de rang S (2026-12-29)

Doc : `docs/dc/622-rang-s-etude.md`. Aucun code changé.
- Au GC, les cinq armes ajoutées viennent seulement du mode Défi de l'épisode 2. Aucune quête n'emploie F862 ; F867 ne sert qu'au Défi.
- newserv V2.5 : création, dépôt, reprise, sauvegarde et retour sans déconnexion. Seul le nom manque dans le journal du serveur.
- Défaut trouvé en comparant à Dolphin : le KNUCKLE est un pistolet au DC, des poings au GC.
- Recommandé : les cinq types au menu de prix du Défi de l'épisode 1, KNUCKLE corrigé, nom au serveur. Décisions à l'utilisateur.

## Phase 383 — Brouillards de l'épisode 2 (2026-12-29)

Doc : `docs/dc/620-brouillards-ep2.md`. Code : `tools/dc/fog383.py`, `tools/dc/zone307.py`. Banc : `tour383.py`.
- Les zones de brouillard du GC reviennent à la Jungle Est (salles 7 et 8), à la Tour et aux Fonds marins (accord de l'utilisateur, sur photos).
- Dix entrées du GC vont dans des places jamais remplies de la table du DC. Même table en Ultimate, comme au GC.
- 0 octet d'extension, 160 à 1 344 octets de tas, TA inchangé. Quêtes de l'image et fichiers servis identiques.

## Phase 476 — rang S : menu de prix et KNUCKLE (2026-12-29)

Doc : `docs/dc/623-rang-s-menu-knuckle.md`. Code : `tools/dc/srank476.py`, `ext/srank476/`. Client : +512 octets d'extension, +256 de bss.
- Menu de prix du Défi : 30 types. Le Ver.2 d'origine perdait le dernier (J-CUTTER), faute de place dans le menu ; corrigé.
- KNUCKLE à mains nues : 280 et 529 de dégâts, au GC comme au DC.
- newserv nomme les cinq armes : branche locale `phase476-srank-names`, jamais poussée.
- Étape 9 du Défi jouée jusqu'au prix, avec des états forcés par le banc.

## Phase 480 — Répartir un rare sur plusieurs monstres, étude (2026-12-29)

Doc : `docs/dc/626-repartition-rares-etude.md`. Étude ; aucun changement du jeu ni du serveur, rien essayé en jeu.
- Faisable avec les seules tables, sans code. Les taux ajoutés se comptent par traversée de zone : une part du taux d'origine rendrait courants les rares des monstres rares.
- Conseil : moitié des chances d'origine en plus, 3 monstres pour les classes (2 pour HU en Ultimate, épisode 2), 1 pour Whitill. Un rare précis 1,47 fois plus souvent.
- Place : 3 968 octets sur 4 096. Trois monstres partout demanderaient des entrées de 8 Ko. Plafond et rares d'origine respectés dans les tables d'essai.
- Cinq décisions posées à l'utilisateur.

## Phase 479 — Préparer la publication (2026-12-29)

Doc : `docs/dc/625-preparer-publication.md`. Code : `tests/prives.py`, `tests/run.py`.
- Sans fichiers de jeu, la suite passe : 0 erreur, le reste sauté avec sa raison ; liste de ce qui manque à la fin.
- CDI cherchés par défaut dans `disc/dc/` (`ep.cdi`, `v2.cdi`), ou par `PSO_CDI` et `PSO_CDI_V2`.
- README et `.gitignore` des trois dépôts : fichiers à fournir.
- decomp reconstruit en entier depuis un clone neuf : mêmes sources, exécutable relié identique. Deux défauts trouvés et corrigés.
- solo : scripts de butin réparés ; ils redonnent à l'octet les tables versionnées.

## Phase 478 — Recobox qui restent debout (2026-12-29)

Doc : `docs/dc/624-recobox-au-mur.md`. Aucun code du jeu changé. Banc : `tests/jeu/recobox478.py`.
- Conception d'origine du GC : les quêtes posent ces boîtes dans le mur. Le sabre ne les atteint pas, un tir ou une technique oui. Vérifié dans Dolphin aux mêmes places.
- Avec une technique, q494, q502 et q087 finissent leur étage 10 sur DC. Le banc n'avait qu'un sabre.
## Phase 482 — Progression des quêtes en ligne, étude (2026-12-29)

Doc : `docs/dc/628-progression-quetes-en-ligne.md`. Étude seule, aucun code.
- 160 quêtes DC servies relues (`gset`… `gget`) : 251 drapeaux employés sur 1 024 ; collisions 0x73 (q9073), 0x87 et 0xD9 (q9222)
  avec les quêtes hors ligne du DC, comme au GC.
- Nos 61 quêtes n'ont aucune condition par drapeau, ni chez newserv pour le GC. Le Gouvernement du GC s'ouvre peu à peu hors ligne
  seulement : ses conditions seraient à écrire.
- Le fork newserv sauve déjà les drapeaux à la sortie de partie et les recharge à la connexion. Le rechargement remplace les bits :
  ce qui est gagné hors ligne serait effacé.
- Essai Flycast, compte normal : q9422 (condition F_0213 ajoutée pour l'essai) cachée, q9421 jouée, q9422 visible ensuite.

## Phase 481 — Rares répartis sur plusieurs monstres, taux réglable (2026-12-29)

Doc : `docs/dc/627-repartition-rares.md`. Seul `ITEMRT.AFS` change ; ni code du jeu, ni binaire du serveur. Mode `gc` inchangé à l'octet.
- Chaque rare garde son monstre et son taux, et s'ajoute à trois autres monstres de la zone (un pour Whitill) : 1,47 fois plus souvent (médiane).
- Taux global : un seul nombre, « multiplicateur des rares » dans `ext/rares462/taux.json`, à 1. La même fonction multiplie le fichier d'un serveur seul.
- Le multiplicateur de newserv ne convient pas : il ignore le plafond, et des listes dépassent 100 %.
- En jeu : un rare ajouté tombé d'un monstre tué, ramassé, dans chaque épisode.


## Phase 486 — Vidage du cache d'instructions (2026-12-30)

Doc : `docs/dc/632-cache-instructions.md`. Défaut réel sur le papier (règle du SH-4), sans gel constaté.
- Le chargeur de modules quittait P2 juste après l'écriture de CCR. `ext_ici_p2` attend huit instructions avant de revenir.
- Rien d'autre ne change ; le talon de démarrage respectait déjà la règle.

## Phase 484 — Gel sur une vraie Dreamcast, Flycast strict (2026-12-30)

Doc : `docs/dc/630-gel-console.md`. Outil : `tests/jeu/flycast_strict/`.
- Cause : matériaux Ninja Chunk mal alignés dans nos modèles convertis (exception 0xE0). Corrigé dans `gj2nj.py` ; contrôle d'une image : `tools/convert/alignement.py`.
- Le Flycast strict (caches et alignement du SH-4) devient le défaut des bancs ; `PSO_FLYCAST=normal` pour l'ancien.
- Trois autres défauts trouvés par lui et corrigés : portes des Fonds marins, textures de l'anneau de soin et du piège, animations des PNJ de quête hors de la ville.
- Tournée stricte : 74 passages, 0 faute. Reste l'essai sur la vraie console.

## Phase 485 — Image de diagnostic pour la console (2026-12-30)

Doc : `docs/dc/631a-image-diagnostic.md`. Branches `phase485-diag*`, jamais fusionnées.
- Le jeu affiche les fichiers ouverts, l'adresse du programme et les exceptions. Image à essayer : `scratch/p485/diag-i5`.
- Vérifiée en Flycast strict ; pas encore sur une vraie console.

## Phase 483 — Chaînes du Gouvernement en ligne, drapeaux sur le serveur et sur la VMU (2026-12-29)

Doc : `docs/dc/629-chaines-en-ligne.md`. Spec : `specs/483-chaines-en-ligne/spec.md`. Code : `ext/progress483`, `tools/dc/progress483.py`,
`tools/dc/drapeaux483.py`, `quest452.CHAIN_483`, `quest216.FLAG_REMAP`. Tests : `tests/test_quest483.py`, `tests/test_jeu_chaine483.py`.
- Gouvernement Ep2 : q9421, puis chacune après la fin de la précédente (0x213 + 2k). Ep1 du GC : la case de la chaîne (BB).
  Le disque GC n'a pas de guichet hors ligne du Gouvernement : règle du BB, qui est aussi celle de notre guichet du Labo.
- La 155 n'était pas dans l'image. `ext/progress483` la remplace : tous les drapeaux posés en ligne vont dans la fiche ; `gclear`,
  `grev` et `glet` partent en 6x75 « efface » (comme le BB), sauf sous 0x64 : fiche et serveur effacent aussi. 4 mots, tas inchangé.
- newserv, branche locale `phase483-ou` (non poussée) : chargement automatique en OU, dès le premier salon, fiche du client adoptée.
- Collisions renumérotées (décision de l'utilisateur) : q073 0x73 → 0x3E0 ; q222 0x87 → 0x3E2, 0xD9 → 0x3E4.
- Fin ajoutée aux scripts Ep1 du GC (décision de l'utilisateur) : q9180 à q9188 posent la fin de leur case, comme le BB et les
  natives DC (0x1FB … 0x20F). Essai : q9180 puis q9181 ouvrent la suivante.
- Essai final sur le Flycast strict (master avec la 484) : étapes 1 à 6 réussies, aucune faute ; 0 matériau mal aligné.

## Phase 487 — Butin de l'épisode 2 en jeu libre (2026-12-30)

Doc : `docs/dc/633-butin-ep2-table.md`. Banc : `tests/jeu/butin487.py`.
- Trouvé par le Flycast strict : chaque tirage de butin en jeu libre de l'épisode 2 appelait une adresse fausse, depuis la phase 190.
- La table de fonctions d'ItemDLL est au mot +4 de `item_dll_file`, pas au mot +0. Tirages voulus inchangés.
- Étages 1 à 9 joués en strict, hors ligne ; 1, 3 et 6 en ligne. Pas encore sur la vraie console.

## Phase 488 — Olga Flow : expérience de la victoire, marque de la seconde forme (2026-12-30)

Doc : `docs/dc/634-olga-experience.md`. Spec : `specs/488-olga-experience/spec.md`.
- Trouvé par le Flycast strict : l'expérience de la victoire était lue à l'adresse 0x1C, depuis la phase 193. Le contrôleur reçoit les fiches
  0x2C, comme au GC : 2 700 en Normal, 36 000 en Ultimate, relevés en jeu.
- La marque de la démo 20 était remplacée par un laser sans texture : elle est maintenant dans le fichier de la forme 2.
- Le serveur ne change pas. Pas encore sur la vraie console.

## Phase 484 (complément) — TA de quatre quêtes refaits sur i4 (2026-12-30)

- q211, q235, q494 et q497, 1 joueur + 3 PNJ, avec la sonde corrigée, en strict puis en normal : 0 faute, 0 refus.
- Tas au plus bas : 124 096 (q494). TA au plus : 0,734 (q211, étage 7, en strict). Détail : doc 630 §6.

## Phase 485 (complément) — Image de diagnostic diag-i5 (2026-12-30)

- Base 6c3a774 (phase 488) ; remplace diag-i4. 0 matériau mal aligné ; villes, arènes et butin en strict sans faute (doc 631a).

## Phase 484 (complément) — Tournée complète sur i5, avec combats (2026-12-30)

Doc : `docs/dc/630-gel-console.md` §8. Banc : `tests/jeu/tournee.py`.
- Ep1 dans les quatre difficultés, Ep2 en Normal et Ultimate, seul et avec 3 PNJ, monstres tués et caisses cassées, en strict.
- 236 passages : 0 faute, 0 refus. Tas au plus bas : 136 064, bloc 122 592 (Ep2 étage 11, carte 21, hors ligne).
- Pas vus : la carte 1 de l'épisode 2 avec les PNJ, les combats de boss dans cette tournée. Reste la vraie console.

## Phase 488 (complément) — Olga Flow à deux et boss à quatre sur i5 (2026-12-30)

- Olga à deux, Gol Dragon et Barba Ray à quatre : vaincus, 0 faute stricte, 0 refus. Détail et réserves : doc 634 §3 et §5.
- Olga à quatre : plantage de deux consoles à la mort de la forme 1. Suite : phase 489, doc 635.

## Phase 489 — Olga Flow : plantage en ligne à la mort de la première forme (2026-12-30)

Doc : `docs/dc/635-olga-scene-reseau.md`. Spec : `specs/489-olga-scene-reseau/spec.md`.
- Une console en retard sur le chef dessinait la scène de mort avec des modèles déjà libérés. Défaut du portage, en ligne seulement.
- Reproduit sur une console, corrigé, et vérifié à quatre en strict sur i6. Suite complète verte.
- Ouvert : en strict, une console peut rester muette plus d'une minute ; la liaison bloque, pas le jeu.

## Phase 490 — Labo : les PNJ parlent (2026-12-31)

Doc : `docs/dc/636-dialogues-labo.md`. Spec : `specs/490-dialogues-labo/spec.md`.
- Le script du Labo du GC est traduit et chargé à la place de celui de la ville : 12 PNJ parlent, cinq langues, hors ligne et en ligne.
- Drapeaux : pas de conflit avec la progression (195) ni avec les quêtes (483).
- Écran d'épisode après ONLINE MODE : pas reproduit, pas corrigé ; il faut le détail des écrans vus sur la console.

## Phase 491 — PNJ équipiers et PNJ des quêtes : places dans l'équipe, étude (2026-12-31)

Doc : `docs/dc/637-pnj-places-quetes.md`. Spec : `specs/491-pnj-places-quetes/spec.md`. Aucun code du jeu ni du serveur.
- 21 scripts du disque et 30 quêtes servies posent des PNJ dans les places 1 à 3 (opcodes 0x60, 0x66, 0x7B à 0x7F, 0xCE).
- Même place : le second efface le premier. Recrue sur un PNJ parlant de quête : plantage (strict) ; l'inverse : deux IA.
- Hors ligne, pas de conflit aujourd'hui. En ligne, newserv lit mal 9 quêtes servies (0x7D est en place 3 sur DC, entre autres).
- Proposition : table des places réservées, tirée des scripts, dans le guichet (hors ligne et en ligne) ; environ 0,5 Ko.
- ExpShare vu en strict : 80 % de l'EXP au joueur quand le PNJ achève seul, en jeu libre et en quête.

## Phase 494 — newserv : `$create … ep2` (2026-12-31)

Doc : `docs/dc/640-create-ep2.md`. Branche newserv locale `phase494-create-ep2`. Essais stricts : 0 faute.

## Phase 495 — Connexion rapide dans l'image commune (2026-12-31)

Doc : `docs/dc/641-connexion-image-commune.md`.
- La phase 157 est dans l'extension, active par défaut ; `--connexion-rapide off` rend l'image d'avant, à l'octet.
- SELECT EPISODE après ONLINE MODE : pas reproduit (modem, adaptateur, aucun FAI, serveur absent) ; cause inconnue.

## Phase 493 — Partie en ligne coupée : ne plus perdre d'objets (2026-12-31)

Doc : `docs/dc/639-coupure-en-ligne.md`. Spec : `specs/493-coupure-en-ligne/spec.md`. Banc : `tests/jeu/coupure493.py`.
- Sur i7, une console éteinte en ligne perdait les objets non portés et les mésètas. Règle d'origine contre la copie d'objets.
- Le patch « No item loss » de newserv s'applique, mais 9 de ses 11 retouches visent des fonctions remplacées par les phases 296 et 297.
- Corrigé sur le disque, dans nos copies ; le recevoir en plus du serveur ne change rien. 11 essais stricts, 0 faute.
- Effet voulu du patch, à savoir : un objet posé puis une coupure rend l'objet (copie possible).

## Phase 496 — Session Flycast pour montrer « SELECT EPISODE » (2026-12-31)

Doc : `docs/dc/642-session-flycast.md`. Outil : `tools/flycast_test/`. Dossier prêt hors du dépôt ; ONLINE MODE → salon vérifié sur Xvfb.

## Phase 497 — Connexion rapide : le premier réglage FAI complet (2026-12-31)

Doc : `docs/dc/643-connexion-fai-auto.md`. Spec : `specs/497-connexion-fai-auto/spec.md`. Code : `ext/connexion497/`.
- Par défaut : réglage 1 s'il est complet, sinon 2, sinon l'écran d'origine. `--connexion-fai 1 | 2` force un réglage.
- Flycast strict : les deux réglés, 1 vidé, les deux vides ; 0 faute.

## Phase 492 — PNJ équipiers : places réservées aux PNJ des quêtes (2026-12-31)

Doc : `docs/dc/638-pnj-places-reservees.md`. Spec : `specs/492-pnj-places-reservees/spec.md`.
- Table des places des PNJ de quête, tirée des scripts à la construction (`tools/dc/pnj492.py`) ; 29 numéros, 14 sans place libre.
- Le guichet recrute sur une place libre, aussi pendant une quête hors ligne ; en ligne il envoie `$npc N P`.
- Équipe complète : « The team is full for this quest. », cinq langues.
- newserv, branche locale `phase492-npc-slots` (jamais poussée) : lecture des places comme le jeu, refus si indéterminé.
- Flycast strict, 1 joueur + 3 PNJ : QUEST01, 04, 05, 08, 23 et q602 en ligne ; tas ≥ 1 189 152, 0 refus, TA ≤ 0,374, 0 faute.
- Patchs PNJ de la 317 revus en strict : réserve, relève par le PNJ, arme gardée. Pas revu : le joueur qui ranime un PNJ.

## Phase 498 — Attributs des monstres et confusion, comme sur GC (2027-01-01)

Doc : `docs/dc/644-attributs-monstres.md`. Spec : `specs/498-attributs/spec.md`.
- Chaque écriture d'attribut du GC (800195A0) comparée à notre code : 21 classes identiques, 4 écarts corrigés.
- Olga Flow 1re forme et ses mines : Dark ; mines de la 2e forme : Dark au lieu de Native ; Pig Ray et Ul Ray : A.Beast.
- Gi Gue, Gibbles, Mericarol/Merikle/Mericus insensibles à la confusion (bit 0x10 du GC) : emplacement 56 de leur vtable vide.
- Flycast strict, Olga Flow hors ligne : Dark relevé en mémoire ; nouvelle capture du README. Image finale i9 (track03 2bd4ca78…).

## Phase 499 — PNJ du guichet : équipement et techniques selon le niveau, douze PNJ (2027-01-02)

Doc : `docs/dc/645-pnj-equipement.md`. Spec : `specs/499-pnj-equipement/spec.md`.
- Au recrutement : meilleure arme (famille du PNJ, crans 00..04), armure et bouclier non rares portables au niveau, lus dans l'ItemPMT
  de l'image ; une rare de la table reste si plus forte. Mates et fluids : ceux des tables (règle 22 déjà active).
- Techniques : niveau / 6 (forces, 30 max) ou / 12 (15 max) ; rendues au modèle pour les PNJ de quête et `$npc`.
- HUcaseal, RAmarl, FOmar : modèles 46, 55, 57 réécrits (aucune quête du disque ni servie ne les emploie) ; noms provisoires
  CASEAL, MARL, FOMAR (`--guichet-noms`). newserv inchangé (N ≤ 63).
- Flycast strict : les 12 aux niveaux 5 et 200, combat court, 0 faute ; tas ≥ 1 578 432, 0 refus, TA ≤ 0,327. Marge 15 360.
  Image finale i10 (track03 fbe37dfe…).

## Phase 501 — Accès mal alignés : analyse statique (2027-01-02)

Doc : `docs/dc/647-alignement-statique.md`. Spec : `specs/501-alignement-statique/spec.md`. Outil : `tools/dc/alignement501.py`.
- Code ajouté et modules : 0 accès faux, 5 sites à indice reçu, lus et sûrs. Données de l'image : 0 adresse interne mal alignée.
- Un défaut : l'opcode F841 (fiche de PNJ) lit par mots une étiquette quelconque. QUEST22 gelait dès son acceptation (Flycast strict).
- Correctif : `ext/quest501`, copie à toute adresse ; quêtes identiques à l'octet. Banc `tests/jeu/fiche501.py`.
- Contrôle automatique à chaque construction d'image et dans la suite ; le traducteur refuse une étiquette mal alignée pour F892 à F895.

## Phase 503 — Garde-fous contre les accès mal alignés (2027-01-02)

Doc : `docs/dc/649-garde-fous-alignement.md`. Spec : `specs/503-garde-fous-alignement/spec.md`. Étude : `docs/dc/648-recompiler-extensions.md`.
- Étude 648 : recompiler les extensions avec le jeu n'aligne rien (mwshc ne protège pas) ; six mesures proposées.
- Liaison : données de l'extension et des modules sur un multiple de 4, refus sinon (`tools/dc/extension.py`).
- `ext/octets503` : `ext_rd16/32`, `ext_wr16/32`, octet par octet ; règle de revue dans le doc.
- `tools/dc/decalages503.py` : 1 801 décalages écrits dans `ext/` comparés à `offsetof`, 0 écart ; dans la suite.
- `tools/convert/alignement.py` : nœuds, modèles, sommets, polygones, mouvements, pointeurs de `.rel` ; un nœud mal aligné est une faute.
- Filet à l'exécution (`ext/filet503`, `--filet-alignement`, absent par défaut) : l'accès est refait, le jeu continue, un compteur.
  Prouvé sous `qemu-system-sh4` avec le traitant du SDK, puis en jeu sur le Flycast strict. Pas d'essai sur console.
- Sites : phase 501. Noté pour elle : 2 091 noms de textures non alignés dans nos `n.rel`.

## Phase 500 — Gel sur console dans la quête 5-1 : étude (2027-01-02)

Doc : `docs/dc/646-gel-quete-51.md`. Spec : `specs/500-gel-quete-51/spec.md`. Aucun changement du client.
- Flycast strict, i8, q9421, 3 PNJ : 29 scènes et 102 cycles au hasard, 814 objets dans le sac ; gel non reproduit, 0 faute.
- Réponses faussées de la carte mémoire, de la manette et du vibreur (copie de Flycast) : 23 essais, 0 gel.
- Trouvé en route : étage 1 de q9421 sans musique ; les bancs jouaient sans vibration.
- Hypothèses classées, essais sans les accessoires et image de diagnostic proposés.

## Phase 505 — Musique de zone dans les quêtes de l'épisode 2 (2027-01-02)

Doc : `docs/dc/651-musique-des-quetes.md`. Spec : `specs/505-musique-des-quetes/spec.md`. Banc : `tests/jeu/musique505.py`.
- Cause : nos zones ne lançaient leur musique qu'en jeu libre. Au GC, l'arrivée dans la zone la lance toujours.
- Recensement : 41 quêtes, 113 étages hors arènes, dont 108 sans rien au départ. Corrigé côté client, 64 octets, scripts inchangés.
- Cartes `_02` du Temple et du Vaisseau (en quête seulement) : leur morceau, pas celui de la Jungle.
- Restent trois écarts avec le GC : morceau de la Jungle, morceaux de script 13 à 17 absents, pauses de musique des scènes.
