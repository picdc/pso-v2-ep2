# 647 — Accès mal alignés : analyse statique du code et des données (phase 501)

Spec : `specs/501-alignement-statique/spec.md`. Suite du doc 630 (gel sur la console).

## 1. La règle

Le SH-4 refuse un accès de 16 bits à une adresse impaire, et de 32 bits hors d'un multiple de 4 (exception 0xE0 en lecture, 0x100 en écriture).
La console s'arrête. Flycast ordinaire ne le voit pas ; notre Flycast strict, oui.

## 2. Résultat

**Un seul défaut : l'opcode de quête F841** (`get_npc_data`, 8C170958). Il copie une fiche de 0x50 octets par mots de 32 bits, depuis une
étiquette du script. Or une étiquette peut tomber n'importe où.

| Quête | Reste modulo 4 |
|---|---|
| disque, QUEST22 « Soul of Steel » (J, E, F, S) | 1 en J, 3 ailleurs |
| disque, VR222 « Seat of the Heart » (5 langues) | 1 |
| serveur, q9073 en f, g, s | 3, 3, 1 |
| serveur, q9230 | 1 |

Preuve, Flycast strict, image d'essai sans correctif : QUEST22 s'arrête dès que la quête est acceptée, `pc=8C170970`, exception 0xE0, adresse
lue 8C9C40DF. VR222 démarre et passe ses premiers dialogues ; le même gel vient à la première fiche, appelée ici par le banc (`fiche501.py`),
pas encore atteinte en jouant. Ces quêtes ne sont pas sur les deux disques d'origine.

Avec le correctif, même banc : QUEST22 démarre, MONTAGUE et ELENOR arrivent ; ses 2 fiches et les 11 de VR222 sont copiées juste, 0 faute
stricte. Pour VR222, les fiches sont chargées par le banc ; l'arrivée d'un PNJ en jouant reste à voir sur la console.

**Correctif** : `ext/quest501`. Le mot de la table des opcodes (8C323FD4) vise une fonction qui fait la même copie par `memcpy` (8C12BB60), qui
teste lui-même l'alignement. Les quêtes restent identiques à l'octet. Un client sans ce correctif reste exposé à q9073 (f, g, s) et q9230.

Le traducteur de quêtes ne change pas ses étiquettes : le correctif couvre toutes les adresses, et les aligner décalerait VR222 et q9230.

## 3. Code ajouté (`ext/` et modules)

`tools/dc/alignement501.py` suit les deux bits bas de chaque registre dans le code lié, branche par branche, appels compris.

| Classe | Sens |
|---|---|
| prouve | multiple de la taille quoi qu'il arrive |
| suppose | juste si les pointeurs reçus sont des multiples de 4 |
| somme | deux valeurs reçues sont additionnées : rien ne dit que la seconde est un multiple |
| inconnu | l'adresse vient d'octets ou d'un calcul sans échelle |
| faux | mal aligné même avec des pointeurs justes |

Extension entière et cinq modules : 0 faux, 0 inconnu, 5 « somme », lus un par un.

| Site | Pourquoi il est sûr |
|---|---|
| `ext/zone161/tampon308.cpp` (2) | décalage de la liste : 24 ou 56, posé par la source |
| `ext/zone192/modules192.cpp` (3) | relogements écrits par notre outil ; multiples de 4, vérifiés à chaque construction |

Les adresses décalées que le code range ou rend ont été relues : textes, compteurs et drapeaux du même champ. Aucune ne sert à lire un mot.
`F8E8` (trajet, `ext/quest248`) lit sa table octet par octet. `F8EF` (image, `ext/quest446`) passe par `memcpy`.

Trois données sont à une adresse non multiple de 4 : `ext190_floors` (champs de 16 bits, adresse paire), `ext278_specials` (octets),
`ext296_ancien` (texte). Sans danger ; la phase 503 les aligne.

Rien de suspect dans les menus d'objets, la paralysie ou la réanimation (phase 500). La quête 5-1 n'emploie pas F841.

Limite : « suppose » s'appuie sur les données. C'est le rôle du paragraphe suivant.

## 4. Données de l'image

Image d'essai entière, comparée au disque d'origine.

| Format | Contrôlé | Mal alignés |
|---|---|---|
| NJCM | 35 876 nœuds, 17 067 modèles, sommets, listes de polygones (à 2) | 0 |
| NMDM, NCAM | 2 071 mouvements, 53 825 pistes de clés | 0 |
| blocs IFF, POF0 | position et taille de chaque bloc | 0 |
| `.rel` | 943 fichiers, 286 600 pointeurs : positions et racines | 0 |
| PVM, PVR | 12 347 textures | 0 |
| `.tam` | 656 blocs | 0 |
| `.evt`, `.dat` des cartes et des quêtes, servies comprises | en-têtes et tailles de section | 0 |
| matériaux | `tools/convert/alignement.py` (doc 630) | 0 |

Des cibles de `.rel` ne sont pas multiples de 4, comme sur le disque d'origine : noms de textures (lus par octets), tables d'octets et de mots
de 16 bits d'ItemPT (mêmes places que l'original) et listes d'ItemRT (lues octet par octet, 8C219200).

Les scripts d'événements et les arguments des opcodes sont lus par `memcpy` ou par octets.

## 5. Code du jeu qui lit ces données

Lecteurs de `.rel`, de `.dat`, de mouvements, de `.tam` : les adresses viennent du fichier, donc du §4. `nj_chunk_read_with_pof0` refuse
lui-même une taille de bloc non multiple de 4.

Opcodes du jeu qui lisent une étiquette par mots : F841 (corrigé) et F892 à F895 (données de combat). Toutes les étiquettes de F892 à F895
trouvées sur le disque et le serveur sont alignées. `quest216.check` refuse maintenant une traduction qui en viserait une autre. F8A6 range des
pointeurs vers des textes ; aucune quête ne l'emploie.

Les autres sites « somme » et « inconnu » du jeu sont dans les bibliothèques (vidéo, modem, réseau, runtime), qui ne lisent pas nos données.

## 6. Contrôles automatiques

- **Outil d'image** : `zone154.build_code` lance `alignement501.verifier` sur l'extension et ses modules (environ 45 s). Un site nouveau arrête
  la construction. Les sites admis sont comptés par source (`ADMIS`).
- **Suite** : `tests/test_alignement501.py`. Quatre fautes plantées sont trouvées ; quarante extensions du dépôt, liées ensemble, n'en ont aucune ;
  F841 rend la même fiche aux quatre alignements, et la même que l'original pour une fiche alignée.
- **Banc** : `tests/jeu/fiche501.py` (Flycast strict), QUEST22 et VR222.

Lancer à la main : `python3 -I tools/dc/alignement501.py DOSSIER/work/reloc/ext [--controle]`.

Suite complète : 1 592 tests, 0 échec, 19 sautés (comme à la phase 499). Seuls le code et ses modules changent sur le disque ; aucun fichier de
quête.
