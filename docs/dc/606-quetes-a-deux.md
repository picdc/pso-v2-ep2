# 606 — Quêtes servies à deux (phase 458)

_2026-12-27. Suite du lot 5 (doc [590](590-quetes-gc-en-ligne-etude.md)), après la phase 464 (doc [605](605-partie-ep1-refusee.md)).
Outils : `quest452.py` (`SOLO`), `tests/jeu/quete453.py`. Tests : `test_quest458.py`. **Aucun changement du jeu.**_

## 1. Serveur d'essai

- newserv local : branche `phase458-reunion` = `phase454-episode` + `phase464-ep1-mark` (avance rapide). Rien de poussé,
  `feature/dc-v25` intacte.
- Image : celle de la phase 379 (dernière image commune), copiée et figée pour les bancs.
- 36 quêtes servies par `quest452.py` de master, 0 en erreur ; 14 joignables (phase 378).
- `newserv_export.py --verifier` : cartes identiques à l'image. `--verifier-tables` : `ItemRT-dc-v25.afs` différait ;
  tables réexportées, puis identiques.

## 2. Résultats à deux

| Quête | Résultat à deux | Creux du tas | Plus grand bloc |
|---|---|---|---|
| q125 | réussie (A sort de la quête au guichet) | 327 776 | 327 776 |
| q147 | réussie, récompense | 354 688 | 354 688 |
| q237 | réussie, récompense | 274 304 | 274 304 |
| q000 | réussie (A sort au guichet) | 1 100 096 | 1 100 096 |
| q502 | réussie, récompense | 298 976 | 298 976 |
| q219 | réussie (quête sans fin au guichet, comme seul) ; aucun drapeau posé | 967 744 | 967 712 |
| q141 | script bon jusqu'au bout ; **fin non atteinte** (§4) | 605 792 | 605 792 |
| q073, q082, q295 | **pour un joueur seul** (§3) | — | — |

0 refus de syMalloc, 0 « Ignored error » sur toutes les consoles.

## 3. Quêtes pour un joueur seul

- q073 : le GC la sert déjà seule (`AvailableIf : V_NumPlayers == 1`). Le banc levait les conditions : à deux, le script crée
  un PNJ dans la place 1 ; newserv refuse le 6x69 de B (« cannot create NPC in existing player slot ») et le déconnecte.
- q082 : même chose (partenaire Alicia, `npc_crp`, place 1). Le GC ne la limite pas : servie au GC sous « Download », hors
  menu en ligne.
- q295 : le script le dit (« un joueur seulement ») et sort dès l'étage 0 quand il y a deux joueurs ou plus.

`quest452.py` : `SOLO = {82, 295}` ajoute `V_NumPlayers == 1` à l'`AvailableIf` servi. Vérifié à deux, conditions gardées :
q9082 et q9295 manquent au menu.

## 4. q141 : guichet muet

Après le rapport du Principal, le script pose lui-même r255 = 1 (r120 = 15). Le banc n'a plus besoin de le forcer
(`--r255-script`).

- Le guichetier (PNJ 0x1D, salle 0xA) a, dans cette quête, l'étiquette 115 et le mode 115 (dans les autres quêtes : mode 1011,
  guichet ordinaire). Le jeu lance alors l'étiquette 115 du script par `TObjNpcBase_update_talk`.
- En imitant `TObjNpcBase_on_player_action` (phase 3, joueur visé), le guichetier dit « Great job. You will be teleported to
  the lobby now. » : script et conversion sont bons.
- Bouton A devant le comptoir, à 14, 22, 32 ou 45 : le PNJ n'est jamais visé. La parole par le comptoir ne vient pas.
  Le banc ne sait pas encore dire si un joueur peut l'atteindre.
- Après le texte, `qexit` est traduit en `77 p_return_guild`. Il fait une téléportation, mais la quête continue (en quête = 1) :
  en ligne, il ne ramène pas au salon.

**Il reste deux causes, sans correctif.**
1. Atteindre le PNJ de l'étiquette 115 derrière le comptoir : soit le placement du banc, soit la portée du jeu. Prochain essai : approche par
   le côté du comptoir.
2. Finir une quête en ligne depuis le script : la Ver.2 n'a pas d'opcode pour cela. Les pistes touchent le jeu (opcode
   d'extension qui appelle la sortie du guichet) et seront chiffrées avant tout travail.

## 5. q219 et le drapeau 0x213

C'était le banc. B n'avait pas les conditions levées : à deux, Gallon's Shop était refusée (« This quest has not been unlocked for all
players »). A reprenait alors le menu et prenait la première quête de la première catégorie, 5-1 (q9421). Le 0x213 était donc
le drapeau de fin de 5-1, posé par son script.

Le banc lève maintenant les conditions de tous les comptes. Il s'arrête aussi si la quête envoyée n'est pas celle demandée. Rejouée,
q219 ne pose aucun drapeau. La même erreur faussait les essais à deux de q073 en 456 (« 1-1:Planet Ragol » prise).

## 6. Coût

Jeu : rien. newserv : seulement la fusion de la 464. Outil : `SOLO` et 3 lignes de JSON. Banc : options `--r255-script` et
`--conditions`, ainsi que la vérification de la quête envoyée.
