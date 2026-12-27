# 579 — Butin tiré par le serveur : Fonds marins et Olga Flow (phase 445)

2026-12-27. Client et cartes inchangés, extension : 0 octet. newserv : branche locale `phase445-ep2-seabed-drops`, commit `5f9fddf0b`, partie de
`feature/dc-v25` (`312b02db9`). Rien n'est poussé.

## 1. Le défaut

- En épisode 2 libre, quand le serveur tire le butin, rien ne tombait aux étages 10, 11 (Fonds marins) et 13 (Olga Flow).
- newserv associe une zone de butin à chaque étage. Pour ces trois-là, la table disait « inutilisé ».
- Le mode par défaut des parties Ver.2 est « client » : il n'est pas touché. Seuls ceux qui tapent `$dropmode` l'étaient.

## 2. La correction

Trois octets dans la table de newserv.

| Étage | Lieu | Zone avant | Zone après |
|---:|---|---:|---:|
| 10 | Fonds marins, haut | 00 | 1C |
| 11 | Fonds marins, bas | 00 | 1D |
| 13 | Olga Flow | 00 | 1F |

Valeurs confirmées par la liste des étages de newserv, par ses zones de butin, et par notre table du disque (`ext190_floors`, tirée du GC, doc
310). Pas relu directement dans le code du GC.

## 3. Vérifié

Image `i443`, deux consoles Flycast. Le serveur confirme son mode au début de chaque essai.

| Mode | Étages | Résultat | Zones tirées |
|---|---|---|---|
| shared | 10, 11, 7 | 43 comparaisons, 0 écart | 1C, 1D, 19 |
| shared, rares forcés | 10, 11 | 0 écart | 1C, 1D |
| duplicate | 10, 11, 7 | 116 objets envoyés à chacun, listes identiques | 1C, 1D, 19 |
| shared, rares forcés | Olga Flow, Ultimate | l'objet tombe et se ramasse | 1F |
| duplicate, rares forcés | Olga Flow, Ultimate | l'objet tombe et se ramasse | 1F |
| shared | 3 et 4 | 29 comparaisons, 0 écart | 15, 16 |
| shared, rares forcés | 7 et 8 | 29 comparaisons, 0 écart | 19, 1A |

- Partout : 0 « Ignored error », 0 « No Episode 2 drop area ».
- `newserv_export.py --verifier` : cartes du serveur et de l'image d'accord.
- Le serveur d'essai réunit la correction et la branche `phase359-ep2-maps` : `feature/dc-v25` seule n'accepte l'épisode 2 qu'en solo. La
  branche livrée compile seule, mais n'a pas été jouée seule.
- La correction se fusionne sans conflit dans `phase451-reunion`.

## 4. Une erreur de banc, corrigée

- La console de newserv refuse `cc …` dès que deux joueurs sont connectés (« multiple clients on game server »). Le banc ne lisait pas ce
  refus : ses essais « serveur » tiraient le butin chez le client. La phase 438 est touchée ; ses étages 3, 4, 7 et 8 sont refaits ici.
- `butin438.py` vise maintenant chaque joueur (`on C-N cc …`) et s'arrête si le serveur ne confirme pas.
- Un Mag n'a pas les mêmes octets chez le serveur et sur la Dreamcast (couleur, QI et synchro rangés ailleurs). Le banc convertit avant de
  comparer.
- En « duplicate », le sol ne suffit pas : un joueur qui frappe ramasse aussi. `serveur445.py` compare les objets envoyés à chacun.

Pas vérifié : trois et quatre joueurs en mode serveur, le mode « private », une vraie console.
