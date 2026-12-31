# 638 — PNJ équipiers : places réservées aux PNJ des quêtes (phase 492)

_2026-12-31. Suite de l'étude 637. Code : `tools/dc/pnj492.py`, `ext/guichet406/`, `tools/dc/guichet406.py`, une étape de
`tools/dc/zone154.py`. Tests : `tests/test_pnj492.py`, bancs `tests/jeu/places492.py` et `tests/jeu/guichet408.py`. Serveur :
branche locale de newserv `phase492-npc-slots`, jamais poussée._

## 1. Réponse courte

- **Le guichet connaît les places de chaque quête.** Une table (numéro de quête → places 1 à 3 prises par ses PNJ) est tirée
  des scripts à la construction de l'image. Le guichet donne à la recrue la **dernière place libre hors de la table** (3, puis
  2, puis 1).
- **Hors ligne, on recrute pendant une quête.** Le guichet ouvre notre menu à la place de « annuler la quête ? ». Rien ne change
  hors quête.
- **En ligne, le guichet envoie `$npc N P`** : la place est choisie par le jeu, pas par le serveur.
- **Quand la quête prend les trois places**, le guichet répond « The team is full for this quest. » (cinq langues).
- **newserv lit les places comme le jeu** (branche locale) : 0 différence avec notre outil sur les 160 quêtes servies. Si la
  lecture est indéterminée, `$npc` refuse au lieu de tout permettre.
- **Mesures en Flycast strict**, 1 joueur + 3 PNJ (recrues + PNJ de quête) : voir §5.

## 2. La table

`tools/dc/pnj492.py` reprend l'outil d'étude 491 (`../scratch/p491/pnj491.py`), sans la partie essais.

| Sous-commande | Rôle |
|---|---|
| `inventaire --gdi IMAGE [--quetes] [--json]` | scripts du disque, PNJ créés, masque de chaque quête |
| `servies DOSSIER` | relit les quêtes servies ; code 1 si la table `SERVIES` ne les couvre pas |
| `opcodes --out FICHIER` | nos 56 opcodes V2.5, au format de `custom-quest-opcodes.json` de newserv |

- **Clé : le numéro de l'en-tête du script** (u16 en +0x12). C'est ce que le jeu voit en mémoire, hors ligne comme en ligne.
- **Masque** : bit 1 à 3 = place prise. Place indéterminée (registre non suivi) : les trois places.
- **Union** disque + servies : plusieurs quêtes servies ont le numéro d'une quête du disque (q602 a le numéro 2, comme
  QUEST02). La table garde l'union des places.
- Les quêtes servies sont relues à la construction avec `--quetes-servies DOSSIER`. Sans dossier, l'outil prend `SERVIES`
  (29 numéros, relus le 2026-12-31 sur le serveur de la 483).
- **Taille** : 29 numéros, 14 sans place libre. 64 entrées au plus (4 octets chacune) ; au-delà, l'outil refuse.

| Numéro | Places | Quêtes |
|---|---|---|
| 1, 4, 9, 11, 16, 18, 19, 70, 82 | 1 et 3 | « Magnitude of Metal », « Battle Training »… |
| 2, 295 | 3 | « Claiming a Stake » (disque et q602) |
| 5, 8, 23 | 1 | « Journalistic Pursuit », « Forest of Sorrow », « Doc's Secret Plan » |
| 20 | 1 et 2 | « Dr. Osto's Research » |
| 12, 13, 14, 17, 21, 22, 24, 25, 71, 72, 73, 81, 477, 486 | toutes | équipe complète |

**Construction.** `zone154.py` avance l'étape des quêtes avant le code et appelle les fonctions de `BEFORE_CODE`. Celle du
guichet lit les scripts du disque construit (ISO, puis remplacements, puis ajouts), écrit la table dans la copie de
`guichet406.cpp` du dossier de travail, et `places492.json` à côté. Journal : « phase 492 : … ».

## 3. Le guichet

`ext/guichet406/guichet406.cpp` :

| Ajout | Rôle |
|---|---|
| `ext492_places[64]` | la table, remplie à la construction |
| `ext492_place()` | numéro lu en `quest_data`+0xAC → en-tête +0x12 ; dernière place libre hors masque, sinon 0 |
| `ext492_plein[5]` | message, dans l'ordre J E G F S de `language` (8C477C88) ; autre valeur : anglais |
| `ext408_annuler` | mot 8C1597A0 (pool du guichet hors ligne, `ask_cancel_quest`) : notre menu pendant une quête |

- Hors ligne : la 6x69 locale prend la place de `ext492_place()`.
- En ligne, en quête : `$npc N P`. Hors quête : `$npc N`, comme avant.
- Le menu garde « Current quest » : il mène à la question d'origine (annuler la quête).
- Hors quête, sans quête chargée, le masque est vide : rien ne change.

Messages : « The team is full\nfor this quest. », « Für diese Quest ist\ndas Team voll. », « L'équipe est complète\npour cette
quête. », « El equipo está completo\npara esta misión. », et en japonais « このクエストでは\nチームがいっぱいです。 ».

## 4. newserv (branche locale `phase492-npc-slots`)

Partie de `release` (7fa24f2c1). Deux commits, jamais poussés :

| Commit | Contenu |
|---|---|
| 8191baa55 | lecture des places comme le client DC : 0x7D en place 3, 0x7C registre +6, 0x7F +5, 0xCE +6 ; `leti`, `let`, `set`, `clear` suivis ; étiquettes de données sautées ; indéterminé → `$npc` refusé (« This quest's NPC slots are unknown ») ; commande `find-quest-npc-slots` ; nos 56 opcodes dans `system/tables/custom-quest-opcodes.json` |
| 90d08a930 | le script est décompressé avant la lecture : `bin_contents` est gardé compressé, la lecture était indéterminée pour toutes les quêtes (vu au banc q602) |

- Comparaison avec `pnj492.py` sur les 160 quêtes servies (serveur 483) puis sur les 61 quêtes traduites pour i8 : **0 différence**.
- Les autres versions (GC, Xbox, BB) gardent la place 1 pour 0x7D et 0x7C.
- `$npc N P` avec P donné par le jeu : le serveur vérifie quand même la place (refus si elle est prise par la quête).

## 5. Mesures (Flycast strict, image i8)

Banc : `tests/jeu/places492.py`. Hors ligne, la quête est lancée par 8C159CBC (`request_quest_start_from_file`), puis le
joueur recrute au guichet jusqu'au refus, puis traverse les étages de la quête avec combats. En ligne, la quête est prise au
comptoir de newserv (`--categorie Offline`, catégorie d'essai). Règle : tas ≥ 65 536, 0 refus, TA < 0,9, 0 faute stricte.

Avec `--combler`, une place de la quête restée vide à un étage reçoit un PNJ du modèle du script (6x69 locale). Raison : le
banc change d'étage de force, et le jeu ne recrée pas alors le PNJ de la ville (QUEST05) ni le PNJ parlant (QUEST01, QUEST04).
Sans `--combler`, QUEST05 et QUEST08 ne montraient que 2 PNJ aux étages (mêmes résultats sinon : tas 1 364 096, TA 0,359 et 0,322).

| Quête | Places de la quête | Recrues (places) | Refus au | PNJ aux étages | Tas au plus bas | Plus grand bloc | Refus | TA au plus haut | Fautes |
|---|---|---|---|---|---|---|---|---|---|
| QUEST01 « Magnitude of Metal » | 1, 3 | 2 | 2e essai | 3 | 1 473 056 | 1 443 904 | 0 | 0,320 | 0 |
| QUEST04 « Battle Training » | 1, 3 | 2 | 2e essai | 3 | 1 465 696 | 1 392 384 | 0 | 0,339 | 0 |
| QUEST05 « Journalistic Pursuit » | 1 | 3, 2 | 3e essai | 3 | 1 362 816 | 1 357 952 | 0 | 0,374 | 0 |
| QUEST08 « Forest of Sorrow » | 1 | 3, 2 | 3e essai | 3 | 1 363 680 | 1 359 040 | 0 | 0,347 | 0 |
| QUEST23 « Doc's Secret Plan » | 1 | 3, 2 | 3e essai | 3 | 1 189 152 | 1 187 968 | 0 | 0,367 | 0 |
| q602 « Claiming a Stake », en ligne | 3 | 2, 1 | 3e essai | 3 | 1 446 912 | 1 430 528 | 0 | 0,320 | 0 |

- **Le cas qui plantait** (« Magnitude of Metal », recrue sur le PNJ parlant DACCI en place 3, doc 637 §4) : la recrue arrive en
  place 2, le second essai répond « The team is full for this quest. » (photo du banc). 0 faute.
- **q602 en ligne** : le jeu envoie `$npc 10 2` puis `$npc 17 1` ; newserv les accepte ; le PNJ parlant reste en place 3. Le
  premier passage a montré le défaut de newserv corrigé par 90d08a930 (« quest slot scan indeterminate »).
- Numéro lu en mémoire : `quest_data`+0xAC → +0x12 donne bien 1, 4, 5, 8, 23 hors ligne. En ligne, la bonne place choisie
  (`$npc 10 2` pour le numéro 2) montre que la lecture marche aussi.
- Image d'essai : construite sur master f293d46 + 492 (avant les fusions des 493 et 495), `--equilibrage gc --quetes-servies`
  (serveur de la 483). « contrôle : OK » ; extension 505 856 octets sur 523 264 (marge 17 408) ; 0 matériau mal aligné.
- **Image commune i8** (master 5d872a4 + 492, commit 5a947a9) : « contrôle : OK », « connexion auto » au journal, track03
  `d49a8c03a2d916e05b8df6453bac862a3460801a`, extension 506 464 sur 523 264 (**marge 16 800** ; 17 600 sans la 492), 0 matériau mal
  aligné, même table des places que l'image d'essai.
- Serveur d'essai : `../scratch/p492/ns492` (quêtes traduites pour l'image, tables vérifiées, nos opcodes, catégorie « Offline »).

## 6. Autres patchs des PNJ, revus en strict

Question de l'utilisateur : les patchs de la phase 317 (doc 437) sont-ils bien là ? Revu sur la même image, en Flycast strict,
hors ligne (script hors dépôt `../scratch/p492/pnj317_strict.py`). 0 faute.

| Patch | Vu |
|---|---|
| tous | les 11 mots du talon posés en mémoire (equipiers, experience, armes, ranimer) |
| equipiers (réserve) | recrue en Forêt 1 : 10 mates, 10 fluids, 3 atomiseurs ; après usage (0 mate, 7 fluids, 2 atomiseurs), retour en ville : 10, 10, 3 |
| ranimer (le PNJ relève) | joueur mort en Forêt 1 : relevé par le PNJ après 360 images, 710 PV sur 1 420 (règle 29) ; atomiseurs 3 → 2 |
| armes | après la mort, le sac est le même (9 lignes, arme comprise) |
| experience | vu en strict à la phase 491 (80 %) |

Pas revu en strict : le joueur qui ranime un PNJ mort (Reverser, Moon Atomizer ; vu en Flycast normal, doc 437). **Pas de perte
à la coupure en ligne** : phase 493 (doc 639), vue en strict.

## 7. Limites

- **q602 et les quêtes hors ligne servies** (`offline-quests`, q601 à q625) ne sont pas dans les catégories par défaut de
  newserv. Le banc ajoute une catégorie d'essai.
- Conflits servis qui restent joignables avec un autre numéro que le script vu au disque : q051, q9222 et q9230. La table les
  couvre par l'union, au prix de places parfois réservées pour rien.
- Une quête dont le PNJ arrive **après** la recrue (création tardive dans le script) : couverte, puisque la table regarde tout le
  script, pas seulement le début.
- Une quête qui change de PNJ en cours (place libérée puis reprise) : la place reste réservée toute la quête.
- Console : pas vue.
