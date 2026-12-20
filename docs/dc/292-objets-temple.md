# 292 — Objets rares du Temple, lots 1 à 3 (phase 176)

_2026-12-20. Spec : `specs/176-objets-temple/`. Étude : [16-butin-temple](../16-butin-temple.md). Méthode : [251](251-arme-gc-1.md)._

## En bref

Quatorze objets du GC dans l'image, en plus de tout ce que contient celle de la phase 174 :

| Objet | Code DC | Id | Modèle GC → entrées DC (modèle, texture) |
|---|---|---|---|
| DARK BRIDGE (phase 146) | 000B07 | 254 | 189 → E4, EB |
| FLOWEN'S SWORD 3060, 3067, 3082, 3084 | 000208 à 00020B | 255 à 258 | 158 → E5, EC |
| DB's SWORD 3067, 3077 | 000108, 000109 | 259, 25A | 153 → E6, ED |
| YASHA | 001007 | 25B | 157 → E7, EE |
| KAMUI | 001008 | 25C | 155 → E8, EF |
| RECOVERY, ASSIST, RED, BLUE, YELLOW BARRIER | 01023A à 01023E | 25D à 261 | aucun, comme sur GC |

Vu dans Flycast : boutiques, achat, équipement, modèles, coups, sauvegarde, rechargement (§5). Pas essayé sur console.

```sh
python3 -I tools/dc/items176.py build --cdi $CDI --gc-files disc/extract/files --gdi GDI_DIR   # image complète
python3 -I tools/dc/items176.py data --cdi $CDI --gc-files disc/extract/files --work DIR       # fichiers d'objets seuls
python3 tests/run.py test_items176
```

## 1. Données (`tools/dc/items176.py`)

- **ItemPMT** : 26 112 octets sur 26 624, donc **512 libres**. Les groupes d'armes 1, 2, 0xB et 0x10 sont recopiés en fin de
  réservoir avec leurs nouvelles variantes. Les boucliers sont insérés avant l'entrée « ???? » : le jeu la prend au rang
  « nombre de boucliers » (8C1584B4), elle suit donc toute seule.
- **Sons de bouclier** : la table a une entrée par bouclier. Celle du Shield ordinaire est recopiée pour les cinq neufs.
- **Modèles** : GJ → chunk (F6). Le plus gros prend 0x1160 ; seule DARK BRIDGE (0x1D20) demande la place de 0x2000.
- **Textures** : le GC donne les mêmes index globaux aux textures des deux épées. Le jeu les partagerait : index neufs.
- **Limite proche** : `item_texture_request` prend le numéro de modèle sur un octet, 255 modèles au plus ; 233 pris.

## 2. Code (`ext/items176/`)

Remplace `ext/weapon146` (mêmes adresses). Une table {groupe, variante, modèle, texture, nœuds photon, traînée} ; l'outil la
compare aux fiches du GC à chaque construction. Quatre détours (8C0759A8, 8C076238, 8C18B540, 8C18F41C) et cinq mots. Aucun
conflit avec les mots de la phase 174.

- Les champs GC `a1_0` et `a1_1` sont les **nœuds photon** de l'arme, `trail1_x` et `trail1_y` les nœuds de sa **traînée**.
  Sur DC, ils dépendent du groupe. L'épée de Flowen (1 au lieu de 2) et celle de DB (4, 3 au lieu de 1, 2) en avaient besoin.
- Les BARRIER ne demandent pas de code : après 0x39, `TItemProShield_create` prend la classe simple.
- YASHA et KAMUI : genre sabre (1), comme AGITO, dont ils rejoignent le groupe. Animations du sabre, pas celles du GC.

## 3. Obtention : les boutiques

À chaque arrivage, la boutique d'armes vend trois armes neuves et celle d'armures deux BARRIER, à tour de rôle. Au niveau
200 les listes sont déjà pleines (16 et 21 places) : ces objets y remplacent les derniers articles. C'est un moyen d'essai ; les
prix sont ceux de la formule du jeu (6 134 à 96 000 mésètes, 364 pour un BARRIER). Le butin au Temple reste à faire.

## 4. La couleur de DARK BRIDGE

Question du doc 251 : arme orange vif, texture brune. Son matériau est en mélange **additif** (source alpha, destination 1) et
ignore la lumière : sa texture s'ajoute au décor. Des armes d'origine de la Ver.2 ont le même mélange (entrée 0x0A). C'est donc
l'aspect demandé par le modèle GC, pas un défaut de conversion. Pas de comparaison avec une GameCube.

## 5. Essais dans Flycast

HUmar d'essai, niveau 200, hors ligne. Scripts et captures : `pso/scratch/p176/j/`.

| Point | Vu |
|---|---|
| Noms, stats, conditions | FLOWEN 3060 : ATP +243, ATA +7, chance +5 ; KAMUI ATP +650 |
| En main | FLOWEN avec son tranchant photon, DB avec sa lame et sa traînée verte, YASHA, KAMUI |
| Coups | Boomas tués avec les trois familles |
| YASHA et KAMUI | sombres, comme AGITO au même endroit |
| BARRIER | DFP +2, EVP +25, équipé |
| Codes inexistants (00020D, 01023F) | « ???? », « Cannot Equip » |
| Boutiques | achat d'une DB's SWORD et d'un YELLOW BARRIER |
| « Quit Game », redémarrage à froid | le YELLOW BARRIER acheté est toujours équipé |
| Arrivages (seconde image) | 16 armes dont 3 neuves, 21 articles d'armure dont 2 BARRIER |

Non essayé : vente, banque, en ligne, console, blocage avec un BARRIER. Les FLOWEN 3067 et 3084 et la DB 3077 n'ont été
vues que dans la liste ou pas du tout ; elles ont le même modèle que les autres.

## 6. Reste du Temple

Unités (Cure/Poison, Cure/Slow), outils, cadeaux : code à écrire. YAMATO, ASUKA, RED SCORPIO, MAHU : genres absents de la
Ver.2. newserv : ces codes manquent à ses tables DC V2.

## 7. Contrôles

- Suite complète : 468 tests, 0 échec, 17 sautés ; plus les 6 de `test_items176`, lancés à part.
- Image : « contrôle : OK » ; piste 3 sha1 `cb72b3a1a34e75b668166816d5436fbe43b02161` ; construction en 5 minutes.
- `tests/run.py -j` lance maintenant `test_comparer` test par test : 1 min 46 au lieu de 6 à 7 minutes.
