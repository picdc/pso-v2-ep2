# 275 — Invariants des menus (phase 160, lot 8)

_2026-12-19. Tout est mesuré hors du jeu, sur les vraies fonctions de l'exécutable. Rien n'a tourné en jeu._

## 1. Ce qui est vérifié

14 règles de plus (`tests/invariants_menus.py`), environ 11 secondes sur un cœur. Elles tournent sur l'original et sur
toute image donnée à `run.py --image`.

| Règle | Sujet |
|---|---|
| MENU-1 | curseur des trois sortes de liste (0, 1, n lignes, lignes sautées, avec ou sans retour au début), A et B, menu en pause |
| MENU-2 | touche tenue : un pas, une attente de 6 images, puis un pas par image ; croix et manche |
| MENU-3 | liste plus haute que sa fenêtre (33 lignes) : la ligne du curseur reste visible ; liste refaite plus courte |
| MENU-4 | saisie d'un nombre : bornes, chiffres, confirmation, annulation |
| SAISIE-1 | texte saisi : capacité, largeur, effacement, signes japonais, rien d'écrit après le tampon |
| SAISIE-2 | clavier logiciel conduit à la manette : 8 et 16 caractères au plus, B efface, curseur toujours sur le clavier, page des signes |
| TEXTE-2 | chaque texte demandé par le code existe, est terminé, tient dans son tampon |
| JEU-1 | menu principal : 12 commandes ouvertes, parcourues, fermées par B, mémoire rendue à l'octet |
| JEU-2 | menu principal : 30 touches au hasard, puis Start ferme tout |
| JEU-3 | chat et mots rapides : ouvrir, taper 161 lettres, effacer, fermer |
| ECRAN-1 | les 24 écrans du titre : créés, parcourus, 59 sorties prises une à une, mémoire rendue |
| ECRAN-2 | B ou « No » ramène en arrière ; touches et réglages au hasard, puis toujours une sortie connue |
| ECRAN-3 | numéro de série, clé et mot de passe tapés lettre par lettre, confirmés, suite du jeu |
| ERR-1 | 6 erreurs de carte pendant la sauvegarde : une invite, « Oui » reprend, « Non » sort, rien d'écrit de plus |

`tests/test_invariants_textes.py` applique TEXTE-2 aux cinq langues du disque. Il est sauté sans l'image de base.

## 2. Le décor

**Titre.** On détruit la ville du vidage et on appelle la vraie mise en route du titre. La vraie boucle d'images
(8C1CC1F0 `frontend_mode_run`) tourne ensuite, avec une fausse manette lue par le vrai code. L'affichage reste en
place : c'est lui qui fait avancer les textes, et les écrans attendent la fin du texte.

**En jeu.** Le joueur du vidage, en ville. On ne fait tourner que la manette, le contrôleur, le menu principal et les
fenêtres. Le reste de la ville est arrêté : la mémoire ne bouge donc que par les menus.

**Sauvegarde.** Le vrai mode « contrôle de la sauvegarde » (8C1846A0), avec ses fenêtres et une carte qui ment.

Remplacés : la carte mémoire, les lectures du disque, le son.

## 3. Graphe des écrans du titre

Relevé par l'exécution. « s9 » veut dire : passe au mode de jeu 9. La table indice → classe du document 37 (§11) est
juste. Il ne donne pas les sorties : les voici.

| Écran | Sorties | B ou « No » |
|---|---|---|
| 0 `TAdTitleMenu` | 12, s29, s6 (laissé seul 80 s), s32 (combinaison secrète, vue mais non testée) | — |
| 1 `TAdVmuSpace` | 0, 2, 3, 19 | suite |
| 2 `TAdOverwriteNotice` | 0, 1, 19 | suite |
| 3 `TAdStartMenu` | 0, 1, 19 | 0 |
| 4 `TAdNetModeSelect` | 0, 5, 7 | 0 |
| 5 `TAdDifficultySelect` | 4, s15 | 4 ; s15 si une seule difficulté est ouverte |
| 6 `TAdIspNotFound` | 4 | 4 |
| 7 `TAdOnlineFeeNotice` | 4, 6, 9 | 4 |
| 8 `TAdIspPassword` | 12 | passe tout seul |
| 9 `TAdLoginPassword` | 8 | passe tout seul |
| 10 `TAdSerialEntry` | 0, 4, 11, 14 | 0 |
| 11 `TAdHardwareRegister` | 1, 2, 3, 4, 10, 18, 19, 23, s9 | suite |
| 12 `TAdServerNotice` | 10, 20 | aucun : il faut A |
| 13 `TAdServerRules` | 4, s31 | 4 |
| 14 `TAdIspSelect` | 4, 13 | 4 |
| 15 `TAdPSOPlay` | 0, 16 | 0 |
| 16 `TAdSerialRegister` | 0, 4, 11 | suite, 0 ou 4 selon l'origine |
| 17 `TAdPSOConv` | 11, 15, 16 | suite |
| 18 `TAdGuildCardSave` | s6 | passe tout seul |
| 19 `TAdGuildCardLoad` | 17 | passe tout seul |
| 20 `TAdHunLicence` | 4, 10, 16 | 4 quand son menu s'affiche |
| 21 `TAdFlashRegClear` | 0 | suite |
| 22 `TAdPasswordEntry` | 4, s31 | 4 |
| 23 `TAdOptions` | 0 | 0 |

Si une modification passe exprès un des écrans 7, 12, 13 ou 14 (connexion rapide, document 259), toute sortie connue de
cet écran est admise. Sur l'original, c'est la sortie exacte.

Aucun écran n'est sans issue. Le titre demande Start ; l'écran 12 demande A ; l'écran 22 demande un texte ou B.

## 4. Ce que fait l'original, vu en l'exécutant

**Bogues d'origine.** Les règles les connaissent et ne les corrigent pas.

- **Menu fantôme** (8C1E6F5C, écran 10 ; 8C266BA8, écran 16) : la confirmation du numéro de série crée deux fois
  son menu. Le premier n'est jamais détruit. Mesuré : une fenêtre et 176 octets perdus par confirmation, et il
  s'en ajoute une à chaque « No ». Il disparaît en quittant le titre. Sans gravité.
- **Fichier illisible** (8C1838D8 `TAdVmuSaveCheck_run_task`, étape 2) : si la carte répond mais que la lecture échoue
  toujours, le jeu recommence sans fin, sans message. Start + A + B + X + Y est ignoré pendant ce temps
  (`vmu_save_check_flags` bit 0). Retirer la carte débloque : l'invite « pas de carte » s'affiche.
- **Destructeur de `TAdIspSelect`** (8C23DDB8) : il marque deux fois le mauvais menu. Écran détruit pendant la confirmation : le menu de
  confirmation reste (mesuré), et d'après le code il écrit à l'adresse 4. N'arrive que par un retour au titre forcé.

**Pièges pour une modification.** Le jeu d'origine n'y tombe pas.

- `TWindowMenuIconLine_restore_cursor` (8C1CE288) sur une liste vide met le curseur à -1 ; A lit alors hors de la
  liste et plante. Toujours mettre une ligne « rien », comme les écrans d'origine.
- `text_input_set_string` (8C04C464) ne vérifie pas la capacité : 40 lettres dans un champ de 8 écrasent la
  suite. Les appelants d'origine donnent des noms déjà bornés.
- 8C23D1E0 (écran 11) boucle sans fin si le choix du titre vaut 3. Le titre envoie ce choix ailleurs (s29).
- 8C23D594 (écran 12) boucle sans fin si `server_notice_mode` n'est ni 0 ni 1.

**Faits à connaître.**

- Les écrans 8 et 9 demandent le suivant dès leur constructeur : leur saisie de mot de passe n'apparaît jamais.
- B ne ferme pas l'invite d'erreur de sauvegarde : il faut choisir « Oui » ou « Non ».
- En jeu, B ne sort pas d'une saisie passée au clavier USB (touche Y). Start, lui, ferme toujours.
- « う » suivi du signe de voisement donne « ヴ » en katakana : Shift-JIS n'a pas la forme hiragana.
- Le menu d'informations (`TWindowMenuInfomation`) ignore le drapeau de pause 0x40 des autres menus.

**Textes.** Les 5 langues ont les mêmes 37 groupes, de même taille, sauf les groupes 9 et 10. Aucun texte ne déborde des 36
tampons contrôlés.

**Nos documents.** `symbols/globals.csv` donne 128 octets à 8C42D475 `online_idle_text`. Le voisin suivant est 256 octets plus
loin, et le texte anglais en prend 185 : la taille est 256. Le document 37 est juste sur les points testés.

## 5. Force des règles

Mutations vues dans les fonctions citées par chaque règle (`python3 tests/temoins.py`) : **1 910 sur 4 185**.

| Règle | Vues | Règle | Vues |
|---|---:|---|---:|
| MENU-1 | 205 / 327 | JEU-1 | 257 / 351 |
| MENU-2 | 117 / 275 | JEU-2 | 88 / 396 |
| MENU-3 | 66 / 117 | JEU-3 | 107 / 221 |
| MENU-4 | 190 / 310 | ECRAN-1 | 277 / 631 |
| SAISIE-1 | 152 / 179 | ECRAN-2 | 97 / 279 |
| SAISIE-2 | 200 / 596 | ECRAN-3 | 47 / 122 |
| TEXTE-2 | 6 / 7 | ERR-1 | 101 / 374 |

Moins d'une mutation sur deux est vue. Les mutations non vues ont été relues pour MENU, SAISIE et JEU-1 et 3, pas une à
une pour JEU-2, ECRAN et ERR-1. On y trouve : volume et hauteur des sons, couleurs et place des
fenêtres, touche lue « ou » clavier USB quand une seule des deux sources sert, valeur « vrai » rendue à 2 au lieu de 1.
D'autres touchent des branches qu'on n'atteint pas : saisie au clavier USB, autres erreurs de la carte, salon en ligne.

## 6. Limites

- La carte (8) et le panneau de quête (10) sont grisés en ville : leurs fenêtres ne sont pas ouvertes. Les menus des
  boutiques sont dans le document 271.
- Écrans de connexion et salon : le réseau manque. Les modes s9, s15, s29, s31 et s32 ne sont pas suivis.
- Le clavier USB n'est vérifié que pour les flèches et la validation des menus, pas pour la saisie.
- La conversion kana-kanji lit son dictionnaire sur le disque : hors d'atteinte.
- Le changement de langue relit le disque : on vérifie le choix de la langue, pas le chargement.
- Un texte choisi par un indice calculé n'est vérifié que pour le menu principal. Seuls les indices constants du code
  sont dans la table.
- Le temps réel (durée d'un texte, fondu) n'est pas mesuré.
