# 428 — Le tampon de sommets débordait dans le tas (phase 308)

_2026-12-22. Suite des docs 256 et 264 (phase 161). Code : `ext/zone161/tampon308.cpp`, `ext/zone161/core.json`. Test :
`tests/test_tampon308.py`. Brouillon : `../scratch/p308/`. Défaut trouvé par la session Objets (q222)._

## En bref

- **Corrigé.** Le décor fixe translucide remplissait la liste translucide, puis la liste percée, puis écrivait dans le tas.
- Toute bande qui ne tient pas est sautée. Au point exact, à la même séquence : tas rompu avant, sain après, interface visible.
- Le défaut touchait aussi la **Jungle Est** (q494, étage 7), pas seulement la Côte de nuit.
- **Reste visible** : à la Jungle Est, la nappe de reflets sur l'eau disparaît à certains angles (§4).
- **Pas prouvé** : la tenue de ces vues sur une vraie Dreamcast (§5).

## 1. La cause

Le bloc 8CDB8660 (1 098 528 octets) contient deux listes : translucide (0xF0000 octets), puis percée (0x1C000). Le tas suit.

- Qui dépasse : `ext169_draw_static_objects` (phase 169, objets fixes du décor). Le garde-fou de la phase 161 ne couvre que les
  objets **animés**. Relevé par une sonde sur `njEndVertex`, dans une image qui déborde.
- De combien : 0x108320 octets demandés dans l'image tracée, soit 0x18320 de trop. Sur d'autres images, toute la liste percée
  est remplie et l'en-tête du bloc 8CEC4980 est écrasé.
- Quand : surtout pendant que la caméra se déplace et voit plusieurs salles. Une mesure caméra posée ne le montre pas toujours.
- L'interface disparaît avant même que le tas casse : `njUserClipping` écrit ses découpes (environ 2,5 Ko) au début de la
  liste percée, et le débordement les écrase. C'est la lecture du code ; l'effet exact à l'écran n'a pas été isolé.

## 2. La correction

- **Fin de bande** (`njEndVertex`, 8C387FB0) : le pointeur translucide n'avance plus au-delà d'une limite. La bande de trop est
  écrasée par la suivante. Comme l'original, la fonction n'utilise que r0 à r4.
- **Décor compilé** (`njDirectDrawObject`) : il écrit la liste sans passer par `njEndVertex`. La taille du modèle est lue avant ;
  un modèle qui ne tient pas est sauté. Le balayage n'en a sauté aucun.
- **Deux limites** : 0x14000 octets sous la fin de la liste, et 0x24000 pendant le décor. La différence est gardée pour le ciel, les
  personnages, les effets et l'interface, dessinés après.
- **Même bloc, autre partage** : liste translucide 0xF0000 -> 0x104000, percée 0x1C000 -> 0x8000. Aucun octet de tas en plus.

Une bande est écrite avant d'être refusée : la réserve doit donc contenir la plus grande bande. Mesuré en mémoire sur les
cartes chargées : 0x1ED00 octets (Jungle Est, 3 943 points), puis 0xEA60 (arène, variante 8) et 0xB460 (Tour). Marge : 0x5300 octets.
**Une carte nouvelle avec une bande de plus de 0x24000 octets casserait cette garantie.** Pour les personnages, ennemis et effets
(réserve 0x14000, soit 2 559 points par bande), les bandes n'ont pas été mesurées une à une.

Coût : extension +992 octets. Jeu : 8 mots de plus, un mot déjà modifié par la phase 161 (8C01BF68), un détour de 12 octets.

## 3. Essais (Flycast)

Au point exact (q216, étage 0x10 variante 27, (-1575,4, 10, -341,3)), même séquence de rotations sur les deux images :

| | Avant | Après |
|---|---|---|
| Liste percée | remplie jusqu'au bout (0x1C000) | intacte au-delà des découpes |
| Tas | rompu en 8CEC4980 au deuxième passage | sain, quatre passages |
| Cadence | 31 images/s | 31 images/s |
| Bandes sautées | — | 34, au premier passage |

Balayage : joueur posé au centre des sections (12 au plus par carte), 8 angles, 40 images par vue.

| Parcours | Étages chargés | Tas | Bandes sautées |
|---|---|---|---|
| Jeu libre | 15 | sain | Jungle Est 863, Côte 17 910 |
| q216 | 1 à 10 | sain | Jungle Est 917, Côte 26 667 |
| q201 | 9, 16 | sain | Côte 24 168, Côte de nuit 17 331 |
| q494 | 5 à 9, 17 | sain | Jungle Nord 85, Jungle Est 822, Côte 21 309 |

- La réserve n'est entamée qu'à la Jungle Est, jusqu'à 0x5300 octets de la fin.
- Étage 11 de q216 : non chargé, retour à l'étage 0. La quête ne l'utilise pas (étages 0, 9 et 16), et l'ancienne image n'y a que
  1 888 octets libres.
- Vaisseau et Temple : aucune bande sautée. q239 et les quêtes du Labo : pas balayées.

## 4. Ce qui se voit

- Côte et Côte de nuit : bandes sautées pendant les déplacements de caméra ; aucune aux deux vues les plus chargées, caméra posée. Vues
  identiques à l'ancienne image.
- **Jungle Est** : 8 angles essayés caméra posée, salle (-180, 0, 180). À l'angle 0x6000, 20 bandes sautées par image : la nappe de
  reflets sur l'eau (une seule bande de 0x1ED00 octets) manque. En tournant, elle peut donc apparaître et disparaître.
- Remède proposé, pas fait : découper cette nappe à la conversion, pour ne dessiner que les morceaux visibles.

## 5. Limite de la console, à vérifier

La puce range opaque et translucide dans une même zone de VRAM (`TA_ISP_BASE` à `TA_ISP_LIMIT`), de 0x10F700 octets. Le total
envoyé atteint 0x20DA20 à la Jungle Est, en jeu libre. Flycast l'accepte. Une console range les points sous une autre forme et
écarte ce qui est hors champ : le total réel n'est pas connu. Un essai sur console est nécessaire. Le jeu libre est concerné aussi.

## 6. Pièges de mesure

- Remplir les listes d'un motif pendant le jeu **bloque l'affichage** (2 images/s, écran figé), avec un tas qui reste « sain ». N'écrire
  le motif que dans les zones jamais envoyées, et contrôler la cadence (8C58C960) à chaque mesure.
- Le pointeur lu au vblank ne montre pas le pic.
- Un code déjà traduit par Flycast ignore une modification en mémoire : poser une sonde au démarrage.
