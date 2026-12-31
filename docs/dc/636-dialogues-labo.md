# 636 — Labo : les PNJ parlent (phase 490)

## 1. Dialogues : la cause et le correctif

La phase 194 mettait à 0 le mode de dialogue et l'étiquette des 19 PNJ du Labo, car le script chargé restait celui de la ville de l'épisode 1.
Au GC, 12 PNJ parlent (modes 1050 à 1061) ; les 7 autres sont les silhouettes des comptoirs.

- **Script** : `map_labo_off_<langue>.bin` du GC, traduit par `quest216.translate`, sans rien remplacer (17 opcodes, tous connus du DC). Cinq fichiers
  `/PSO/MAP_LABO_OFF_<L>.BIN` (j, e, g, f, s). Au GC, les versions en ligne et Ultimate sont les mêmes fichiers.
- **Chargement** : le mot 8C173790 de `quest_data_create_for_area` mène à `ext490_zone_script` (`ext/zone194/zone194.cpp`). Si la ville est le Labo,
  il charge notre script à la place de celui de la ville. Même chemin hors ligne et en ligne.
- **PNJ** : les 12 gardent le mode et l'étiquette du GC.
- **Elly** (0xF8, salle 42) : au GC, un déclencheur de script la crée si le drapeau 0x4F (Gol Dragon) est posé. Nous n'avons pas ce déclencheur.
  Elle est donc placée d'office, et visible si le registre 9 du script vaut plus que 0 ; `ext490_zone_script` le règle à l'entrée au Labo.

## 2. Drapeaux de scénario

Le script pose 0x49, 0x4A, 0x4D, 0x50, 0x53, 0x5B à 0x63, 0x1AD, 0x1B7, 0x1D1, 0x1D5 et 0x1D6. **Pas de conflit** :

- la progression (195) lit déjà « 0x4C ou 0x4D », « 0x4F ou 0x50 » : elle prévoyait ces comptes rendus (doc 315a) ;
- les drapeaux de quête (483) sont 0x1F5 à 0x20F, et 0x213 et plus ;
- parmi les 160 quêtes servies, q9421 à q9438 partagent ces numéros, comme au GC ; q9235 et q9236 écrivent 0x4F, q9222 écrit 0x52.

## 3. Écart gardé

Au GC, la porte 0x56 du téléporteur « CTRL CENTER » s'ouvre après le dialogue d'Elly (0x50). Nous n'avons pas porté ces portes (doc 314) : le passage
reste ouvert.

## 4. L'écran « SELECT EPISODE » après ONLINE MODE : pas reproduit

**Rapporté** (console, i6) : après ONLINE MODE, un écran d'épisode ; « 1 » mène à la connexion, « 2 » au Labo hors ligne.

**Lu dans i6** :

- trois mots mènent à cet écran : OFFLINE MODE (8C0EC228), B depuis la difficulté (8C0ED544) et la séquence 12 (8C1CC148). Aucun appel à la séquence 12
  n'a été trouvé. Le seul début trouvé est donc OFFLINE MODE ;
- notre écran envoie les deux épisodes au même endroit : la difficulté, puis la séquence choisie avant. Il ne peut pas, seul, connecter pour
  « 1 » et rester hors ligne pour « 2 ».

**Essayé** (Flycast, i6) : six parcours au hasard des menus, 700 appuis au plus chacun ; un a été coupé avant son résultat. Dans les cinq autres,
l'écran est venu 10 fois, toujours depuis OFFLINE MODE. ONLINE MODE suivi de A répétés, de B, ou de « Yes » : jamais.
Non essayé : un vrai modem, les réglages FAI et la carte mémoire de l'utilisateur.

Suite : [641](641-connexion-image-commune.md) §2. Rien n'est corrigé : la cause n'est pas connue. Il faut le détail des écrans vus, dans l'ordre (photos ou vidéo).

## 5. Contrôles

Image i7 : track03 `d817d12b08571b00adaa11b7a071c55a7e147c83`, 0 matériau mal aligné sur 75 854. Extension : 456 704 octets (i6 : 456 512, +192). Suite complète : 1 555 tests, 0 échec, 18 sautés.

| Essai, Flycast strict | Résultat |
|---|---|
| Hors ligne, drapeaux vides | 11 PNJ présents, 10 dialogues finis ; le promeneur 1058 pas atteint ; Elly absente |
| Hors ligne, après Gol Dragon (0x4C et 0x4F posés) | Elly présente, dialogue fini ; le Chef pose 0x5C |
| En ligne, une console | 9 dialogues finis, dont 1058 ; le Chef ouvert mais pas fini par le banc ; un promeneur (1057) pas atteint |
| Tas à l'entrée du Labo | 1 416 352 octets au plus bas (i6 : 1 425 216), 0 refus |
| Comptoirs | outils : s'ouvre ; les autres pas atteints par le banc ; leur code et leurs objets ne changent pas |

0 faute partout. Le serveur n'est pas touché. Les drapeaux 0x4D, 0x50 et 0x53 n'ont pas été vus posés en jeu : ils sont lus dans le script.
Pas encore essayé : la vraie console, deux joueurs parlant au même PNJ.
