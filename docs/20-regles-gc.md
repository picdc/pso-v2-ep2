# 20 — Inventaire des règles de PSO Ep1&2 qui diffèrent de Ver.2

_2026-12-20. Étude seule : **rien n'est programmé ni essayé en jeu**. Sources : C des deux jeux (Ghidra, hors dépôt),
tables des deux disques, tables de newserv pour le Ver.2 d'origine. Multijoueur local exclu (choix de l'utilisateur).
Complète et corrige `docs/13` §3. Comparaison des tables : `tools/study/regles_tables.py`._

**Lecture des colonnes.** « Ver.2 » = le disque de l'utilisateur, sauf mention contraire. Taille : **D** données,
**P** petite (constante ou quelques lignes), **M** une fonction ou plus, **G** plusieurs systèmes ou la sauvegarde.
Avis : **oui** = à reprendre, **choix** = change l'équilibre, **non** = à éviter. Les avis sont les miens.
Sans mention, la ligne est lue des deux côtés. « Absent » = pas d'équivalent trouvé parmi les fonctions correspondantes.

## 1. Avant tout : le disque n'est pas le Ver.2 d'origine

L'Enhancement Pack a changé l'équilibrage. Il y a donc trois jeux à comparer, pas deux.

| Table | Disque contre Ver.2 d'origine | GC contre Ver.2 d'origine |
|---|---|---|
| Armes (233 communes) | 117 changées ; écart médian +200 ATP et +60 ATA quand ils bougent | 218 changées |
| Armures / boucliers / unités | 4 sur 53 / 18 sur 58 / 30 sur 68 | 15 / 19 / 34 |
| Outils (97) | aucune | 70 (surtout les prix) |
| Plafonds de stats | changés (HUmar ATP 1394 → 1344, ATA 99 → 109) | changés |
| Gains par niveau, EXP | identiques, 9 classes | changés |
| Butin courant (ItemPT) | identique dans les tables contrôlées (une section par difficulté) | en partie changé |
| Butin rare (ItemRT) | refait en Ultimate ; presque pareil ailleurs (3 sections contrôlées) | refait partout |
| Cartes en ligne | 138 fichiers communs, tous identiques | — |
| Cartes hors ligne | copies des cartes en ligne là où c'est contrôlé ; sans doute l'Enhancement Pack (pas d'original pour le prouver) | réduites |
| Monstres (BattleParam) | **inconnu** : pas de table d'origine disponible | voir §7 |

Conséquence : reprendre une table GC efface le travail de l'Enhancement Pack. Monstres, armes et butin vont ensemble.
Des règles « Ultimate » du code (critiques, 1 PV au relevé, gel et choc réduits) peuvent aussi venir de lui : non vérifié.

## 2. À reprendre d'abord : petit et sans gros effet sur l'équilibre

| Règle | GC | Ver.2 | Taille |
|---|---|---|---|
| Rares pendant une quête | permis, sauf défi (80106344) | interdits (8C21A284) | P |
| Bonus déjà actif | un Shifta/Deband plus faible n'écrase pas un plus fort (80014EEC, 80014CF0) | le dernier remplace toujours (8C047288, 8C0473EC) | P |
| Mesetas à la mort | perdues en bataille seulement (801B8B08) | toujours lâchées (8C023950) | P |
| Repos, Newman | +1 PT toutes les 90 à 11 images selon le niveau (801D09D4, 801AF7AC) | absent | P |
| Repos, androïde | +1 PV toutes les 60 à 6 images | absent | P |
| Pièges d'androïde | rechargés dans toutes les difficultés, nombre selon classe et niveau (801C5A14) | Ultimate ou bataille ; 10/15/20 (8C03C428) | P |
| Tekker, plafond des % | 100 (802150E8) | 60 (8C19D2DC) | P |
| Tekker, grind d'une arme rare | intact (80215244) | modifié (8C19D198) | P |
| Antidote, antiparalysie | refusés si le joueur n'est pas malade (8010D218) | gaspillés | P |
| Anti de groupe | dès le niveau 2 | dès le niveau 3 | P |
| Scape Doll | PV et PT pleins (801B19C8) | 1 PV en Ultimate hors quête | P |
| Rabarta, niveau 16 et plus | formule haute employée (80237094) | **bogue** : formule haute jamais atteinte (8C0B7AF0) | P |

Attention : le code interdit aussi les rares en quête **en ligne**. Là, le butin peut venir du serveur : à étudier.

## 3. Combat

| Règle | GC | Ver.2 | Effet | Taille | Avis |
|---|---|---|---|---|---|
| Bonus % natif/bête/machine/sombre | sur l'ATP de l'arme seule (80014180) | sur toute l'ATP (8C0477B8) | % bien moins rentables | P | choix |
| Shifta, Jellen | n'agissent pas sur l'ATP minimale de l'arme (80018A08) | agissent dessus (8C043D18) | Shifta plus faible | M | choix, avec la ligne du dessus |
| Jellen, Zalure | −(1,3 × niveau + 10) % | −(niveau + 10) % | 47,7 % contre 39 % au niv. 30 | P | choix |
| Critique | chance / 500 | / 200, et / 500 en Ultimate | moins de critiques | P | non |
| Précision à distance | −distance / 300, sauf une classe exemptée (Rangers, probable) | −distance / 500 pour tous | tireurs avantagés | P | choix |
| Poison (45 images) | PV/150 + 0/2/5/10 selon la difficulté (80017218) | PV/450 (8C045908) | 3 fois plus fort, ne tue pas | P | choix |
| Gel reçu d'un ennemi | 75 % − EIC | 12,5 à 40 %, résistance ignorée | plus dur, la résistance compte | P | non seul |
| Choc reçu d'un ennemi | 75 % − ETH, touche tous les joueurs, 300 images | 6,7 % au plus, androïdes seuls, 210 images | idem | P | non seul |
| Immunités aux états | masque testé partout ; lien probable avec les unités Cure/ | absentes | protège | M | avec les deux lignes du dessus |
| Reverser, Moon Atomizer hors quête | moitié des PV, PT inchangés (801B4768) | tout ; 1 PV en Ultimate (8C02C998) | plus dur, sauf Ultimate | P | Ultimate seul |
| Invincibilité après un coup | 1 image en Ultimate en ligne (804490B4) | 30 en Ultimate | bien plus dur | D | non |
| Piège d'androïde, dégâts | suit le niveau (8017035C) | suit la difficulté (8C0FE010) | — | P | choix |

**Déjà pareil** : dégâts (ATP × 0,2), critique × 1,5, combos (0,9/1,7/0,5), tous les spéciaux d'arme, photon blasts, recul,
durée des bonus, EXP (100 % au tueur, 80 % aux autres), gel et choc infligés par le joueur.

## 4. Techniques

C'est **un seul bloc** : pris séparément, ces changements faussent les Forces.

| Règle | GC | Ver.2 | Taille |
|---|---|---|---|
| Dégâts | (puissance + MST) × (1 + bonus) (80013194) | puissance + MST/2 (8C047E80) | P |
| Puissances (Foie / Gifoie / Rafoie, niv. 30) | 1800 / 1248 / 979 (804CC5BC, 804CC900) | 1635 / 1425 / 1520 (8C310248, 8C310708) | D |
| Coût (Foie / Grants / Resta / Shifta, niv. 30) | 42 / 76 / 49 / 39 PT | 18 / 44 / 29 / 24 PT | D + P |
| Bonus de classe (804C4EA0) | FOmarl : Grants +50 % ; FOnewm : Gi et Ra +30 % ; FOnewearl : simples +30 % ; FOmar : Gi et Grants +30 % | absents | P |
| Bonus d'équipement | 33 entrées (cannes, sceptres, boucliers Merge) : +20 à +40 %, ou portée × 2 | absents | M |

Exemple de calcul, niveau 200, stats naturelles : Foie de FOnewearl 3 900 contre 2 179 ; Razonde de FOmarl 1 745 contre 1 834.

**À éviter** : Resta à demi-MST ; rayon de Shifta, Deband, Resta, Anti fixé à 60 (contre 476 ou 420 au niv. 30) ; Anti limité
par niveau ; Megid arrêté par la première cible.

## 5. Classes

| Règle | GC | Ver.2 | Taille | Avis |
|---|---|---|---|---|
| Techniques max, HUnewearl | 20 | 15 | P | oui |
| Techniques max, RAmarl | 20 | classe absente | — | avec la classe |
| Techniques interdites | Grants, Megid, Reverser réservées aux Forces ; HUmar sans Shifta/Deband ; RAmar sans Jellen/Zalure (804C4E70) | seule la MST bloque | P | non : retire des techniques déjà apprises |
| EXP jusqu'au niveau 200 | 83 227 800 | 96 349 180 | D | choix : touche les personnages existants |
| Gains par niveau | ATA surtout (HUmar +27, RAmar +34 au niv. 200) | — | D | choix, même réserve |
| Plafonds de stats | 80447018 | 8C2933C8 | D | choix |
| HUcaseal, FOmar, RAmarl | présentes | toute classe ≥ 9 ramenée à 0 (8C02C30C) ; tables de 9 lignes | G | grand chantier, sauvegarde et réseau compris |

## 6. Objets, boutiques, mags

| Règle | GC | Ver.2 | Taille | Avis |
|---|---|---|---|---|
| Soins Monomate à Difluid | montent avec la difficulté (8011680C, 8011747C) | fixes, sauf Ultimate | P | oui |
| Tables d'objets | 218 armes rééquilibrées | voir §1 | D | choix : efface l'Enhancement Pack |
| Grind d'une arme rare trouvée | aucun (80107650) | tiré au sort (8C219200) | P | non |
| Arme rare trouvée | toujours non identifiée | certains groupes seulement | P | choix |
| Prix des objets rares | vendus 10 (8010E180) | formule complète (8C1C8370) | P | non |
| Matériaux | 250 ou 150 au total selon la classe (803368C4) | borne de stat seule | G (sauvegarde) | non |
| Matériau n° 6 | chance | précision ; chance = n° 7 | D | non : codes décalés |
| Banque | 200 places (802102AC) | 60 (8C15BE38) | G (sauvegarde) | intéressant, mais lourd |
| Photons, outil 0x10 | pile de 99 | pas de pile | M | avec leurs échanges |
| Combinaisons d'objets | table et conditions (8011C290) | absentes | G | avec les objets |
| Armes à desceller | SEALED J-SWORD (003300) : compteur de victimes, 23 000 (8012D640) | absent à l'origine | fait, phase 419 (doc 519) | en ligne aussi |
| AddSlot, cadeaux | présents | absents | M | choix |
| Boutiques | pas d'arme spéciale de la section, ni Scape Doll, ni Trimate garanti | vendus | D | non : Ver.2 plus riche |
| Invincibilité du mag | 900 images au plus (8011318C) | jusqu'à 4 380 (8C07DD04) | P | non |
| Mag, « PV bas » | PV < 10 % **et** coup ≥ 20 % des PV max | PV ≤ 9 % environ | P | non |
| Nourriture des mags | 77 lignes sur 88 changées (7 à 11 par table) | — | D | choix |
| Mags | 67, dont 9 de plus ; formes du niveau 100 | 58 | M | voir doc 17 |

**Déjà pareil** : sac de 30, piles de 10, vente au huitième, étapes et chances du tekker, évolutions des mags, photon blasts,
grinders (+2 ATP), ensembles d'équipement.

## 7. Monstres, cartes, quêtes

Presque aucun écart de **code** trouvé chez les monstres de l'épisode 1 : même vitesse, mêmes attaques. Tout est dans les données.

Statistiques GC divisées par celles du disque, moyenne des lignes qui changent :

| | PV | ATP | DFP | EVP | ATA | EXP |
|---|---|---|---|---|---|---|
| Ultimate hors ligne | 0,54 | 0,57 | 0,25 | 0,57 | 0,89 | 0,89 |
| Ultimate en ligne | 0,69 | 0,66 | 0,30 | 0,71 | 0,89 | 0,97 |
| Very Hard hors ligne | 0,88 | 0,94 | 1,05 | 1,11 | 1,07 | 4 lignes |
| Very Hard en ligne | 1,04 | 3 lignes | 1,34 | 2,23 | 1 ligne | 1,44 |

| Règle | GC | Ver.2 | Taille | Avis |
|---|---|---|---|---|
| Ennemis hors ligne, Forêts et Cavernes 1-2 | environ moitié moins (Forêt 1 : 32 contre 67) | comme en ligne | D, 12 fichiers | oui, en option : allège aussi le rendu |
| Monstres rares | 1 sur 500 | 1 sur 1 000 | P (4 endroits) | oui |
| Butin rare, chance médiane | 2,2 / 14 / 9 / 0,36 fois le disque (N/H/VH/U) ; presque jamais le même objet | — | D | choix |
| Megid de Falz, 3e forme | part à distance, toujours (800588C0) | sur le joueur, sauf Ultimate (8C1BA834) | P | oui |
| Pièges de carte N/H/VH/U | × 1/2/3/6 (8017903C) | × 1/3/5/14 (8C1415F0) | P | choix |
| Plafonds des Cavernes | × 1/2/3/6 | × 1/1/1/20 | P | choix |
| Monument des Ruines | actif d'emblée (80172EF8) | après Vol Opt (8C0F213C) | P | fait à la demande de l'utilisateur, règle 31 (phase 403, doc 503) |
| Quêtes hors ligne | 25 | 21 | M : les scripts GC sont traduits par `quest216` | fait (phase 341, doc 540) : 15, 16, 19 et 22 |
| Échanges des quêtes 20 et 21 | 20 objets | 12 | D | avec les objets |
| Angle de vue visé | 77° (8006E388) | 65° (8C0A5F5C) | P | à voir : effet réel non prouvé, coût de rendu |

**Déjà pareil** : déblocage des difficultés et des téléporteurs, mode bataille et mode défi (tri des constantes et lecture
partielle), verrouillage de cible.

## 8. En ligne

- Deux joueurs aux règles différentes peuvent voir des choses différentes : monstres rares, pièges, réanimation, monstres.
  Ces règles ne devraient servir que hors ligne, ou entre disques V2.5 (phase 181). Non testé.
- Sans risque visible, d'après la lecture : repos, tekker, antidotes, soins.
- À ne pas employer avec un Ver.2 d'origine : compteur de victimes, matériaux décalés, classes 9 à 11.

## 9. Ordre proposé

1. Le lot du §2 : une douzaine de petits changements, chacun avec une option et un test.
2. Monstres rares, Megid de Falz, HUnewearl à 20, soins progressifs ; ennemis hors ligne réduits en option.
3. Le bloc techniques (§4), essayé à part.
4. L'équilibrage complet (monstres + armes + butin + gains), seulement si l'on veut « le jeu GameCube ». Il remplace
   l'Enhancement Pack. Prendre les monstres GC seuls rendrait l'Ultimate trop facile avec les armes actuelles.

## 10. Non tranché

- Origine des règles « Ultimate » et des monstres du disque : il faudrait un disque Ver.2 d'origine.
- Sens de six effets d'unité GC (types 0x16 à 0x1B) ; spéciaux des armes de rang S.
- Rebonds de Gizonde, cône des techniques, dégâts par classe et par arme, Star Atomizer et Trap Vision.
- Titres et récompenses du défi ; séquence GC des 25 quêtes finies (8019BFF0).
- Relus une seconde fois : % d'arme, Shifta, mesetas, réanimation, rares en quête, tekker, monstres rares, repos, pièges,
  invincibilité du mag, Rabarta. Le reste vient d'une seule lecture.
