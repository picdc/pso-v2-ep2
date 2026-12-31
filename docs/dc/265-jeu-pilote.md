# 265 — Le jeu piloté dans Flycast (phase 160, lot 9)

_2026-12-19. Premiers essais automatiques **dans le vrai jeu**, sur un écran virtuel. Ni console, ni son._

## 1. Commandes

```
python3 tests/jeu/visite.py DISQUE.gdi NOM --ecran 92 --coeurs 0-1     # visite des zones, photos, resultats.csv
python3 tests/jeu/visite.py --juger NOM REFERENCE                      # compare deux tournées
python3 tests/jeu/identite.py                                          # console d'essai à l'identité inventée
python3 tests/jeu/enligne.py DISQUE.gdi NOM [--sans-157] [--patch X.s] # en ligne, puis hors ligne
python3 tests/jeu/enligne.py DISQUE.gdi NOM --boss-tous                # idem avec les quatre boss
python3 tests/jeu/enligne.py DISQUE.gdi NOM --annuler                  # B pendant la numérotation
python3 tests/jeu/fai.py DISQUE.gdi NOM aucune|deuxieme|auto|auto2 [--sans-157]    # sans fournisseur d'accès, connexion 2 seule, choix automatique (497)
python3 tests/jeu/multi.py DISQUE.gdi NOM [--vmu-hote FICHIER]         # partie à deux
python3 tests/jeu/multi.py DISQUE.gdi NOM --depart                     # à trois, le meneur s'éteint en plein combat
python3 tests/jeu/boss.py DISQUE.gdi NOM [--zones 14] [--diff 0,3]     # combats de boss hors ligne
```

Tout s'écrit dans `pso/scratch/p160/flycast/parties/NOM/`. La console enregistrée et le personnage d'essai sont dans
`pso/scratch/p160/flycast/base/` : **données personnelles, jamais dans le dépôt**. Depuis le 2026-12-19, les essais
n'utilisent plus que `base-essai/`, une copie où `tests/jeu/identite.py` a remplacé le numéro de série, la clé et les
identifiants par des valeurs inventées (la visite ci-dessous date d'avant ; elle tournait sans réseau).

## 2. Comment ça marche

- `tests/jeu/pilote.py` lance Flycast sur son propre écran Xvfb, avec ses propres réglages et cartes mémoire.
- `tests/jeu/flycast.lua` utilise le Lua intégré à Flycast. Entre deux images du jeu, il lit et écrit la mémoire,
  et tient les boutons. Pas de touche perdue, pas d'attente au hasard.
- `tests/jeu/visite.py` passe les vrais menus jusqu'à « OFFLINE MODE », puis relance une partie dans chaque zone par le
  mécanisme du jeu (`offline_start_area` 8C30BC48, lu par `game_mode_offline_init`). La variante de carte est imposée
  pendant le chargement ; le jeu n'en tire que trois par zone (`map_variations_range_table_a` et `_b`).
- Avance rapide et lecture rapide du disque : environ 8 secondes par visite. Les temps de chargement ne sont donc
  **pas** ceux d'une console.

## 3. Le réseau est coupé, et pourquoi

**Le réglage `[network] Enable = no` de Flycast ne coupe pas son modem émulé.** Lors du deuxième essai de menus, le
script a validé « ONLINE MODE » : Flycast a composé par DCNet et atteint le choix des vaisseaux d'un serveur PSO public,
avec la console enregistrée. Le patch 157 venait d'enchaîner tous les écrans intermédiaires, comme prévu pour lui.

Depuis, Flycast est lancé dans un espace réseau vide (`unshare --net`) ; s'il ne peut pas être créé, rien n'est lancé.
Le pilote s'arrête aussi s'il voit le mode en ligne (16).

## 4. Ruines 3 en Ultimate

Les trois variantes se chargent bien avec l'image 157 : décor, objets et joueur en place.

Contre-épreuve avec le GDI de la phase 154, jamais refait : il a encore la liste de cartes effacée (docs/dc/260).
Le jeu **ne plante pas**, mais le décor est faux. Un essai qui ne guette que les plantages ne verrait rien : d'où la
comparaison des photos avec le disque sans patch (écart 0,11, contre 0,03 entre deux variantes ; seuil 0,06).

## 5. Visite complète

15 zones × 4 difficultés. Toutes les variantes que le jeu peut tirer en Normal et en Ultimate, une seule en Hard et en
Very Hard : 92 visites par disque.

| Disque | Visites | Pannes |
|---|---:|---:|
| `p157/gdi/disc.gdi` (156 + 157) | 92 | 0 |
| `p149/base/disc.gdi` (aucun patch) | 92 | 0 |

Comparaison : mêmes nombres d'ennemis et d'objets partout, aucun décor différent. Écart de photo le plus grand : 0,047
(De Rol Le en Ultimate, en mouvement). Le GDI fautif de la phase 154 donne 0,112 en Ruines 3 : il serait refusé.

## 6. En ligne, contre un newserv local

newserv est le fork de l'utilisateur (`293ca32`), compilé dans `pso/scratch/p160/newserv/` (`compiler.sh`). Il tourne
dans le même espace réseau vide que Flycast, à l'adresse 10.77.0.1, et répond aussi au DNS. Rien ne sort.

L'essai : connexion, partie en **Hard** (la fiche n'y a aucun drapeau), Forêt 1, Dragon, retour en ville. Puis console
relancée **hors ligne** avec la même carte mémoire, et passage sur le téléporteur principal.

| Disque | Serveur | Fiche en Hard, relue hors ligne | Téléporteur hors ligne |
|---|---|---|---|
| 156 + 157 | sans patch | 0x14, 0x16, 0x17, 0x18 | Forêt 1, **Grottes 1** |
| aucun patch (témoin) | sans patch | rien | Forêt 1 |
| aucun patch | `ProgressionOnlineToOffline.s` | 0x14, 0x16, 0x17, 0x18 | Forêt 1, **Grottes 1** |

- **Connexion rapide (157)** : après l'appui sur ONLINE MODE, aucun bouton jusqu'au menu du serveur. Sans le patch, il
  faut répondre à quatre écrans, dont trois où le curseur est sur « No ».
- Aidé par l'essai : changements d'étage demandés en mémoire, points de vie du Dragon mis à 1, puis coups donnés par le
  personnage ; la suite est le code du jeu. La difficulté Hard est forcée hors ligne (elle n'y est pas encore ouverte).

## 7. Les quatre boss

Hors ligne (`tests/jeu/boss.py`), Normal et Ultimate, disque 156 + 157 et disque sans patch : les huit combats vont au
drapeau de victoire sur les deux disques.

| Boss | États traversés | Drapeau |
|---|---|---|
| Dragon | 29 (arrivée), 0, 2, 13, 5, 21 (mourant), 22 (mort) | 0x17 |
| De Rol Le | 1 (arrivée), attaque, 30 (coule), 31 (mourant), 32 (mort) | 0x20 |
| Vol Opt | écrans, puis seconde forme | 0x2A |
| Dark Falz, Normal | 1 à 9 : monument, sbires, formes 1 et 2 | 0x35 |
| Dark Falz, au-delà | 1 à 9, puis 11 à 14 : forme 3 | 0x37 |

**Les coups ne sont pas donnés.** L'essai met les points de vie à 0 et pose le bit « mort » quand le boss est touchable
(De Rol Le : résistance du corps à 0), et mène le joueur au monument de Dark Falz. La suite est le code du jeu.

En ligne, en Hard, les quatre boss dans la même partie, puis console relancée hors ligne :

| Disque | Fiche relue hors ligne | Téléporteur hors ligne |
|---|---|---|
| 156 + 157 | 0x14, 0x16..0x18, 0x20, 0x21, 0x29, 0x2A, 0x30, 0x32..0x37 | Forêt 1, Grottes 1, Mines 1, Ruines 1 |
| extension 155 (sans 157) | les mêmes | les mêmes |
| aucun patch (témoin) | rien | Forêt 1 |

## 8. Annuler la connexion

B pendant la numérotation : le jeu rend 0xC (`online_network_start_result` 8C4E8D80) et revient à l'écran titre. Avec
le patch 157, il ne rappelle pas tout seul (15 s de menus surveillées), deux fois de suite ; ensuite ONLINE MODE se
connecte normalement. Même résultat sur le disque sans patch.

## 9. À deux

`tests/jeu/multi.py` : deux Flycast dans le même espace réseau isolé, deux consoles inventées (`base-essai/` et
`base-essai2/`), la même équipe en Hard, disque 156 + 157 des deux côtés. Chaque console place les deux joueurs au même
endroit, en ville et en Forêt. Fiche hors ligne de l'invité, parti de zéro :

| Événement | Partie en cours chez l'invité | Fiche de l'invité |
|---|---|---|
| rejoint un hôte qui a tout fini en Hard | tous les drapeaux de l'hôte | **rien** |
| entre en Forêt | | 0x14 |
| l'hôte bat le Dragon seul, l'invité en ville | 0x16, 0x17 | **rien de plus** |
| De Rol Le vaincu, les deux présents | 0x20 | 0x20, 0x21 |

La règle de la phase 155 tient donc : seule une victoire à laquelle on assiste compte. Conséquence visible : l'invité a
ensuite, hors ligne, Forêt 1 et Mines 1, **sans les Grottes** (le Dragon lui manque).

**À trois, départ du meneur** (`multi.py --depart`) : trois consoles devant le Dragon, celle de l'hôte, meneur de
l'équipe, est éteinte d'un coup (aucun message d'adieu) pendant que le Dragon attaque. Les deux autres voient le départ,
s'accordent sur le même nouveau meneur (place 1), finissent le combat, et ont 0x16, 0x17 et 0x18 dans leur fiche (non relue hors ligne).

## 10. Sans fournisseur d'accès

`tests/jeu/fai.py` change la flash de la console, après le démarrage de Flycast (qui y remet toujours la connexion 1) et
avant que le jeu la lise. Même résultat avec 156 + 157 et sans patch, aux écrans sautés près :

| Connexions réglées | Après ONLINE MODE |
|---|---|
| aucune | avis des frais, « ISP Information Not Found », retour au choix du mode ; OFFLINE MODE marche |
| la 2 seulement (le disque demande la 1) | écran « Select an ISP. » ; la ligne 1 est refusée, la 2 mène au salon |

Trouvé au passage : le jeu ne lit les numéros que si le bloc de flash 0xC0 (connexion 1) porte la marque `SEGA`. Sans
elle, une connexion 2 pourtant complète s'affiche « not registered ». C'est le jeu d'origine, pas le patch ; je ne sais
pas si une vraie console peut se trouver dans ce cas.

## 11. Ce que cela ne dit pas

- On voit l'entrée de chaque zone, pas la zone entière : ni les salles suivantes, ni les ennemis, ni les combats de
  boss à coups réels. Les attaques des boss ne sont presque pas vues : ils meurent très vite.
- Le personnage est de niveau 200 ; les zones sont ouvertes de force, pas par l'histoire.
- En ligne : trois joueurs au plus, presque immobiles, par un réseau local sans délai. Non essayés : quatre joueurs,
  échanges, perte de paquets.
- Ni son, ni vitesse réelle, ni console.
