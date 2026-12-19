# Phase 160 — Plan : invariants du jeu et tests de non-régression

_2026-12-19. Lots 0 et 1 faits le même jour : résultats dans `docs/dc/262-invariants-1.md`, suivi dans `tasks.md`. Demande de l'utilisateur : une batterie de tests exhaustive du jeu
décompilé, qui assure qu'une modification ne casse pas de fonctionnalité, à partir des invariants du jeu._

## 1. Le but, et ce que « exhaustif » peut vouloir dire

But : je modifie le jeu, je lance une commande, et elle répond à trois questions.

1. **Est-ce que j'ai changé autre chose que prévu ?**
2. **Est-ce qu'une règle du jeu est cassée ?**
3. **Qu'est-ce que les tests ne voient pas dans ce que j'ai touché ?**

On ne peut pas essayer tous les états du jeu. « Exhaustif » veut donc dire ici :

- chaque fonction du jeu est **classée** : testée, testable plus tard, ou hors d'atteinte avec la raison ;
- les petits domaines sont **énumérés en entier** (9 classes × 200 niveaux, 1 024 drapeaux × 4 difficultés…) ;
- les grands sont tirés au hasard, à graine fixe, avec les bornes toujours essayées ;
- la qualité se **mesure** en cassant le jeu exprès (§6), elle ne se suppose pas.

## 2. Point de départ

Ce qui existe (phase 158) : 203 tests, un banc qui exécute les vraies fonctions sous `qemu-sh4`, des vérificateurs de
données réutilisables. Ses limites :

- Ils protègent surtout **les données du disque et nos patchs**. Les règles du jeu (dégâts, objets, sauvegarde, réseau)
  ne sont presque pas testées : les tests de code ne citent que 75 fonctions du jeu.
- Ils sont écrits pour des images connues. On ne peut pas encore leur donner « mon exécutable modifié ».

Mesure faite pour ce plan (`../scratch/p160/testable.py`, lecture statique, donc **approximative**), sur 15 082
fonctions de la zone de code du jeu, îlots de bibliothèques compris :

| Sorte | Fonctions | Comment les tester |
|---|---:|---|
| feuille, n'appelle rien | 3 498 | directement |
| appelle seulement des fonctions connues | 3 781 | directement |
| appel virtuel ou indirect | 3 349 | avec un objet préparé ou un vidage de RAM |
| touche le matériel | 2 243 | avec des talons, ou dans l'émulateur |
| chaîne de plus de 60 fonctions | 2 211 | par scénario |

Environ **la moitié (7 279) peut tourner hors du jeu sans préparation lourde**. Une feuille peut quand même demander un
objet valide en entrée.

**Mesuré au lot 1 :** 15 119 fonctions, 48,6 % bien testées, 46,7 % en partie, 4,7 % à préparer.

## 3. L'idée centrale : trois sortes de tests

### A. Comparaison avec l'original (répond à la question 1)

L'exécutable d'origine est la référence. On lance la fonction d'origine et la fonction modifiée sur les mêmes
entrées, et on compare la valeur rendue, la mémoire écrite et les appels faits. Tout écart doit être **déclaré**.

Chaque modification a un petit manifeste `changements.json` : fonctions touchées, effet voulu, données touchées.
Exemple pour demo142 : « l'expérience gagnée est multipliée par 10 ; rien d'autre ne change ».

Avantage : on n'a pas besoin de comprendre une fonction pour la protéger. Limite : on fige aussi les bogues d'origine.

### B. Invariants (répond à la question 2)

Des règles vraies quelle que soit l'entrée, tirées du code. Elles restent valables **même quand on change le
comportement exprès**. Trois familles :

- **dures** : les violer plante ou corrompt (bornes de tableaux, vtables, tas). Aucune exception ;
- **de jeu** : les violer donne un jeu faux (PV entre 0 et le max). Une modification peut les changer, en le déclarant ;
- **de compatibilité** : les violer casse les sauvegardes ou le jeu en ligne (format de la fiche, tailles de paquets,
  nombre de tirages au hasard).

### C. Scénarios (ce que les fonctions isolées ne montrent pas)

Plusieurs fonctions enchaînées sur un état réel : `pso-ram.bin` chargé en entier dans le banc, puis « un coup, la mort
de l'ennemi, le butin, le ramassage, la sauvegarde ». Seul ce vidage a un code vierge ; les 22 autres viennent d'un
serveur avec patchs et ne servent pas de référence de valeurs.

## 4. Le registre des invariants

Un fichier `tests/invariants.csv`, une ligne par règle :

`id ; famille ; énoncé ; preuve (adresse, doc) ; certitude ; domaine ; test ; mutation témoin ; exceptions`

Règles du registre :

1. **Pas de règle sans preuve dans le code.** Une régularité seulement observée est « candidate » et ne bloque rien.
2. **Pas de règle sans mutation témoin** : un test qu'on n'a jamais vu échouer ne compte pas.
3. Une anomalie d'origine est une exception nommée, jamais un seuil relâché.
4. La valeur attendue vient du code ou des données, pas d'une doc recopiée. Nos docs peuvent se tromper.
5. Un invariant faux sur l'original est une erreur de notre lecture : on corrige la doc de décompilation.

### Premier catalogue (à vérifier, puis à compléter)

Tirés de `decomp/docs/arch/`. « À relire » : la preuve existe, le test doit la confirmer.

| Domaine | Invariant | Où |
|---|---|---|
| PV, PT | après soin, dégât ou réglage : 0 ≤ PV ≤ PV max | 8C04AACC, 8C04AAFC, 8C04AB34 |
| PT | le lancement refuse si PT < coût, donc jamais de PT négatifs | 8C1ECF7C, 8C1ED0A8 |
| Stats | aucune stat ne dépasse le max de classe ; sinon la fiche est marquée (bit 8 ; niveau 2, expérience 4, meseta 0x20) | 8C02C390, 8C2933C8 |
| Niveaux | gains et expérience cumulée croissants, 9 classes × 200 niveaux ; expérience plafonnée | 8C32A148, 8C02B258 |
| Précision | chance croissante avec l'ATA, décroissante avec l'ESQ ; aucun tirage si la cible est morte | 8C04649C |
| Dégâts | jamais négatifs ; 0 sur cible morte ou invincible ; critique = ×1,5 ; mort si PV ≤ 0 | 8C0477B8 |
| Éléments | résistance 100 = 0 dégât ; décroissant avec la résistance | 8C047E80 |
| États | gel, choc et autres : chance plafonnée, durée finie, la stat baissée est rendue à la fin | 8C046DC8, 8C045EE8, 8C0460C8 |
| Techniques | niveau borné 0..29 ; 19 identifiants, dans l'ordre de la table | 8C0ADF80 |
| Argent | 0 ≤ meseta ≤ 999 999 | 8C04ACF8 |
| Sac, banque | au plus 30 et 60 objets, piles de 10 ; ramasser puis jeter rend le même sac | 8C02303C, 8C15BCB0 |
| Objets | encoder puis décoder (format V2) rend les mêmes octets ; code masqué cohérent | 8C1C9980, 8C075220 |
| Tekker | bonus final ≤ max de l'arme ; delta dans −10..+10 | 8C19D198, 8C292F10 |
| Butin | une même graine donne le même objet ; seulement des objets qui existent | 8C219200, 8C219B04 |
| Hasard | **même nombre de tirages** qu'à l'origine : un de plus désynchronise le jeu en ligne | 8C04ADF8 |
| Sauvegarde | sauver puis charger = identité ; taille et champs de la fiche inchangés ; somme juste | 8C18055C, 8C028494 |
| Progression | un drapeau ne s'efface que là où l'original l'efface ; zones et quêtes = fonction des drapeaux | 8C1BE398, 8C22F250 |
| Chiffrement | chiffrer puis déchiffrer = identité ; flux égal à la même graine | 8C0380A0..8C0381FC |
| Réseau | 61 commandes et 146 sous-commandes : numéro et traitant ; sous-commande inconnue ignorée, commande inconnue : connexion coupée | 8C2F307C, 8C2F8E2C |
| Réseau | taille de chaque paquet envoyé égale à l'original | 8C036BEC, 8C02F0C4 |
| Quêtes | chaque opcode : nombre d'arguments, effet sur les registres, pile équilibrée | `docs/arch/36` |
| Ennemis | au plus 0xB50 états ; un ennemi mort donne son expérience et son butin une seule fois | 8C012CFC, 8C012884 |
| Tâches | listes sans cycle ; destruction différée ; slot 0 des vtables respecte son contrat | `docs/arch/10` §8 |
| Mémoire | tas intact après création puis destruction de chaque classe, sans fuite | `heap_alloc`, 1 147 vtables |
| Mémoire basse | 8C004000..8C008000 reste à zéro, sinon boucle infinie | `low_ram_guard` |
| Collisions | un point au-dessus d'un sol trouve ce sol ; la carte d'origine reste franchissable | `docs/arch/35` |
| Menus | curseur toujours dans les bornes ; chaque écran a une sortie | `docs/arch/37` |

Défauts d'origine déjà connus, à inscrire comme exceptions : `sub6x02/03` sans borne sur l'identifiant, `sub6x0A` qui
lit avant de borner, `cmd_07` et `cmd_83` sans borne, Bulclaw en Difficile (`decomp/docs/arch/21`, `22` ; `docs/dc/260a`).

## 5. La commande visée

```
python3 tests/run.py --image MON_EXE.bin --changements changements.json -j 12
```

1. **Écarts** : octets changés → fonctions → appelants, globales et champs touchés.
2. **Comparaison de toutes les fonctions** : le moteur du lot 0 est assez rapide, choisir est inutile.
3. **Rapport** : écarts non déclarés, règles cassées, et **fonctions touchées qu'aucun test n'exécute**.

Le point 3 est le plus important : un « tout est vert » sans lui serait trompeur.

Trois formes d'image doivent passer : octets changés sur place, code ajouté en zone libre, extension. Un jeu relié
avec des adresses **déplacées** demande en plus une carte des symboles : le banc ne doit donc jamais écrire une adresse
en dur, mais passer par un nom.

## 6. Mesurer que les tests servent

- **Couverture** : fonctions et instructions exécutées, relevées par notre interpréteur (`tests/moteur/sh4.c`).
- **Mutations** : on change le code au hasard (comparaison inversée, constante ±1, borne, saut supprimé) et on compte
  celles que la suite voit. Les survivantes disent quel test manque. Une mutation sans effet visible est notée.
- Objectifs proposés, à réviser après le lot 1 : 100 % des fonctions classées ; 80 % des mutations vues dans les
  domaines « combat, objets, sauvegarde, réseau ». Pas d'objectif global avant d'avoir une mesure.

## 7. Lots

Ordre choisi pour qu'une modification soit protégée au plus tôt. Chaque lot se relit et se commite seul.

| Lot | Contenu | Taille | Fini quand |
|---|---|---|---|
| **0. Socle** | `--image`, manifeste, adresses par nom, registre, rapport d'impact | moyen | les patchs 155, 156, 157 et demo142 passent avec leur manifeste ; un écart non déclaré est refusé |
| **1. Comparaison automatique** | générateur d'entrées ; les 7 279 fonctions de la mesure sont essayées et triées ; couverture | gros | chaque fonction est classée ; une mutation connue est vue |
| **2. Combat et personnages** | PV, stats, niveaux, précision, dégâts, éléments, états, techniques | moyen | règles au registre, mutations mesurées |
| **3. Objets** | sac, banque, boutiques, encodage, tekker, mags, butin | moyen | idem |
| **4. Sauvegarde et progression** | fiche, VMU (pilote remplacé par un talon), drapeaux, zones, quêtes, difficultés | moyen | sauver puis charger = identité sur des fiches tirées au hasard |
| **5. Réseau** | commandes, sous-commandes, chiffrement, tailles, tirages au hasard | moyen | deux clients simulés restent égaux après la même suite de paquets |
| **6. Quêtes** | interpréteur d'opcodes exécuté pour de vrai, quêtes du disque jouées à blanc | gros | chaque opcode utilisé par le disque a un test |
| **7. Ennemis, objets de carte, tâches** | machines d'états, création et destruction des classes, tas | gros | chaque classe créable naît, vit 60 images et meurt sans fuite |
| **8. Menus** | curseurs, entrées et sorties, textes des 5 langues | moyen | aucun écran sans sortie |
| **9. Dans le jeu** | Flycast piloté : démarrage, ville, chaque zone × difficulté, retour | gros | une visite de chaque zone sans plantage |
| **10. Mutations** | campagne complète, trous comblés | moyen | objectifs du §6 atteints ou écarts expliqués |

- **0 puis 1** d'abord, seuls. Les lots 2 à 8 sont indépendants et peuvent aller à plusieurs sous-agents.
- Après 0, 1 et 4, une modification est déjà bien protégée contre le pire : le plantage et la sauvegarde perdue.

## 8. Ce que les tests ne diront pas

- **Ni le rendu, ni le son, ni la vitesse, ni le plaisir de jeu.** Il faut des yeux : `docs/TODO-essais.md`.
- Le banc n'a ni caches, ni GD-ROM, ni puce graphique. Ses calculs flottants peuvent différer de la console sur les
  instructions approchées (`fsrra`, `fsca`, `ftrv`). Comparer original et modifié sur le même banc annule presque
  toujours cet écart ; une valeur absolue, non.
- Un talon peut cacher un défaut : chacun est listé dans le rapport.
- Une comparaison verte ne prouve pas l'égalité, seulement l'absence d'écart sur les entrées essayées.

## 9. Décisions à prendre par l'utilisateur

1. **Lots 0 et 1 : lancés le 2026-12-19**, dans un worktree. Décider de la suite avec leurs chiffres.
2. **Flycast piloté (lot 9) : accord donné le 2026-12-19.** Il tournera sur un écran virtuel (`xvfb-run`, déjà installé), sans fenêtre visible, une
   fois Flycast réparé. Comment lui envoyer des commandes et lire sa mémoire reste à étudier.
3. **Où ranger la suite.** Conseil : ici, car elle sert à vérifier des modifications. Les erreurs de lecture trouvées
   iraient dans pso-v2-decomp, qui reste réservé à la décompilation.
