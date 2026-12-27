# 577 — Tampon des paquets : 40 Ko au lieu de 56 (phase 372)

_2026-12-27. Décision de l'utilisateur, transmise par la coordination. Mesures sur Flycast, image de la phase 372._

## 1. Ce qui change

`demo_record_buffer` (8C09CE50) garde les paquets reçus pendant un chargement en ligne, puis les rejoue. Il est réservé pendant toute la connexion. Quatre mots,
déjà changés par la phase 363 (doc [561](561-fonds-marins-libre-a-deux.md) §4), passent de 0xE000 à **0xA000** : 8C09CE88, 8C09CEDC, 8C09CF24, 8C09CF7C.

- Origine 128 Ko, phase 363 56 Ko, maintenant **40 Ko (40 960 octets)**. Hors ligne, rien ne change : il n'est pas réservé (phase 197).
- Extension : marge inchangée, 25 280 octets. Serveur et cartes inchangés.
- `tests/test_arrivee363.py` joue les vraies fonctions sous qemu à cette taille : rien n'est écrit au-delà. Ce qui ne tient pas est laissé, le reste est rejoué dans l'ordre.

## 2. Mesures

Fonds marins, étage 11, carte 21 (la plus lourde), équipe lourde, arrivées en plein combat (`quatre370.py`) :

| Passage | Refus | Creux du tas | Plus grand bloc | Tampon au plus |
|---|---:|---:|---:|---:|
| 4 consoles, chef éteint | 0 | 80 928 | 28 384 | 17 852 |
| 4 consoles, chef éteint | 0 | 80 832 | 32 448 | 18 068 |
| 2 consoles, le chef reste | 0 | 88 064 | 88 064 | 15 224 |

- 78 monstres sur 78 aux trois passages, 0 écart, 0 « Ignored error ».
- **Creux dans la règle** (65 536) : 15 296 octets de marge à quatre. Avant : 62 464 à 64 544.
- **Plus grand bloc sous 32 768 à quatre** : exception acceptée par l'utilisateur, pour cette carte à quatre joueurs et sans refus (doc [542](542-charge-memoire.md) §5).
- **Remplissage** : le maximum de toutes les mesures reste 18 436 octets (doc [568](568-ep2-a-quatre.md) §5). Il reste 22 524 octets, soit plus de la moitié du tampon.

## 3. Pas vérifié

- Un vrai modem : le chargement et l'envoi de l'état y ont une autre vitesse, le tampon peut se remplir davantage. Un paquet qui n'y tient pas est perdu, et la partie se
  désynchronise.
- Une vraie console.
- Les autres étages n'ont pas été remesurés : ils étaient dans la règle avec 56 Ko, et le tampon est seulement plus petit.
