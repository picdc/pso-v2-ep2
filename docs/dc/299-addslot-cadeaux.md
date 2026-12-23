# 299 — AddSlot et deux cadeaux (phase 185)

_2026-12-20. Spec : `specs/185-addslot-cadeaux/spec.md`. Fin du point 5 de [16](../16-butin-temple.md). Suite de
[295](295-combinaisons.md) : même création, même méthode « use »._

## 1. Ce qui est ajouté

| Objet | Code GC | Code DC | Id | « Use » |
|---|---|---|---|---|
| AddSlot | 030F00 | 030E2A | 274 | un emplacement d'unité de plus à l'armure équipée, quatre au plus |
| Easter Egg | 031501 | 030E2B | 275 | donne une arme : SONIC KNUCKLE, WOK OF AKIKO'S SHOP, ROCKET PUNCH, HUGE BATTLE FAN, RABBIT WAND, DRILL LAUNCHER, MARINA'S BAG ou PANTHER'S CLAW |
| Jack-O'-Lantern | 031502 | 030E2C | 276 | donne un objet de mag : Cell of MAG 502 ou 213, Parts of RoboChao, Heart of Opa Opa, Heart of Pian ou Heart of Chao |

- Poids du tirage : ceux du GC. « Use » est grisé sans armure ou à quatre emplacements, et pour un cadeau quand le sac est plein.
- Vendus un à un à la boutique d'outils, à tour de rôle avec ceux des phases 179 et 183 (moyen d'essai).

## 2. Ce qui n'est pas repris

- **Christmas Present (031500)** : ses neuf objets sont des Heart et des Kit pour des mags que la Ver.2 n'a pas. Il n'aurait rien à
  donner.
- AMORE ROSE (7 sur 100, Easter Egg), Heart of Chu Chu et Heart of KAPU KAPU (13 chacun, Jack-O'-Lantern) : absents de la Ver.2,
  retirés du tirage. Les autres gagnent leur part. (Tous remis depuis : phase 208, puis 412.)

**Piège** : un même code n'a pas toujours le même sens dans les deux jeux. 030E0D est Heart of Angel sur GC et un badge en Ver.2. La
première version comparait les codes et aurait donné des badges. L'outil compare maintenant aussi les **noms**.

## 3. Code

- `gift185.cpp` : table, « Use » et grisé. `combi179.cpp` lui passe les variantes 2A et suivantes.
- AddSlot écrit `TItemProArmor` +0x1D8, que le jeu recopie dans l'octet 5 des données. `use` est appelée chez tous les joueurs
  (6x27) : chacun met à jour sa copie.
- Un cadeau est tiré chez celui qui l'ouvre ; l'objet part aux autres par 6x2B.
- `items176.py` contrôle la table contre l'ItemPMT du GC (racine +0x50).
- ItemPMT : 25 792 octets sur 26 624.

## 4. Essais dans Flycast

FOnewearl de niveau 200, 30 objets en main, armure à deux emplacements.

| Geste | Vu |
|---|---|
| Cadeau avec 30 objets | « Use » grisé, rien ne change |
| AddSlot, deux fois | 2 → 3 → 4 emplacements, un AddSlot consommé à chaque fois |
| AddSlot à quatre emplacements | grisé |
| Unités dans les emplacements 3 et 4 | équipées |
| Easter Egg, deux fois | MARINA'S BAG, PANTHER'S CLAW |
| Jack-O'-Lantern, deux fois | Heart of Pian, Heart of Opa Opa |
| Quit Game, redémarrage à froid | quatre emplacements, unités et objets donnés toujours là |

Les poids du tirage sont contrôlés par les tests (chaque tirage possible), pas en jeu. Non vérifié : achat en boutique, jeu à deux
ou en ligne, console.

## 5. Contrôles

Suite complète : 540 tests, 0 échec, 17 sautés. Image : « contrôle : OK », piste 3 sha1
`6d00c32d7b111a2e7e8dee1bc957fafd5eee5b4c`. Extension : 500800 octets sur 523264, il en reste 22464.
