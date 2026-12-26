# 567 — Règles écrites pour les zones de l'épisode 1 (phase 369)

_2026-12-26. Code : `ext/zone168` (`ext168_area`), `ext/regles352` (piège). Tests : `tests/test_zone168.py`, `tests/test_regles352.py`,
`tests/jeu/regles369.py`. **Extension : 128 octets, il reste 25 280 octets.** Serveur et cartes inchangés._

## 1. Résultat

Chez nous, tout l'épisode 2 est la zone 18. Des fonctions du jeu ne connaissent que les zones 1 à 17.

| Fonction | En épisode 2, avant | GC | Maintenant |
|---|---|---|---|
| 8C0FE010 `TOMineTrap_ctor`, dégâts **en ligne** | **0** : pas de facteur pour la zone 18 | facteur par zone (80441F90) | formule du Ver.2 (700 × facteur × 1, 3, 5, 7), facteur du GC |
| 8C0FE010, pose chez un boss | permise | refusée (`is_boss_area`) | refusée |
| 8C048F80, vol d'expérience (sorte 3) sur un boss | permis : 40 points par coup en Hard | refusé (`is_boss_area`) | refusé |
| 8C0FDD24 et 8C0FDE04, sons du piège (explosion, activation) | muets | tables 80441E70 et 80441F00 | sons 7 et 8 de la banque 4 |
| 8C0A207C, changer de joueur suivi par la caméra | permis chez un boss | refusé (zones 0x1E à 0x21) | refusé |
| 8C14E418, 8C155BCC, 8C1562A8, 8C1643BC, 8C164C08, 8C178D3C, photon blasts | modèle « hors boss » | pareil | **rien à faire** |

- **Photon blasts** : la zone choisit un paramètre de `TPhotonRainbow`, que son constructeur ne lit pas, ni au GC ni en Ver.2.
- Hors ligne, les dégâts du piège étaient déjà justes : règle 14, doc [462](462-regles-combat.md). Règle coupée : même correction qu'en ligne.

## 2. Comment

- `ext168_area` : dans la zone 18, rend 11 dans une arène et 16 ailleurs ; sinon la zone. Elle remplace `get_current_map_area` dans quatre
  fonctions, par un mot chacune (8C0498DC, 8C0A2210, 8C0FDDEC, 8C0FDECC). Ces mots ne servent qu'à elles.
- 16 est la zone dont viennent toutes nos banques de sons d'épisode 2. Les quatre (`SE_JUNGLE`, `SE_TEMPLE`, `SE_SPACE`, `SE_TOWER`) ont gardé
  les sons 7 et 8. L'explosion est le même échantillon qu'en Forêt et dans les Mines.

## 3. Essais en jeu

`regles369.py`, deux consoles, partie « Ver.2 Episode 2 » en Hard. Piège posé par la fonction réseau du jeu (6x83) ; coup donné par la vraie 8C048F80.

| Étage | Dégâts du piège avant | Après, sur les deux consoles | Vol d'expérience avant | Après |
|---|---:|---:|---:|---:|
| 1 | 0 | 2 100 | 4 | 5 |
| 3 | 0 | 2 415 | cible protégée | 5 |
| 5 | 0 | 2 730 | cible protégée | 6 |
| 10 et 11 | – | 3 045 | – | 5 |
| 12, Gal Gryphon | piège posé | refusé | **40** | 0 |
| 13, Olga Flow | – | refusé | – | 0 |

- 0 erreur au serveur ; le monstre visé a les mêmes points sur les deux consoles après l'explosion.
- Les dégâts du tableau sont ceux du piège ; le monstre perd moins, selon ses résistances.
- « Cible protégée » : le jeu ignore tout coup sur un monstre qui porte le drapeau 0x4000000. Le banc attend maintenant une cible libre.
- Sons : numéros vérifiés avec les vraies fonctions sous qemu et banques relues dans l'image. **Pas écoutés.**
- Mémoire, `charge343.py` 11:21:0 : creux du tas 110 272 octets, plus grand bloc 104 320, 0 refus.

## 4. Pas vérifié

- La caméra : lue dans le code des deux jeux, pas essayée en jeu.
- `TOMineIcon04` (8C13EA90), autre mine au son par zone : muette en épisode 2, laissée. Le GC a un son pour elle (80172168).
- Les dégâts en ligne suivent le Ver.2 (difficulté), pas le GC (niveau) : choix de la phase 352, inchangé.
- Barba Ray et Gol Dragon : même test `is_boss_area`, pas essayés.
