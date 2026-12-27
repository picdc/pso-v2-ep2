# 575 — Barba Ray : les écrevisses d'une console en retard (phase 443)

2026-12-27. Suite du doc [564](564-barba-ray-a-deux.md). Code : `ext/enemy173/barba.cpp`. Extension résidente : 0 octet, il reste 25 280 octets.
Module de zone du Barba Ray (`ZONE173_CODE.BIN`, chargé avec l'arène) : +96 octets. Serveur et cartes inchangés.

## 1. Le défaut

- Barba Ray lance neuf écrevisses au plus par vague, une toutes les six images.
- Dès la dernière sortie, la console qui mène passe à l'action suivante et l'envoie.
- Si l'autre a quelques images de retard, elle change d'action avant d'avoir sorti les siennes. Le premier joueur voit alors une écrevisse que le
  second n'a pas.
- Trouvé en Ultimate : 2 vagues sur 12 dans l'essai « ensemble ». La cause ne dépend pas de la difficulté.

## 2. La correction

À l'arrivée de l'action suivante, la console en retard sort d'abord les écrevisses qui lui restent, puis change d'action. Trois lignes dans
`net_receive`.

## 3. Vérifié

| Essai à deux | Retard forcé chez B | Vagues | Écrevisses chez A | chez B |
|---|---:|---:|---:|---:|
| Ancienne image, Ultimate | non | 12 | 110 | 108 |
| Ancienne image, Ultimate | 20 pas | 12 | 110 | **63** |
| Nouvelle image, Ultimate | 20 pas | 12 | 110 | 110 |
| Nouvelle image, Ultimate | non | 21 | 187 | 187 |
| Nouvelle image, Hard | 20 pas | 22 | 172 | 172 |
| Nouvelle image, Hard | non | 19 | 144 | 144 |

- Boss vaincu dans chaque essai, 0 erreur au serveur.
- Essai sous qemu : cas 51, une console en retard de 0 à 8 écrevisses. L'ancien code y échoue, avec et sans les tables du GC.
- Banc : `tests/jeu/ecrevisses443.py`. Il compare vague par vague les écrevisses nées sur chaque console.
- Suite complète : 1 348 tests, 0 échec, 17 sautés.

Pas vérifié : trois et quatre joueurs, une vraie console.
