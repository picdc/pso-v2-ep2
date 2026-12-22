# 432 — Campagne d'essais automatiques, suite (phase 312)

_2026-12-22. Spec : `specs/312-campagne-essais-2/spec.md`. Campagne d'avant : doc 430. Liste des essais :
`docs/TODO-essais.md`._

## But

Reprendre les cas « pas conclus » du doc 430, par le vrai chemin quand c'est possible. Observer et noter. Le jeu n'est
pas changé ; un défaut est noté avec sa preuve et son domaine, pas corrigé.

## Images et méthode

| Image | Commande | Sortie |
|---|---|---|
| gc (défaut) | `zone249.py build … --gdi ../scratch/p312/gdi/disc.gdi --work ../scratch/p312/work` | « contrôle : OK » |
| ep | même ligne, `--equilibrage ep`, dossier `../scratch/p312/ep/` | « contrôle : OK » |

Construites sur master 7cea5d0. Méthode du doc 430 (session Flycast gardée ouverte, fiche en mémoire, octet de règle,
appel direct), écrans :141 à :144, `unshare -rn`, console d'essai inventée, cœurs 4 à 7. En plus ici :

- **Vrai chemin** : menus (Item Pack, « Use », Equip), comptoirs (tekker, boutique, guichet), palette, mort et retour.
- **Palette** (joueur +0x4C4, 4 entrées de 4 octets : type, id, drapeaux). Attaque spéciale : 02 02 en +0x4C8 et +0x4CC.
  Technique : 03 tt en +0x4CC (bouton X) ou +0x4D0. La palette par défaut n'a pas d'attaque spéciale.
- **Niveau de technique en jeu** : copie en joueur +0x404 (19 octets, niveau − 1, FF = pas apprise). La fiche seule ne
  suffit pas une fois la partie lancée.
- **Stick et gâchettes** : `flycast.input.setAxis(1, 2, -32767)` (axe Y, 16 bits) ; L et R : axes 5 et 6 à 65535.
- **En ligne** (règles 1 et 3) : newserv local `../scratch/p263/ns`, dans le même espace réseau vide. La classe est écrite
  dans la fiche avant la connexion.

Photos : `../scratch/p312/photos/` et `../scratch/p312/q/ph/`. Détail par lot : `../scratch/p312/resultats-{L,O,E,Q}.md`.
Rien de cela n'est dans le dépôt.

Les puissances de technique entre les niveaux 2 et 15 ne sont pas mesurées ici. Celles du doc 430 datent d'avant la
phase 302 (pas de Foie, Barta, Zonde, GiFoie, Megid corrigés) : à refaire après sa fusion.

## Résumé

| Lot | Vu | Écart | Pas vu ou à vérifier |
|---|---|---|---|
| Tempest | corrigé du doc 430 (voir plus bas, doc 399) | — | GC dans Dolphin : pas fait |
| 272 par le menu, 273 PARASOL | 272 gc et ep (menu « Use », 8C16380C) ; portée de Resta, Anti, Shifta (gc et ep) | — | soin d'un équipier à la portée doublée |
| Règles 1, 2, 3 (Lieux) | 1 au salon ; 2 par la réanimation (Normal, Ultimate) | **3** | 3 au GC (Dolphin) |
| Règle 16 (Objets) | vraie rare tombée en quête (caisses) | — | par un monstre ; le défi ; en ligne |
| Écrans (Objets) | tekker (18, 19), « Use » (20), boutique (25) | — | pages des % du tekker (gâchettes) |
| Quête 6-2 | échec de l'épreuve (r253), chef, guichet | — | au GC |
| Reste de TODO | carte en grand (Forêt 1, zoom, Dragon Ultimate) ; spéciaux de rang S k = 0 à 4 ; stats et classes de rang S gc et ep | — | carte au Labo (à vérifier) ; 283 Forêt 2, Grottes ; sauver et recharger par le menu |

## Défauts trouvés

1. **Règle 3 (Lieux, phase 239, doc 356) : sans effet par le vrai lancer.** FOmarl niv. 100, en ligne contre le newserv
   local, vrai équipier PNJ (`$npc 10 1`, ASH), Forêt 1, Hard, distance 12. Anti mis dans la palette, lancé par X
   (PT −10). PNJ et lanceur empoisonnés (8C046A14) avant chaque lancer.
   - Octet 1, Anti 2 : le lanceur guérit, le PNJ **reste empoisonné**. Attendu : les deux guérissent.
   - Octet 1, Anti 1 : lanceur seul (attendu). Octet 0, Anti 2 : lanceur seul ; Anti 3 et Anti 30 : PNJ guéri.
   - Liste de cibles du lancer (joueur +0x3BC, nombre en +6), lue après le lancer, octet 1 : Anti 2 → 0 cible ;
     Anti 3 → 1 cible (id 1, le PNJ).
   - Cause probable : `player_collect_technique_targets` 8C0AF604 (cas 16 en 8C0AF900) recopie les cibles de l'entrée
     de verrouillage de la technique (`LockOn_find_entry(+0x3B8, 3, technique)`), vide au niveau 2. Le Ver.2 a donc un
     second seuil au choix des cibles. La règle 239 ne change que `TTecAnti::run_task` 8C0AC89C.
   - Le doc 430 notait « vu » : il donnait la liste de cibles à la main (appel direct de `TTecAnti_create`).
   - À voir au GC : comment le GC choisit les cibles d'Anti au niveau 2.
   - Photos `L-r3-anti2-o1.png`, `L-r3-anti3-o0.png`, `L-r3-anti30-o0.png`, `L-r3-cibles-anti*.png`.

Point à vérifier (Lieux, phase 299, doc 414) : au Labo, « Area Map cannot be used here. », comme en ville au Ver.2. Le
titre « Lab » attendu par le TODO ne peut pas se voir. Si le GC ouvre la carte au Labo, c'est un écart ; sinon la ligne
du TODO est à reformuler. GC pas relu. Photo `q/ph/carte-labo.png`.

## Corrections du doc 430

- **Tempest (point 4 des défauts du doc 430) : pas un défaut.** La campagne 310 n'a jamais lancé d'attaque spéciale : la
  palette par défaut n'a que l'attaque normale (02 00) et la forte (02 01). Vu par la session Objets (phase 294, doc 399),
  avec 02 02 dans la palette : dégât fixe selon le spécial, pas selon l'arme. Sabre commun 0x1B : 13 ; sabre commun 0x1E
  (Tempest) : 44 ; rang S k = 6 : 44. Tempest marche.
- **Règle 3** : « vu » au doc 430 (appel direct) ; par le vrai lancer, c'est un écart (défaut 1 ci-dessus).
- Règles 17 et 21 (défauts 1 et 2 du doc 430) : corrigées par Objets (phase 293). Pas refaites ici.

## 1. Équilibrage : 272 par le menu, 273 MADAM'S PARASOL

Images gc et ep. Vrai chemin : START, Item Pack, Items, disque, « Use ». Niveau appris relu en joueur +0x404.

| Essai | Image | Résultat | Preuve |
|---|---|---|---|
| HUmar niv. 100, disque Anti 6 | gc | vu : ✕ dans la liste, « Use » grisé, disque gardé, rien d'appris (+0x404[16] = FF) | `photos/E-272-gc-humar-*.png`, `E-272-gc-anti6-A.png` |
| HUmar, Anti 5 | gc | vu : utilisé, Anti 5 apprise (04) | `E-272-gc-humar-anti5-*.png` |
| HUnewearl niv. 100, Foie 16 et 21 | gc | vu : Foie 16 utilisé, apprise (0F) ; Foie 21 marqué ✕ | `E-272-gc-hunewearl-foie16-*.png` |
| HUnewearl, Foie 16 et 21 | ep | vu : les deux ✕, « Use » grisé, rien d'appris | `E-272-ep-hunewearl-foie16-*.png` |
| HUmar, Anti 6 | ep | vu : pas de ✕, utilisé, Anti 6 apprise (05) | `E-272-ep-humar-anti6-*.png` |
| `player_check_item_requirements` 8C16380C (appel direct) | gc | vu : HUnewearl Foie 15, 16, 20 permis, 21 refusé ; HUmar Anti 5 permis, 6 refusé ; RAmar Jellen refusé ; FOnewm Foie 16 et 30 permis ; HUcast refusé (test d'androïde gardé) | sortie de session |
| même appel | ep | vu : HUnewearl Foie 15 permis, 16 et plus refusés ; HUmar Anti 6 permis ; RAmar Jellen permis | sortie de session |

Le ✕ de la liste suit 8C16380C, le grisé de « Use » suit 8C1C93B8 : les deux concordent dans les deux images.

273 : FOmarl niv. 100, technique dans la palette (+0x4D0 = 03 tt 01 00). Portée lue dans l'entrée du curseur de visée
(`TLockOnCursor`, vtable 8C272C14, entrée k en +0x40 + k × 0xFC, portée +0x2C) : c'est la valeur que le jeu calcule à
chaque image.

| Arme équipée | gc : Resta / Anti / Shifta | ep : Resta / Anti / Shifta |
|---|---|---|
| aucune | 195 / 45 / 221 | 195 / 45 / 221 |
| MADAM'S PARASOL (003A00) | **390 / 90** / 221 | 195 / 45 / 221 |
| STRIKER OF CHAO (005800) | 195 / 45 / **442** | 195 / 45 / 221 |
| Cane (000A00, témoin) | 195 / 45 / 221 | 195 / 45 / 221 |

Vu : en gc, le PARASOL double la portée de Resta et d'Anti, STRIKER celle de Shifta ; en ep, rien ne change. Photos
`E-273-gc-resta-*.png`, `E-273-ep-resta-*.png`. Pas vu : le soin d'un équipier à cette distance.

## 2. Règles 1, 2, 3 de Lieux par le vrai chemin

Image gc.

| Règle | Essai | Résultat | Preuve |
|---|---|---|---|
| 1 | Salon en ligne (newserv local), HUcast niv. 100, PV mis à 10, debout 200 images | vu : 10 → 10, octet 1 comme 0. Rien au salon | `photos/L-r1-salon.png` |
| 1 | Témoin : même personnage, partie en Hard, ville | vu : octet 1 → 10 → 27 ; octet 0 → 10 | `L-r1-partie-ville.png` |
| 2 | RAcast niv. 100, Normal, Forêt 1 : pièges (+0x74C) à 0, PV à 0, « Return to Pioneer 2? » YES, « Are you OK? » | vu : octet 1 → [16, 13, 0, 11] ; octet 0 → [0, 0, 0, 0] | `L-r2-normal-o1.png`, `L-r2-normal-o0.png` |
| 2 | Même essai, Ultimate | vu : octet 1 → [16, 13, 0, 11] ; octet 0 → [15, 15, 0, 15] (Ver.2) | `L-r2-ultime-o1.png`, `L-r2-ultime-o0.png` |
| 3 | Vrai équipier PNJ, Anti 2 lancé par la palette | **écart** (défaut 1) | voir plus haut |

Règle 2 : le soin de l'infirmière de la ville ne recharge pas les pièges (PV et pièges inchangés). Pas de recharge non plus
au changement d'étage. La recharge passe par la réanimation au retour après la mort : c'est le vrai chemin
« infirmerie » de cette règle.

## 3. Règle 16 et écrans (Objets)

Image gc, hors ligne, HUmar niv. 200 de la console d'essai.

| Essai | Résultat | Preuve |
|---|---|---|
| R16, « Magnitude of Metal » prise au vrai guichet, octet 1 | vu (vrai drop) : `is_in_quest` = 1. Forêt 1 par `go_floor` (raccourci). Table des rares des caisses forcée en mémoire (8C516410, entrées FF 00 01 05). Caisses cassées à l'arme (8C2199F0) : 6 caisses → 3 DB's SABER (00 01 05 00 80 : grind 0, non identifiée), « SPECIAL WEAPON » au sol | `photos/O-r16-r1-caisse.png` |
| R16, octet 0 | vu : 8 caisses → 3 tas de mésètes, 1 armure, aucune rare | `O-r16-r0-caisse.png` |
| R16, octet remis à 1 | vu : 8 caisses → 2 DB's SABER | `O-r16-r1-caisse2.png` |
| R16 par un monstre | pas vu : aucun monstre actif au point d'arrivée. Les caisses passent par le même 8C21A284 | — |
| R18, tekker (vrai comptoir, 100 mésètes), octet 1 | vu : Saber non identifiée 58/95/99, 8 jugements, jusqu'à 63/100/100 (tampon du tekker 8CF2F52C) | `O-tek2-r1-0.png` |
| R18, octet 0 | vu : bornés à 58/60/60 et 60/60/60 | `O-tek2-r0-0.png` |
| R19, octet 1 | vu : DB's SABER au grind 5 : « DB'S SABER +5 » à l'écran, 4 fois sur 4 | `O-tek-rare1-res.png` |
| R19, octet 0 | vu : Saber commune « Saber +2 » (grind tiré) | `O-tek-r0-0-res.png` |
| R20, « Use » (Item Pack → Items → Purpose), octet 1 | vu : sain, Antidote et Antiparalysis grisés ; empoisonné, seul l'Antidote ; paralysé, seul l'Antiparalysis | `O-use-r1-*.png` |
| R20, octet 0 | vu : « Use » permis partout | `O-use-r0-*.png` |
| R25, Arms Shop « Sell », octet 1 | vu : DB'S SABER 10 ; rare non identifiée 1 ; DARK BRIDGE 10 ; SUMMIT MOON (portée) 10 ; AGNI (portée) 10 ; CARDS 008B non identifiée 1 ; Saber commune 113 | `O-vente-r1-*.png` |
| R25, octet 0 | vu : 2343 ; 0 ; 12000 ; 16333 ; 2256 ; 0 ; 113 | `O-vente-r0-*.png` |
| Arms Shop « Buy » | vu : rares au prix plein (ASUKA 324 900, DB's SWORD 6134) | `O-achat-liste*.png` |

Remarques :
- Une arme rare non identifiée s'appelle « SPECIAL WEAPON » (tekker, boutique, sol), pas « ???? » comme dit le TODO. Ce
  n'est pas un défaut ; le texte du TODO est à reprendre.
- Pages 2 et 3 du résultat du tekker (les %) : pas photographiées, L et R n'étaient pas encore pilotés. Les % viennent du
  tampon.

## 4. Quête 6-2 : échec de l'épreuve

Lu dans le script (LABO427) : après la mort (r130 = 1, L36), le fil L37 relit l'état du joueur (F88A
`get_player_status` 8C1719A0). L'état 2 (marche) ou 3 (course) pose r253 = 1 et ramène au départ. Donc le premier pas
après la mort fait échouer l'épreuve.

| Essai | Résultat | Preuve |
|---|---|---|
| 6-2 au vrai guichet (drapeau 0x21D posé), Vaisseau (étage 4) par `go_floor` | vu : r110 = 1 | `q/ph/q62-depart.png` |
| Mort (PV à 0) | vu : r130 = 1 à l'image 20, retour au Labo à l'image 276 ; r253 = 0 | — |
| Retour au Vaisseau (`go_floor` 4), debout | vu : r130 = 1, r180 = 1, r253 = 0 | — |
| Un pas au stick | **vu : échec**. Image 10 : r180 = 2 ; image 76 : r253 = 1 ; joueur ramené au Labo | `q62-echec0.png`, `q62-echec5.png` |
| Chef (étiquette 1400) | vu : « Your results this time were unsatisfactory, but you can take the test again… » (L1405) | `q62-chef*.png` |
| Guichet | vu : « Was it more difficult than you imagined? » (L1506), quête fermée, r253 remis à 0, drapeau de réussite non posé | `q62-guichet*.png` |

Hors ligne, la mort ramène d'abord au Labo ; le retour au Vaisseau est un raccourci (`go_floor`). Avec une Scape Doll, le
chemin serait « relevé, puis un pas ». Au GC : pas comparé.

## 5. Reste de TODO-essais

Image gc sauf mention.

| Essai | Résultat | Preuve |
|---|---|---|
| Carte en grand, Forêt 1, Normal | vu : « FOREST 1 », aide « L Button / Zoom in / R Button / Zoom out », boussole | `q/ph/carte-foret1.png` |
| Zoom L / R | vu : L agrandit, R réduit (trois paliers) ; titre, aide et boussole en place | `zm-L*.png`, `zm-R*.png` |
| Dragon, Ultimate | vu : titre « ???? » | `carte-dragon-ult.png` |
| Carte au Labo | **à vérifier** : « Area Map cannot be used here. » | `carte-labo.png` |
| Rang S k = 1 (Jellen), Forêt 1 Ultimate, palette 02 02 | vu : spécial 0x1A, bit 0x20 de +0x1FC levé ; ATP de la cible 1000 → 740 au premier coup, plus de baisse ensuite | — |
| k = 2 (Zalure) | vu : DFP de la cible 476 → 277 ; ATP et EVP inchangés | — |
| k = 3 (HP-Revival) | vu : spécial 0, bit 0x20 ôté. PV +1 toutes les ~182 images, PT inchangés ; aussi sans attaquer (arme en main) | — |
| k = 4 (TP-Revival) | vu : PT +1 toutes les ~182 images, PV inchangés | — |
| k = 0 (Ver.2) | vu : PV et PT montent ensemble (~300 images) ; un état au hasard sur la cible (+0x2CC = 12) | — |
| Témoins (Saber commun, rang S k = 5) | vu : aucun regain en 400 images | — |
| 0x89 (SWORDS), k = 1 | vu : vtable de la copie 8C34C79C ; ATP de la cible 1000 → 740 | — |
| Rang S, menu Equip, HUmar niv. 200 (gc / ep) | vu : SABER 0x70 +150, ATP requis 800 / +904, 520 ; SWORDS 0x89 +180, 800 / +838, 520 ; KNUCKLE 0x8C +250, ATP 800 / +853, ATA 130 ; AXE 0x8D +200, 800 / +904, 520 ; LAUNCHER et CARDS « Cannot Equip » ; noms en rouge | `q/ph/gc-eqc-*.png`, `ep-eqc-*.png` |

Conforme au doc 399. Pas vus : modèles et photon ; sauver et recharger par le vrai menu (la fiche est relue au lancement
de la partie).

## Pas vu ici

- Tempest au GC (Dolphin) ; les cibles d'Anti 2 au GC (défaut 1) ; la carte au Labo au GC.
- Règle 16 par un monstre, en défi, en ligne. Soin d'un équipier à la portée du PARASOL.
- 283 : Forêt 2, Grottes 1 et 2 (un parcours entier). Côte de nuit (phase 313).
- Le reste de `TODO-essais` demande la console, le son ou le réseau.
