# 260a — Tests des données du jeu d'origine (phase 158, lot A)

Six modules `tests/test_donnees_*.py` contrôlent les fichiers de données de PSO Ver.2 DC. Ils lisent le CDI,
sans rien écrire. 54 tests, 4 secondes. Aucun test long.

```
python3 tests/run.py test_donnees            # tout le lot
PSO_DISC=/chemin/PSO python3 tests/run.py test_donnees    # un autre jeu de fichiers V2
```

Avec `PSO_DISC`, les règles dures restent. Les tests qui comparent aux anomalies du disque d'origine sautent.
Appeler alors les vérificateurs à la main : ils prennent des octets et rendent la liste des fautes.

## 1. Ce qui est contrôlé

| Module | Contenu | Vérificateurs à réutiliser |
|---|---|---|
| `lecture` | lecteurs (PRS, REL, AFS, GSL, sets, `.evt`, cartes) ; l'extraction de la phase 141 est égale au CDI | `Jeu`, `Sol`, `salles`, `evenements` |
| `placements` | 83 jeux de placements, 2 535 événements, décors `d.dat` et `ad.dat` | `structure`, `semantique`, `capacite` |
| `portes` | drapeaux des portes, téléporteurs, suite des étages | `verrous`, `teleporteurs` |
| `positions` | ennemis, boîtes, clés et téléporteurs au-dessus du sol de `c.rel` | `hors_sol` |
| `quetes` | 21 quêtes en 5 langues, leurs `.dat`, 55 scripts de zone | `Quete`, `fautes`, `etages_dat` |
| `objets` | ItemPMT, noms, modèles, butin, boutiques, BattleParam | `Pmt`, `fautes_*` |

Les règles viennent du code décompilé. L'adresse et la fonction sont en commentaire dans chaque module.
Deux sortes de tests :

- **Règles dures** : types créables, salles, limites mémoire, opcodes, étiquettes, modèles. Aucune exception.
- **Logique du jeu** : portes, vagues, sols, butin. Le disque d'origine a des anomalies. Elles sont nommées une
  par une et comparées par égalité : une anomalie de plus, ou de moins, fait échouer le test.

## 2. Limites mesurées (pire tirage, étages 0 à 15)

| Grandeur | Hors ligne | En ligne | Limite du code |
|---|---:|---:|---:|
| objets | 2 088 | 2 120 | 2 976 (0xBA0) |
| ennemis | 1 300 | 1 312 | 1 448 (0x5A8) |
| états d'ennemis (avec les enfants) | 2 295 | 2 311 | 2 896 (0xB50) |

Il reste 136 ennemis de marge en ligne. C'est la limite la plus proche pour une zone nouvelle.

## 3. Anomalies du disque d'origine

Aucune ne peut faire planter le jeu d'après le code. Rien n'a été vérifié en jeu.

- **Placements.** 24 vagues jamais créées, 26 événements sans ennemi, 20 événements jamais lancés, 3 numéros en
  double, 2 enchaînements vers un événement absent, 1 groupe d'objets absent. Les variantes `_off` comptent deux fois.
- **Grilles laser.** 7 grilles des Mines 2 suivent un drapeau que rien ne pose : `machine02_01_01` (drapeau 210) et
  `machine02_02_01` (drapeau 202).
- **Sol.** 4 placements sans sol : un `TObjEneBeast` (Forêt 1, salle 5), une boîte (Forêt 2, salle 12), une boîte
  (Grottes 3, salle 30), De Rol Le.
- **Quêtes.** Portes sans clé dans les quêtes 5, 11, 13 et 25. Les quêtes 13 et 25 ont un passe dans leur script.
- **Texte japonais perdu.** Quête 21 : la balise `<color 57` n'a pas de `>`. La fin du message ne s'affiche pas.
- **Meseta de Bulclaw en Difficile.** Les bornes sont inversées (950 à 145). Le jeu donne alors 255 meseta.
- **Disque de technique perdu.** Section 5, Ultimate, zone 7, technique 13 : niveaux 17 à 72. Au-delà de 29, le jeu
  efface l'objet.
- **Dark Falz.** L'entrée 0x38 de BattleParam a moins de PV en Difficile qu'en Normal.
- **OROTIAGITO** est deux fois dans ItemPMT, avec les mêmes octets. Deux objets de quête n'ont pas de description.

## 4. Contre-épreuve

Chaque famille a ses mutations, faites sur une copie en mémoire et gardées comme tests :

- placements : type d'une autre zone, salle absente, position NaN, vague ou événement ôté, trop d'objets, fichier coupé ;
- portes : chaque source de drapeau ôtée une par une dans trois zones, porte déplacée, étage 18, arrivée sans sol ;
- positions : placement poussé hors de la salle ou sous le sol, salles tournées ;
- quêtes : opcode inconnu, étiquette absente ou décalée, chaîne sans fin, `>` seul, boucle sans `sync`, récursion,
  étage 18, carte absente, réussite ôtée, bloc `.dat` faux, PNJ vers une étiquette absente ;
- objets : nombre faux, id en double, nom vidé, mauvaise graine, modèle coupé ou absent, objet rare inconnu,
  sac de boutique trop pauvre, BattleParam coupé ou incohérent.

## 5. Ce qui n'est pas couvert

- Rien n'a tourné en jeu ni dans un émulateur.
- Le chemin : rien ne prouve qu'un joueur peut atteindre chaque clé. Le test dit seulement que la clé existe.
- Les objets posés ailleurs que sur un sol (portes, déclencheurs, décors) : leur position n'est pas contrôlée.
- Les quêtes : les valeurs des registres ne sont suivies qu'en ligne droite. Un script qui mêle des données au code
  (opcodes F892 à F895) demande d'ajouter ses étiquettes de données. Le passe (`C5`) n'est pas suivi.
- `CHALLENGE01.DAT` : son nom n'est pas dans l'exécutable, et ses événements ont un autre format. Il n'est pas lu.
- Les zones VS (16 et 17) n'ont pas de placements sur le disque.
- ItemCT : seules les tables 0, 10, 20 et 30, que le jeu lit. `JudgeItem.rel`, ItemKT et les spéciaux : non.
- Les quêtes téléchargées et les quêtes d'un serveur.
