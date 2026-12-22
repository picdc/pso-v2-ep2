# 430 — Campagne d'essais automatiques dans Flycast (phase 310)

_2026-12-22. Spec : `specs/310-campagne-essais/spec.md`. Liste des essais : `docs/TODO-essais.md`._

## But

Faire sous Flycast, sans console, les essais restés « pas vus » de `TODO-essais`. Observer et noter. Le jeu n'est pas
changé ; un défaut est noté avec sa preuve, pas corrigé.

## Images

| Image | Commande | Sortie |
|---|---|---|
| gc (défaut) | `zone249.py build … --gdi ../scratch/p310/gdi/disc.gdi --work ../scratch/p310/work` | « contrôle : OK » |
| ep | même ligne, `--equilibrage ep`, dossier `../scratch/p310/ep/` | « contrôle : OK » |
| avant 285 | `../scratch/p285/ep-base/gdi/` (image de la phase 285 sans la correction EF → D9) | déjà construite |

Le GDI est dans le dossier donné à `--gdi` : `…/gdi/disc.gdi/disc.gdi`.

## Méthode

Flycast seul, hors ligne, dans `unshare -rn`, console d'essai inventée (`base-essai`), écrans :141 à :146, cœurs 4 à 7.
Une session gardée ouverte reçoit les ordres (brouillon `../scratch/p310/s/session.py`). Pour arriver vite au cas, on
écrit en mémoire :

- **Fiche du personnage** (`char_file_part1`, 8C4EC4E0), en ville, puis partie relancée à l'étage voulu
  (`tests/jeu/campagne.py`) : classe et drapeaux de classe, niveau et EXP, stats, objets, techniques, mésètes.
- **Octet de la règle** `8C2B7D40 + N` (1 puis 0, à chaud).
- **Appel direct** d'une fonction du jeu (`tests/jeu/appel_local.py`) : un talon SH-4 de 72 octets en 8C2B7E00 est
  branché sur le slot 1 de la vtable du joueur (8C26C848, `TObjPlayer_update`). À l'image suivante il appelle
  `fn(a, b, c, d)`, range r0 et rend la main. Données en 8C2EC000, tampon d'arguments 8C2EC040..8C2EC278. Les deux zones
  sont vérifiées nulles avant la pose (zones libres « hypothèse » du doc 40 de decomp ; nulles dans les deux images).
- **Champs du joueur** : PV +0x330, PT +0x332, PV et PT max +0x198, état 0 +0x2C0, minuteur d'invincibilité +0x5C8.
- **Registres de quête** : pointeur en 8C4EBF08 ; fil lancé par `qop_B1_thread_stg` 8C16CE8C ; étage par
  `qop_F828_go_floor` 8C170590 (registres 236 et 238, libres dans les trois quêtes).

« Appel direct » veut dire : la fonction touchée par la règle est appelée telle quelle, avec un objet ou un état écrit en
mémoire ; le chemin de l'interface (menu, boutique) n'est pas joué. Chaque ligne le dit.

Photos : `../scratch/p310/photos/` (règles) et `../scratch/p310/q/ph/` (quêtes). Vidages : `../scratch/p310/vidages/`.
Rien de cela n'est dans le dépôt.

## Résumé

« Appel direct » : la fonction touchée par la règle est appelée en mémoire (voir Méthode). « Vrai chemin » : le jeu
fait le geste lui-même (usage d'un objet, repos, contrôle à chaque image, guichet).

| Lot | Vu | Écart | Pas conclu ou impossible ici |
|---|---|---|---|
| Règles 0 à 4 (Lieux) | 0, 1, 2, 3 (cible : un monstre), 4 | — (4 : point à vérifier) | 1 au salon, 2 par l'infirmerie, 3 avec un équipier |
| Règles 16 à 27 (Objets) | 16 (appel direct), 18, 19, 20, 22, 23, 24, 25, 26, 27 | **17**, **21** | 16 : vrai rare en quête ; écrans (tekker, « Use », boutique) |
| Quêtes 5-4, 6-2, 6-4 | 5-4 et 6-4 finies (capsule, terminal, chef, guichet) ; 6-2 : r130 posé à la mort | — | 6-2 : échec de l'épreuve (r253) |
| Équilibrage GC | 271 (gc et ep), 272 (gc et ep), 273 (gc et ep) | — | Tempest sur un ennemi ; 272 par le menu ; MADAM'S PARASOL |
| Reste de TODO | bloc des règles à 01 après une quête ; image 250 jouée | — | le reste demande console, son ou réseau |

## Défauts trouvés

1. **Règle 17 (Objets, doc 372) : les mésètes sont perdus à la mort hors bataille.** Avec l'octet à 1, le tas ne tombe
   plus, mais le compte passe quand même à 0 : `player_mark_dead` 8C1EF6B8 met `stats + 0x20` à 0 sans condition (lu dans
   la preuve `TObjWarpBoss_8C1E7C88.cpp`). Mesuré : 999 999 → 0 à l'image 18 de la mort (entrée en phase 15) ; dans les
   vidages avant/après, seule la copie en joueur + 0xC20 disparaît ; appel direct de `player_die_and_send_6x89_6x4D`
   8C1EF2F0 : 999 999 → 0 ; appel de 8C023950 seul : gardés. Au Ver.2, le tas rendait ces mésètes ; avec la règle, ils
   sont perdus. Attendu (doc 20, TODO) : le compte ne baisse pas. L'essai de la phase 252 ne regardait que les objets
   tombés. Preuves : `../scratch/p310/vidages/r17-*.bin`, `photos/r17-regle1.png`.
2. **Règle 21 (Objets, doc 375) : sur une vraie mort en Ultimate, la poupée ne laisse qu'1 PV.** L'appel direct de
   8C02AD64 donne bien PV et PT pleins. Sur une vraie mort (PV mis à 0, Forêt 1, Ultimate), le joueur revient avec 1 PV
   et les PT pleins. Suivi image par image : PV 0 → 1, PT 5 → 793, phase 18, à la même image. Un compteur posé sur
   l'appel de `Player_revive` 8C027910 dans `sub6x31_handler` (littéral 8C02790C) passe de 0 à 1 à cette image. Chemin :
   phase 18 → `player_revive_and_send_6x4F` 8C1EFEE4 → 6x31 local → `Player_revive` → `player_revive_restore_hp`
   8C02C998, qui remet 1 PV en Ultimate hors quête. Les PT pleins montrent que la poupée a joué juste avant. Photo
   `photos/r21-poupee-regle1.png`.
3. **Règle 4 (Lieux, doc 356) : point à vérifier.** Avec l'octet à 1, le Rabarta 16 (695) frappe moins fort que le 15
   (960), et le 30 (905) aussi. La formule haute prend les données du DC (8C310708 + 0x14 : base 470, pas 15 par niveau
   interne). Au GC, la même formule lit 804CC914 et 804CC916, remplis au chargement (absents du DOL) : valeurs du GC non
   relues. Si le GC a d'autres valeurs, c'est un écart de données ; sinon le GC a le même creux. À relire dans Dolphin.
4. **Tempest (Objets, doc 399) : pas conclu.** Aucun effet de foudre ni état sur un El Rappy d'Ultimate, en 16 attaques
   spéciales, avec k = 6, avec k = 0, et même avec un sabre commun portant le spécial 0x1E. Le spécial ne part pas sur
   cette cible ; ce n'est pas propre au rang S. À refaire sur une autre cible (sans résistance) avant de conclure.

## 1. Règles GC de Lieux (0 à 4, doc 356)

Image gc, hors ligne, Forêt 1. La fiche donne la classe voulue ; niveau et EXP cumulée écrits ensemble
(`campagne.niveau_exp` : sans l'EXP, le jeu rend l'ancien niveau). Trames : compteur 8C428D44 (30 par seconde).
Détail : brouillon `../scratch/p310/resultats-L.md`.

| Règle | Essai | Résultat | Preuve |
|---|---|---|---|
| 0 | Shifta 30 puis Shifta 1 (FOmarl niv. 100) | vu (appel direct) | `TTecSifta_create_cast` 8C0BACD0 (cible : le joueur) ; bloc d'attaque +0x2D8 (type, mult, images). Octet 1 : après le 1, (9 ; 0,477 ; 9744) : le 30 reste, sa durée continue. Octet 0 : (9 ; 0,1 ; 1124) : remplacé. Photo `photos/L-regle0-shifta.png` |
| 0 | Deband 30 puis Deband 1 | vu (appel direct) | `TTecDeband_create_cast` 8C0B0770, bloc +0x2E4. Octet 1 : gardé (0,477, DFP 638). Octet 0 : remplacé (0,1, 1124 images, DFP 475) |
| 1 | Newman debout (FOnewm niv. 200) | vu (vrai chemin) | PT mis à 10 ; 166 trames : octet 1 → 25 (+15, période 11 = 90 − ⌊0,8 × 99⌋) ; octet 0 → 10 |
| 1 | Androïde debout (HUcast) | vu (vrai chemin) | PV mis à 10 ; 166 trames : octet 1 → 38 (+28, période 6) ; octet 0 → 10. En 201 trames : niv. 1 +3 (période 60), niv. 50 +6, niv. 200 +34. Photo `photos/L-regle1-hucast.png` |
| 2 | Pièges, RAcast niv. 100, Normal | vu (appel direct) | pièges (+0x74C) mis à 0, `player_refill_traps` 8C02C820 : octet 1 → [16, 13, 0, 11] = 100/7+2, 100/9+2, —, 100/11+2 ; octet 0 → [0, 0, 0, 0] |
| 2 | Même personnage, Ultimate | vu (appel direct) | octet 1 → [16, 13, 0, 11] ; octet 0 → [15, 15, 0, 15] (règle du Ver.2 au niveau 100) |
| 3 | Anti de groupe | vu, avec un monstre pour cible | pas d'équipier hors ligne : un monstre empoisonné (id 0x1044) est mis dans la liste de cibles de `TTecAnti_create` 8C0AC9D8. Octet 1 : Anti 1 → lanceur seul ; Anti 2 → les deux. Octet 0 : Anti 2 → lanceur seul ; Anti 3 → les deux |
| 4 | Rabarta 15 / 16 / 20 / 30 hors bataille | vu, **point à vérifier** | `TTecRaBarta_create` 8C0B79A4, puissance +0x90 après `init_params`. Octet 1 : 960 / **695** / 755 / 905. Octet 0 : 960 / 1000 / 1160 / 1560. Niveau 15 inchangé ; la formule haute est bien prise dès 16. `effect_level` (+0x7C) vaut 14 partout : le bogue du DC est confirmé. Voir le point 3 des défauts |

## 2. Règles GC d'Objets (16 à 27)

Image gc, hors ligne, personnage de la console d'essai (HUmar niveau 200), Forêt 1. Octet à 0 écrit à chaud, puis remis
à 1 ; le bloc relu vaut 01 partout à la fin. Détail et méthode : brouillon `../scratch/p310/resultats-O.md`.

| Règle | Essai | Résultat | Preuve |
|---|---|---|---|
| 22 | Mates et fluids, Ultimate et Hard | vu (vrai chemin d'usage) | `player_use_item_by_code3` 8C029104 (6x27 local → v42), PV/PT mis à 1 puis relus. Ultimate, octet 1 : +200, +500, +150, +350 ; octet 0 : +200, **+400**, +150, +350. Hard, octet 1 : +120, +300, +100, +250 ; octet 0 : +80, +200, +75, +200 |
| 20 | Antidote, Antiparalysis | vu (appel direct) | `item_test_usage_flags` 8C1C93B8, masque 1, état 0 du joueur (+0x2C0) écrit. Antidote : refusé sain (1), permis empoisonné (15 → 0), refusé paralysé. Antiparalysis : permis seulement paralysé (16). Octet 0 : permis partout. Monomate témoin : 0 partout |
| 21 | Scape Doll, appel direct | vu | `player_use_scape_doll` 8C02AD64, Ultimate : PV 1420/1420, PT 793/793 ; octet 0 : PV 1, PT 5 |
| 21 | Scape Doll, **vraie mort** en Ultimate | **écart** | PV mis à 0 : retour avec **1 PV** et les PT pleins (défaut 1). Octet 0 : 1 PV, PT 5. Photo `photos/r21-poupee-regle1.png` |
| 17 | Mort hors ligne, Forêt 1, Normal | **écart** | octet 1 : seule l'arme tombe (pas de tas), mais le compte passe de 999 999 à **0** (défaut 2). Octet 0 : arme et `TItemMoney`. Vidages `vidages/r17-*.bin`, photo `photos/r17-regle1.png` |
| 18 | Tekker, plafond des % | vu (appel direct) | `tekker_judge_weapon` 8C19CFE4, en ville (`JudgeItem.rel` chargé), Saber 58/95/99, 40 jugements : 53..68, 90..100, 94..100. Octet 0 : bornés à 60 |
| 19 | Tekker, grind d'une rare | vu (appel direct) | DB's SABER 00 01 05 grind 5 : 60 jugements, grind 5 les 60 fois. Octet 0 : 3 à 7. Arme commune : 0 à 2 dans les deux cas |
| 23 | Arme rare trouvée, grind | vu (appel direct) | `item_drop_create_rare_item` 8C219200 sur l'objet `item_drop` (Forêt 1, Ultimate), entrée rare forcée : 50 armes (groupes 1 et 11), grind 0. Octet 0 : 0 à 8 (le TODO disait « +1 à +3 » : c'est le tirage du Ver.2) |
| 24 | Arme rare trouvée, non identifiée | vu (appel direct) | bit 0x80 de data1[4] sur les 50 armes ; octet 0 : absent |
| 25 | Vente des rares | vu (appel direct) | `entity_item_get_price` 8C164128 sur l'arme équipée : DB's SABER 80 (vente 10), non identifiée 8 (vente 1), DARK BRIDGE 80, Saber 907. Octet 0 : 18 750 ; 1 ; 96 000 (= prix d'achat, 8C1C8370 non touchée) ; 907 |
| 26 | Invincibilité du mag | vu (appel direct) | `mag_invincibility_start` 8C07DD04 : mag +0x21C = 900, joueur +0x5C8 = 898 (2 images plus tard), pour synchro/QI 0/0 et 120/200. Octet 0 : 1 200 et 4 380 |
| 27 | « PV bas » du mag | vu (vrai chemin) | contrôle à chaque image, PV écrits en mémoire, bit 0 de +0x224 relu : descente lente 1420 → 71 : jamais ; coup unique 1420 → 71 : levé à l'image du coup. Octet 0 : levé à 118 PV en descente lente |
| 16 | Rare en quête hors ligne | vu (appel direct) | `is_in_quest` 8C4ED300 mis à 1 pour l'essai : `item_drop_rare_allowed` 8C21A284 rend 1, 8C21A2E8 garde la DB's SABER. Octet 0 : 0, la rare est effacée. Hors quête : permis dans les deux cas |

## 3. Quêtes du Labo 5-4, 6-2, 6-4 (phase 285, doc 396)

Image gc. Départ par le vrai guichet de la guilde du Labo (drapeau de fin de la quête d'avant posé en mémoire : 0x217
pour 5-4, 0x21D pour 6-2, 0x221 pour 6-4), « Skip conversation? » : Yes. Raccourcis : étage par `go_floor` (appel
direct), joueur posé sur la capsule, terminal (étiquette 2000) et chef (1400) lancés par `thread_stg` (appel direct) ;
retour au guichet par le vrai menu. Registres relus dans `quest_registers` (8C4EBF08).

Fait relu d'abord : `qop_D9_sync_register` 8C16FDE8 envoie 6x77 par `send_subcommand` 8C036BEC, qui **traite aussi la
commande en local**, même hors ligne (`dispatch_subcommand`). Le registre est donc posé hors ligne.

| Essai | Résultat | Preuve |
|---|---|---|
| 5-4, départ au Temple Alpha (étage 1) | vu | r86 = 1 (D9 de L172), r110 = 1 ; minuteur à l'écran 0'19"50, qui descend. Photo `q/ph/424-t1c.png` |
| 5-4, capsule de temps (sphère (-520, 0, -617), étiquette 210) | vu | r144 0 → 1 (D9), fil L118 : r140 = 1 et r88 + 60 (2429084498 → 2429084558) ; écran 0'19"37 → 0'20"31. Photos `424-avant.png`, `424-capsule2.png` |
| 5-4, terminal (étiquette 2000) | vu | r43 = 1, r254 = 1 (D9 de L119) ; minuteur arrêté (0'20"26 pendant 600 images). Photo `424-term3.png` |
| 5-4, chef (1400) puis guichet | vu | branche « r254 = 1 » (L1404) : « I've checked your exam results… », r93 = 1, r255 = 1 ; guichet : « Very good! You have completed the job! This is the reward! », drapeau 0x219 posé (8C4EC223 = 0x40) |
| 5-4, image d'avant la 285 (même chemin) | contraste | aucun minuteur à l'écran ; r86, r88, r110, r144, r43, r254 restent à 0 après capsule et terminal. Photos `avant424-capsule.png`, `avant424-terminal.png` |
| 6-4, Vaisseau (étage 3), capsule (140, 0, -240) | vu | r144 0 → 1, r140 = 1, r88 + 60 |
| 6-4, terminal | vu | r43 = 1, r93 = 1, puis r254 = 1 après le 17e message (L163) ; minuteur arrêté |
| 6-4, chef puis guichet | vu | r255 = 1 ; guichet : drapeau 0x223 posé (8C4EC224 : 0x40 → 0x50) |
| 6-2, Vaisseau (étage 4), mort du joueur | vu, voir la note | r110 = 1 (L300) ; PV mis à 0 : r130 0 → 1 à la même image (D9 de L36), le fil L28 se réveille (L37 lit `get_player_state` : r180 = 10). Puis le jeu ramène au Labo (infirmerie, « Are you OK? »). Photos `q4-*.png` |

Note sur 6-2 : le fil L37 attend un état 2 ou 3 pour poser r253 (échec) et ramener le joueur au départ. Hors ligne, la mort
ramène au Labo avant : r253 reste 0, la quête reste ouverte. Le registre fait donc son travail ; la suite (échec de
l'épreuve) n'est pas vue. Au GC, même script : pas comparé. À voir en ligne, ou sur GC.

Un premier passage de 6-4 a quitté le Vaisseau avant la fin des 17 messages du terminal : r254 restait 0 et le chef ne
validait pas. Ce n'est pas un défaut : il faut lire tous les messages.

## 4. Équilibrage GC (docs 391 à 393, 399)

Images gc et ep. Méthode et détail : brouillon `../scratch/p310/resultats-L.md`.

| Essai | Image | Résultat | Preuve |
|---|---|---|---|
| 271, SUMMIT MOON (004F00) équipée, FOnewm niv. 100 (pas de FOmar au Ver.2) | gc | vu | relu dans l'objet joueur : MST 600 → 655 (+55), EVP 400 → 445 (+45), PT max 1048 → 1131. Écran d'état non photographié |
| 271, même essai | ep | vu | MST +55, EVP inchangé |
| 272, disques (appel direct de 8C1C93B8, masque 0x10000 « refusé ») | gc | vu | HUnewearl Foie 16 et 20 acceptés, 21 refusé ; HUmar Anti 5 accepté, 6 refusé ; RAmar Jellen refusé ; FOnewm Foie 16 et 30 acceptés |
| 272, même essai | ep | vu | HUnewearl Foie 16 refusé ; HUmar Anti 6 accepté ; RAmar Jellen accepté |
| 273, FIRE SCEPTER:AGNI (000C04), FOmarl, Foie 15 (appel direct de `TTecFoie_create` 8C0B1310) | gc | vu | puissance +0xD4 : 460 sans arme, 654,5 avec AGNI = 460 + (460 + 1025 × 0,5) × 0,2 ; DAGON et une massue : 460 |
| 273, Foie lancé sur un monstre d'Ultimate (`TTecFoie_create_cast` 8C0B1360) | gc | vu | 134 PV par coup sans arme, 163 avec AGNI (× 1,22), 4 coups chacun |
| 273, même essai | ep | vu | 460 avec AGNI : pas de gain |
| Tempest (k = 6) sur un ennemi | gc | pas conclu | arme de rang S 0x70, k = 6 dans data1[2] de la fiche ; relu +0x138 = 6, +0x1E6 = 0x1E, bit 0x20 de +0x1FC à 0. El Rappy, Ultimate, 16 attaques spéciales (A) : 184 PV chacune, comme avec k = 0 (184-185). Un sabre commun avec le spécial 0x1E : 164-167. Aucun dégât de foudre, aucun état sur la cible, même sur l'arme commune. Point 4 des défauts |

## Pas vu ici

- Règle 1 au salon (en ligne). Règle 2 par l'infirmerie (le vrai soin). Anti avec un vrai équipier.
- Règle 16 : un vrai rare tombé en quête ; le défi ; le même essai en ligne.
- Règles 18 à 20 et 25 à l'écran (tekker, menu « Use », boutique) : les fonctions ont été appelées, l'interface non.
- 272 : le second test (8C16380C) et l'usage du disque par le menu. 273 : portée de Resta au curseur (MADAM'S PARASOL).
- 6-2 : la fin d'épreuve après une mort (r253) ; à voir sur GC ou en ligne.
- Le reste de `TODO-essais` demande la console (temps par image, sons, télévision), le réseau, ou une longue partie
  au hasard ; non fait ici.
