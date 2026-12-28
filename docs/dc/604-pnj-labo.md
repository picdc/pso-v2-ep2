# 604 — PNJ du Labo de remplacement (phase 457)

_2026-12-27. Suite du doc [596](596-quetes-d.md) §4, approuvée par l'utilisateur. Outil : `quest452.py` (`NPCS_457`, `LOT6`).
Tests : `test_quest457.py`. **Aucun changement du jeu ni du serveur** : une table d'outil, comme Paganini (quest416)._

## 1. Résultat

| Quête | Servie | Banc à un joueur | Creux du tas |
|---|---|---|---|
| q000 « Tower Mop Up » | q9000, catégorie « Extermination » (Download n'est pas au menu en ligne) | réussie (Tour, étage 17) | 1 102 144 |
| q502 « Maximum Attack E: Gal Da Val » | q9502, « Virtual Reality » | réussie, récompense, 4 étages | 301 024 |
| q210 (événement japonais) | q9210, « Events », japonais seul | menu, prise, mémoire bons ; **fin non prouvée** (§3) | 1 274 656 |

0 refus de syMalloc, 0 « Ignored error ». Rien à deux : partie de l'épisode 1 à deux étudiée à la phase 464 ; q000, q210, q502 sont de
l'épisode 2 mais n'ont pas été jouées à deux non plus.

Les 33 quêtes déjà servies restent identiques à l'octet, scripts et `.dat`. Seul change le JSON de q295 (§2).

## 2. Changements

- `NPCS_457` (type GC, salle) → type DC, ajoutés à `zone216.NPC_TYPES` sans écraser une entrée connue (`configure_npcs`, après la
  configuration de l'image) :

  | PNJ GC | Remplaçant | Pourquoi ce type |
  |---|---|---|
  | 0x25 salle 30 | 0x25 TObjNpcARM00 | présent au DC (déjà gardé par quest323 en salle 42) |
  | 0xF5 salle 30 (Paganini) | 0x0D vieil homme | comme quest416 en salle 70 |
  | 0x19 salle 70 | 0x19 soldat | présent au DC |
  | 0xF6 salle 42 | 0x19 soldat | modèle du GC seul |
  | 0xF7 salle 42 (Nol) | 0x01 | comme quest323 en salle 10 |
  | 0xF8 salle 10 (Elly) | 0x07 | comme zone216 |

- `LOT6` : q000, q210, q502 servies par la chaîne de l'image (`SOURCE_GC2`).
- **Épisode du Labo seul** : une quête qui ne désigne que le Labo (zone 0, variante 1) est de l'épisode 2. Avant, q295 (phase 456) était
  servie en `V25Episode` 1 et jouée dans une partie de l'épisode 1. Son script et son `.dat` ne changent pas ; elle repasse le banc dans
  une partie de l'épisode 2 (creux 1 274 656).

## 3. q210 : fin non prouvée

Le Labo de q210 n'a pas de guichet : trois PNJ en salle 70 (0x20 talk 110, deux soldats). Le cadeau vient du PNJ 0x20 (au DC
TObjNpcSecretaryBase), par `item_create2`, sans mésètas ni drapeau. Le banc mesure les mésètas, les drapeaux et la sortie de quête :
aucun ne bouge. Un essai de fin au PNJ (téléportation devant lui, A) n'a rien montré de lisible (caméra dans le mur). À voir à la console.

## 4. Les autres : où elles s'arrêtent (pas de règles d'objets ici)

| Quête | Après les PNJ | Arrêt |
|---|---|---|
| q501 | 0xF6 → 0x19 | étage 1 (Temple, variante 23) : téléporteur de boss (0x19) sans arène d'arrivée (`zone190.BOSS_AFTER`) |
| q233 | 0xF7 → 0x01 | étage 6 : objets 0x12 et 0x211 sans règle |
| q234 | 0xF7 → 0x01 | étage 5 : objets 0x12 et 0x83 sans règle |
| q504 | 0xF8 → 0x07 | PNJ 0x26 salle 30, sans équivalent |
