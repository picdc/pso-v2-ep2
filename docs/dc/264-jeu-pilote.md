# 264 — Le jeu piloté dans Flycast (phase 160, lot 9)

_2026-12-19. Premiers essais automatiques **dans le vrai jeu**, sur un écran virtuel. Ni console, ni son._

## 1. Commandes

```
python3 tests/jeu/visite.py DISQUE.gdi NOM --ecran 92 --coeurs 0-1     # visite des zones, photos, resultats.csv
python3 tests/jeu/visite.py --juger NOM REFERENCE                      # compare deux tournées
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

## 6. Ce que cela ne dit pas

- On voit l'entrée de chaque zone, pas la zone entière : ni les salles suivantes, ni les ennemis, ni les combats de
  boss jusqu'au bout.
- Le personnage est de niveau 200 ; les zones sont ouvertes de force, pas par l'histoire.
- Rien en ligne : les patchs 155 et 156 demandent un serveur. Avec newserv dans le même espace réseau isolé, ce serait
  possible sans toucher Internet.
- Ni son, ni vitesse réelle, ni console.
