# 304 — Objets du Vaisseau (phase 186)

_2026-12-20. Spec : `specs/186-objets-vaisseau/spec.md`. Suite de [292](292-objets-temple.md), [294](294-armes-genres-absents.md),
[295](295-combinaisons.md) et [297](297-merge.md) : même extension, même outil._

## 1. Objets

| Objet | Code GC | Code DC | Id | En Ver.2 |
|---|---|---|---|---|
| GUILTY LIGHT | 008B01 | 000709 | 277 | classe Rifle, comme RED SCORPIO |
| DB's SWORD (3070) | 009006 | 00010A | 278 | classe Saber |
| GREENILL CARD | 009301 | 000509 | 279 | classe Slicer, comme MAHU |
| REDRIA CARD | 009306 | 00050A | 27A | classe Slicer |
| Amplifier of Anti | 030E17 | 030E2D | 27B | RECOVERY BARRIER → ANTI MERGE |
| Amplifier of Shifta | 030E18 | 030E2E | 27C | ASSIST BARRIER → SHIFTA MERGE |
| Amplifier of Foie | 030E1A | 030E2F | 27D | RED BARRIER → FOIE MERGE |
| Amplifier of Gibarta | 030E1E | 030E30 | 27E | BLUE BARRIER → GIBARTA MERGE |
| ANTI MERGE | 01023B | 010242 | 27F | portée d'Anti × 2 |
| SHIFTA MERGE | 01023C | 010243 | 280 | portée de Shifta × 2 |
| FOIE MERGE | 01023E | 010244 | 281 | Foie + 30 % |
| GIBARTA MERGE | 010243 | 010245 | 282 | Gibarta + 30 % |

Les autres objets du Vaisseau sont ceux du Temple, déjà faits (phases 176 à 185).

## 2. Code

- **Portées** : Shifta (13), Resta (15) et Anti (16) d'un joueur prennent leurs cibles dans le curseur de visée. Le crochet de la
  phase 183 (`ext183_lockon_configure`) sert aux trois. Les techniques d'attaque n'y gagnent rien.
- **Puissance** : `init_params` de Foie 8C0B1448 et de Gibarta 8C0B1F5C, recompilées comme celles de Barta et Zonde.
- **Combinaisons** : sept lignes de MERGE dans `combi179.cpp`. RECOVERY et BLUE BARRIER vont chacun avec deux amplificateurs.
- **Archives** : une entrée par couple (modèle, texture). Les deux cartes ont le même modèle et chacune sa texture.
  `ItemModel.afs` 247 fichiers, `ItemTexture.afs` 254.

## 3. Places restantes

| Table | Pris | Limite |
|---|---:|---:|
| ItemPMT | 26 112 octets | 26 624 |
| Textures d'objets (un octet dans **nos** tables, 32 bits dans le jeu) | 254 | 256 |
| Modèles d'objets (numéro sur un octet, décalé de 1) | 247 | 255 |

**À faire avant la zone suivante** : élargir le champ `texture` de nos deux tables, et agrandir le tampon de l'ItemPMT. Pour les modèles,
`item_texture_request` (8C19373C) ajoute 0xD1 au numéro quand le type vaut 1 : on peut dépasser 255 par là.

## 4. Essais dans Flycast

Niveau 200, Forêt 1, techniques au niveau 15.

| Mesure | Sans | Avec le sien | Avec un autre MERGE |
|---|---:|---:|---:|
| Portée de Shifta (curseur) | 221 | 442 | 221 (ANTI, FOIE) |
| Portée d'Anti (curseur) | 195 | 390 | 195 (SHIFTA, FOIE) |
| Foie, dégâts sur un Booma | — | 261 | 200 (GIBARTA) |
| Gibarta, dégâts sur un Booma | 191 | 248 | 191 (FOIE) |

- Les quatre combinaisons faites au menu, un bouclier après l'autre.
- GUILTY LIGHT (ranger) et DB's SWORD : modèle correct, un Rappy tué avec chacune.
- GREENILL CARD et REDRIA CARD (force) : carte verte, carte rouge ; même protocole pour les deux, 4 salves sur 6 touchent, environ 125
  de dégâts par coup.
- Quit Game puis redémarrage à froid : les quatre MERGE et les deux cartes sont là, REDRIA CARD et FOIE MERGE toujours équipés.
- Pas vu : un allié touché à la portée doublée (une seule console), achat en boutique, jeu en ligne, console.

## 5. Contrôles

Suite complète : 540 tests, 0 échec, 17 sautés. Image : « contrôle : OK », piste 3 sha1
`583f9961b42b157db2c440d35fa13fcfbe22ca85`. Extension : 501 536 octets sur 523 264, il en reste 21 728 ; ce lot en prend 736.

Mots du jeu modifiés : détours 8C0B1448 et 8C0B1F5C ; bornes des archives et des étoiles (8C1941F8, 8C194214, 8C15894C) relevées.
