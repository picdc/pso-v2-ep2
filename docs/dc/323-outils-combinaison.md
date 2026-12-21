# 323 — Outils de combinaison hors zone (phase 205)

_2026-12-21. Spec : `specs/205-outils-combinaison/`. Suite de [308](308-objets-foret.md), même outil et même extension._

## 1. Objets

| Objet | Code GC | Code DC | Id | Usage |
|---|---|---|---|---|
| BURNING VISIT, BLACK KING BAR, SNOW QUEEN, IRON FAUST, POWER MASER | 001501, 002F01, 004501, 004E01, 006D01 | mêmes codes | 2F6 à 2FA | arme |
| Photon Booster | 030E27 | 030E3E | 2FB | « Use » |
| Blue-black stone | 030E03 | 030E3F | 2FC | « Use » |
| Magic Water | 030E05 | 030E40 | 2FD | « Use » |
| Parasitic cell Type D | 030E06 | 030E41 | 2FE | « Use » |

- Les cinq armes sont la variante 1 d'un groupe du DC (FLAME VISIT, MONKEY KING BAR, FROZEN SHOOTER, PANZER FAUST,
  MASER BEAM), avec le même modèle sur GC. Hors de la table de `items176.cpp`, le jeu prend le modèle par le groupe
  (`TItemWeapon::activate`, 8C0759A8). Il ne faut donc que leurs fiches : liste `SAME_LOOK` de l'outil.
- Sur GC, ces outils n'ont aucune source sûre (doc 17 §3). Ici, la boutique d'outils les vend à tour de rôle (29 outils).

## 2. Combinaisons (table du GC, `combi179.cpp`)

| Outil | Pièce équipée | Résultat | Conditions |
|---|---|---|---|
| Photon Booster | FLAME VISIT, PANZER FAUST, FROZEN SHOOTER / MASER BEAM | variante 1 | grind 9 / 20 |
| Blue-black stone | MONKEY KING BAR | BLACK KING BAR | grind 25, niveau 100 |
| Magic Water | PLANTAIN LEAF | PLANTAIN FAN | niveau 100 |
| Parasitic cell Type D | STINK FRAME, PARASITE WEAR:De Rol, :Nelgal, :Vajulla | De Rol, Nelgal, Vajulla, VIRUS ARMOR:Lafuteria | aucune |

- 10 entrées de plus : 50 en tout. Les pièces et résultats d'origine Ver.2 portent le même nom sur GC (contrôle de l'outil).
- Magic Water a une seconde ligne sur GC : FATSIA → PLANTAIN HUGE FAN. FATSIA n'est pas encore portée : ligne écartée
  (`COMBI_LATER`), à reprendre avec elle.
- Le résultat doit être portable par le joueur (`player_check_item_requirements`), comme sur GC.

## 3. Essais dans Flycast

Forêt 1, niveau 200. Codes relevés en mémoire après chaque geste.

| Personnage | Geste | Résultat |
|---|---|---|
| HUmar | MONKEY KING BAR +25, « Use » sur Blue-black stone | BLACK KING BAR équipée |
| HUmar | STINK FRAME, « Use » sur Parasitic cell Type D, quatre fois | De Rol, Nelgal, Vajulla, puis VIRUS ARMOR:Lafuteria, équipées |
| HUmar | PLANTAIN LEAF, Magic Water | « Use » grisé : PLANTAIN FAN n'est pas pour lui (comme sur GC) |
| RAmar | FLAME VISIT +9, FROZEN SHOOTER +9, MASER BEAM +20, « Use » sur Photon Booster | BURNING VISIT, SNOW QUEEN, POWER MASER ; elles frappent |
| RAcast | PANZER FAUST +9, Photon Booster | IRON FAUST ; elle tue un Booma |
| FOnewearl | PLANTAIN LEAF, Magic Water | PLANTAIN FAN équipé |
| HUmar | Quit Game, puis redémarrage à froid | BLACK KING BAR et VIRUS ARMOR toujours là, équipées |

- PANZER FAUST n'est pas portable par un RAmar (fiche DC) : essai avec un RAcast.
- Noms vus dans la liste des objets. Pas vu : vente à la boutique, jeu en ligne.

## 4. Contrôles

Image `zone193.py` (master f523fb1) : « contrôle : OK », piste 3 sha1 `5225a36d737f48f28da7bdef4cbc4522b2001546`.
Extension : 211 680 octets libres (96 de moins). ItemPMT : 29 472 octets sur 38 912.
