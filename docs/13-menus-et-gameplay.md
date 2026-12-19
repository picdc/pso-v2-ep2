# 13 — Menus et gameplay : ce qu'Ep1&2 apporte à Ver.2 (phase 162)

_2026-12-19. Étude seule : rien n'est construit ni essayé. Sources : C décompilé des deux jeux (hors dépôt),
`analysis/gc-dc-match.tsv`, textes anglais des deux jeux (Ver.2 : jeu de textes `dc-v2` de newserv).
**Lu** = vu dans le code ou les données ; **supposé** = non vérifié._

## 1. Menus : à reprendre

| Idée | GameCube | Ver.2 | Utile seul ? | Effort |
|---|---|---|---|---|
| **PV de la cible** | `TWindowLockOn` a deux jauges de plus (PV verte, PT bleue), remplies à chaque image, mais **cachées** par le jeu (lu) | même fenêtre sans jauge ; le type « jauge » et les PV max des ennemis existent (lu) | oui | faible |
| **Prix sous le curseur** | `TWindowCost` (écran partagé à 3 ou 4 seulement) | déjà portée en phase 143, boutique d'outils, non essayée | oui | fait, à essayer |
| Réponse automatique aux messages | « Answer Service » : oui/non et texte | absent | non | moyen + réseau |
| Liste de joueurs bloqués | par Guild Card, joueur présent ou message | absent | non | moyen + réseau |
| Tableau d'informations | lire et écrire un message par joueur | absent | non | moyen + réseau |
| Échange sécurisé | 33 fonctions, deux confirmations | absent (poser au sol) | non | fort + réseau |

### 1.1 PV de la cible : le détail

- GC : définition 804D04E4, 9 parties. Les parties 7 et 8 sont des jauges, en (10, 50) et (10, 62).
  `TWindowLockOn_refresh_enemy_glyphs` (802626D8) y met PV/PV max et PT/PT max, puis appelle 80243A64, qui
  pose le bit 2 ; `window_parts_render` (80257408) saute les parties qui ont ce bit. Le joueur ne les voit donc
  jamais. Sans doute un reste de mise au point (supposé).
- DC : définition 8C3162F8, 7 parties, aux mêmes valeurs que les 7 premières du GC.
  Création 8C0FCBC0, mise à jour 8C0FCD80, hauteur 99.
- Portage : une définition à 8 parties (jauge de PV seule), et une mise à jour qui remplit la jauge.
  `TWindowSimpleStatus` (8C3131BC) montre une jauge du même type sur DC.
- À contrôler : place de la jauge sous les icônes d'état ; boss et ennemis à plusieurs corps (PV partagés ?) ;
  en ligne, PV des ennemis exacts ou non.

## 2. Menus : déjà dans Ver.2, ou sans intérêt

- **Déjà là** (lu) : tri de l'inventaire automatique et manuel, zoom de la carte, tableau de quête, test des
  musiques, balance du son, langue, choix d'une quantité, pages des cartes et raccourcis, objets non équipables
  grisés, avertissement de la boutique quand l'objet n'est pas équipable.
- **Réorganisation** : sur GC, une page « joueur / scores en ligne / scores hors ligne ». Pas d'information
  nouvelle utile.
- **Propre à la GameCube** : photos, cartes mémoire A/B, écran partagé, modes vidéo, licence, Dolby.
- **Menu principal GC** : 57 fonctions ; l'aspect change surtout. Le menu DC fait le même travail.

## 3. Gameplay (lu, partiel)

| Point | GameCube | Ver.2 | Avis |
|---|---|---|---|
| Bonus déjà actif | un Shifta/Deband plus faible n'écrase pas un plus fort (les deux lus : 80014EEC, 80014CF0) | le dernier remplace toujours | **à reprendre** |
| Jellen et Zalure | (1,3 × niveau + 10) % | (niveau + 10) % | à reprendre si l'on veut des soutiens plus forts |
| MST dans les techniques d'attaque | entière, plus un bonus selon la classe et l'équipement | la moitié | intéressant ; tables de puissance à comparer d'abord |
| MST dans Resta | la moitié | entière | ne pas reprendre |
| Critiques | chance / 500 | chance / 200 (500 en Ultimate) | ne pas reprendre : GC plus faible |
| Gel et choc subis par le joueur | jusqu'à 75 % moins la résistance | 40 % et 6,7 % au plus | ne pas reprendre : plus dur |
| EXP | 100 % au tueur, 80 % aux autres | identique | rien |

Non étudié : puissance et coût des techniques par niveau, niveaux maximum par classe, limites de pile, mags,
tables d'objets, photon blasts en détail.

## 4. Recommandation

1. PV de la cible : petit, utile en solo, code source présent des deux côtés.
2. « Le bonus fort reste » : petit aussi, et sensible avec les PNJ et le mag.
3. Essayer le prix en boutique de la phase 143.

Le reste des menus nouveaux ne sert qu'à plusieurs, et demande aussi un travail sur le serveur.
