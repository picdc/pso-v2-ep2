# 634 — Olga Flow : l'expérience de la victoire et la marque de la seconde forme (phase 488)

Deux défauts vus par le Flycast strict, combat joué jusqu'au bout sur l'image i4. **Rien n'a été essayé sur une vraie console.**

## 1. Expérience lue à l'adresse 0x1C

- À la victoire, le contrôleur du combat appelle `enemy_award_exp_and_request_drop` (8C0129F4). Le jeu prend l'expérience dans les
  statistiques de l'ennemi : pointeur +0x184, mot +0x1C (lecture en 8C0128D0).
- Notre contrôleur n'avait jamais reçu de statistiques. Le pointeur était nul : le jeu lisait donc la ROM de la console, à l'adresse 0x1C.
- Présent depuis la phase 193, donc dans toutes les images distribuées jusqu'à i4. Sous Flycast, la valeur lue est presque nulle. Sur la
  console, elle est inconnue, et la sauvegarde garderait l'expérience ajoutée.
- Au GC, le constructeur du contrôleur (802AC180) charge les fiches 0x2C : statistiques, attaques, résistances. Ce sont celles de la seconde
  forme. `ext193b_stats` les donne maintenant au contrôleur.

| Difficulté | Expérience (fiche 0x2C) | Relevée en jeu |
|---|---|---|
| Normal | 2 700 | 2 700 |
| Hard | 5 900 | non essayé |
| Very Hard | 11 000 | non essayé |
| Ultimate | 36 000 | 36 000 |

- **En ligne**, c'est la console DC qui calcule l'expérience, pas le serveur : 100 % si le dernier attaquant est aussi le tueur, 80 % sinon.
- **Autres ennemis ajoutés** : Gibbles, Gi Gue, Recobox, Ill Gill et Del Depth, qui appellent aussi cette fonction, reçoivent leurs
  statistiques. `test_experience` le vérifie pour tout `ext/`.

## 2. Un laser à la place de la marque

- La démo d'arrivée de la seconde forme (démo 20) dessine une marque au sol (`op_flow_mark`) à chaque image, environ 400 fois.
- L'archive du GC est découpée en deux fichiers, un par forme. Une entrée absente d'un fichier y est remplacée par une doublure : le modèle du
  laser, sans texture. `zone193.py` rangeait la marque avec la forme 1, alors que seule la démo 20 s'en sert.
- Le jeu dessinait donc la doublure, avec une liste de textures nulle (lectures à 0 en 8C38841E et suivantes).
- La marque est maintenant dans le fichier de la forme 2 : +27 508 octets de mémoire et +4 256 octets de textures. Celui de la forme 1 perd autant.
- `test_formes_des_demos` vérifie chaque modèle et chaque animation des démos 10, 11, 15, 20 et 21. Il échoue sur l'ancien rangement.

## 3. Contrôles

Image d'essai i5 : 0 matériau mal aligné sur 75 854. Quêtes servies (203 fichiers) et cartes (122) identiques à celles d'i4 ; dans les tables,
seuls changent le chemin et l'empreinte de l'image. **Le serveur ne change pas.** Suite complète : 1 554 tests, 0 échec, 18 sautés (le 18e est
le test lent de la phase 483).

| Olga Flow, Flycast strict sauf mention | Résultat |
|---|---|
| seul, Normal | vaincu, +2 700, butin `030e67` pris, 0 faute |
| seul, Ultimate (image d'avant la correction de la marque) | vaincu, +36 000, butin pris ; seule faute : la marque |
| à deux, Ultimate, attaque 4 000 | vaincu, +36 000 pour chacun, même butin, 0 faute ; une action brève non vue par B |
| à deux, Ultimate, attaque 1 300, Flycast ordinaire | réussi ; +36 000 pour le tueur, +28 800 (80 %) pour l'autre |

- À deux avec l'attaque de 4 000, le banc juge « RATÉ » : B n'a pas vu une action de 89 images (0x107), et la première position diffère de 100.
  Points de vie, victoire, expérience et butin sont les mêmes. Avec l'attaque habituelle, le même banc réussit.
- Mémoire à deux en Ultimate : creux du tas 249 984 octets, plus grand bloc 222 688, aucun refus.

## 4. Autres boss de l'épisode 2 (complément de la doc 630)

Flycast strict, combat jusqu'à la victoire, butin tiré par la console. Aucune faute.

| Boss | Seul, Normal | Seul, Ultimate | À deux, Ultimate |
|---|---|---|---|
| Barba Ray | vaincu, `030500` pris | vaincu, butin pris | réussi |
| Gol Dragon | vaincu, `030500` pris | vaincu, rien au sol | réussi |
| Gal Gryphon | vaincu, `030500` pris | vaincu, butin pris | réussi (`030d0f`) |

- Zones de butin des étages 12, 14 et 16 : 9, 3 et 5, comme voulu. En Normal, la table donne `030500` à 88 %. En Ultimate, elle ne donne rien
  environ une fois sur trois.
- **Un joueur coupé du réseau** : pendant un essai, une console trop ralentie par la machine n'a plus répondu, et le serveur l'a coupée après
  une minute. Chez l'autre, le boss visait encore ce joueur : `TObjEneDD_ST_check_target_or_retarget` (8C05C438, fonction d'origine) a lu un
  objet sans doute déjà libéré (8C033480), puis le combat a continué. Vu une fois, pas revu ensuite. Rien n'est changé.
