# 513 — Gallon's Shop (quête GC 204) : étude, aucun code

_2026-12-23. Demande de l'utilisateur, relayée par la coordination. Source : script anglais de newserv, copie locale, désassemblé hors dépôt.
Photons en pile : [404](404-photons-pile.md). Spéciaux de rang S : [399](399-armes-rang-s-speciaux.md)._

## 1. Ce que fait la quête

Un seul étage (0, le Labo, carte GC 0x12), aucun ennemi. Script de 27 000 octets, 12,7 Ko compressé ; 88 objets et 25 PNJ de 19 types.

| Service | Contenu |
|---|---|
| Boutique | emballer un objet (ruban de couleur), acheter un CD, payer en mesetas ou en points |
| Deux mini-jeux | appuyer vite, arrêter un chrono ; ils donnent des points |
| Cartes de guilde | bonus de points selon leur nombre |
| Père de la vendeuse | échange des Photon Drops, arme ES, attributs d'arme |

## 2. Les trois services aux photons

**Échange** : il prend **tous** les Photon Drops contre un objet tiré au sort, avec quelques refus permis. La liste dépend du nombre donné.
Chaque seuil baisse de 0 à 4, au hasard.

| Photon Drops | Lots | Ajoutés à ce palier |
|---|---|---|
| moins de 20 | 5 | Monomate, Monofluid, AddSlot, RECOVERY BARRIER, ASSIST BARRIER |
| 20 et plus | 12 | NEI'S CLAW, Parasitic cell, Berill Photon, Magic Water, RED, BLUE et YELLOW BARRIER |
| 50 et plus | 15 | Heart Key, Blue-black stone, Photon Booster |
| 99 | 16 | Photon Sphere |

**Modify ES Weapon** : pose un spécial sur une arme de rang S. Rang A 50 photons, B 40, C 30. Le grind n'est pas touché par le script.
**Enhance weapon's Photon** : +5 % à un attribut pour 20 Photon Drops, +30 % pour une Photon Sphere. Plafond 100 % ; pas d'arme de rang S.
**Photon Crystal** : aucun usage dans cette quête.

Au GC, les deux derniers services s'ouvrent après les histoires de Paganini, dans The East Tower et The West Tower (compteur 2, bits 0x20 et 0x40).

## 3. Le vrai problème : la pile

Chez nous, un Photon Drop prend une case. Le sac en a 30. Conséquences, sans rien changer aux prix :

| Service | Possible ? |
|---|---|
| Échange, paliers 1 et 2 | oui |
| Échange, paliers 50 et 99 | non |
| +5 % (20 photons) | oui |
| Rang C (30 photons, plus l'arme) | non, il faut 31 cases |
| Rangs B et A | non |
| +30 % | non : la Photon Sphere ne vient que du palier 99 |

Trois voies :

1. **Prix réduits.** Diviser les nombres, par exemple par 5 : 10, 8 et 6 photons pour les rangs, 4 pour +5 %, paliers 4, 10 et 20.
   Aucun risque pour les sauvegardes ni en ligne. Ce n'est plus l'équilibrage du GC.
2. **Compter la banque aussi** (200 places dans notre image). Prix du GC gardés. Il faut compter et retirer dans la banque depuis une quête ;
   pas étudié, en ligne surtout.
3. **Pile de 99**, comme le GC. Doc 404 : nouveau groupe d'objet, conversion des sauvegardes, chaque « 10 » en dur à détourner, désaccord en
   ligne avec un Ver.2 d'origine. Le plus cher et le plus risqué.

## 4. Porter le script

Notre traducteur (`quest216.py`) s'arrête au premier passage : position de départ dans un registre inconnu. À ajouter :

| Manque | Emplois | Ver.2 |
|---|---:|---|
| F92A choisir un objet du sac, F92C son id | 4, 4 | absent. La fenêtre du tekker (`TShopJudgmentItemWindow`) ou celle de vente peut servir de modèle |
| F93A lire l'objet, F939 l'effacer par id | 4, 2 | absents ; petits |
| F944, F93B emballer | 2, 2 | absents. L'objet emballé du GC : pas cherché au Ver.2 |
| F91E nombre de cartes de guilde | 1 | absent |
| F87B prendre des mesetas | 4 | existe |
| F925, F926 compteurs de quête | 23, 15 | absents : points, records et déblocages perdus à la sortie |
| F8DE boutons, pour les mini-jeux | 2 | remplacé par 0 aujourd'hui : les mini-jeux ne marcheraient pas |

- PNJ : 11 des 19 types sont entre 0xF0 et 0xFF, comme ceux qu'on remplace déjà au Labo. 0xD0 à 0xD3 : pas cherchés.
- La carte 0x12 est le Labo, déjà porté (variante 1 de la ville).

## 5. Place

- Disque : 88 139 secteurs libres. Aucun souci.
- Extension : 33 088 octets libres. J'estime le code neuf à 4 à 8 Ko, surtout la fenêtre de choix. Estimation, pas une mesure.

## 6. Proposition

Ne pas porter toute la quête d'un coup. Ordre conseillé :

1. **Le comptoir de Gallon seul** : échange, rangs ES, attributs. C'est la partie utile, et la seule qui donne un emploi aux Photon Drops.
   Prix : voie 1, ou voie 2 si l'étude de la banque est bonne.
2. Plus tard, si voulu : boutique et emballage.
3. Laisser de côté : mini-jeux, points et records, qui demandent des compteurs sauvegardés.

## 7. À décider

1. Quête entière ou comptoir seul ?
2. Prix réduits, banque comptée, ou pile de 99 ?
3. Services ES et attributs : ouverts d'emblée, ou après une condition ? Les deux quêtes de la Tour ne sont pas dans l'image.
4. Photon Sphere : seulement au dernier palier, comme au GC ?

## 8. Pas vérifié

- `item_create2` du Ver.2 garde-t-il le spécial d'une arme de rang S, avec son mot de contrôle (doc 399) et son nom gravé ?
- En ligne : ce que newserv accepte d'une quête Ver.2 qui efface et crée une arme.
- Rien n'a été essayé en jeu.

## 9. Complément : en ligne, pile de 99 (phase 414)

**Décisions de l'utilisateur** : quêtes servies par newserv, pas de version hors ligne ; pile de 99 comme au GC ; conditions du GC gardées ;
Photon Sphere au dernier palier seulement. Le §6 (comptoir seul, prix réduits) ne vaut donc plus.

Essais de ce paragraphe : outils et copies hors dépôt (`../scratch/p414/`). Rien n'a été joué.

### 9.1 Les trois quêtes

| Quête | Fichier newserv | Numéro interne | Étages GC |
|---|---|---|---|
| Gallon's Shop | `shops/q204` | 459 | Labo |
| The East Tower | `tower/q223` | 479 | Labo, 5 (Jungle, carte 0x17), 17 (Tour) |
| The West Tower | `tower/q224` | 480 | Labo, 10 (Fonds marins haut, variante **2**), 17 (Tour) |

En ligne seulement au GC : la liste des quêtes hors ligne du disque (`QtOffTitleList_e.rel`) ne nomme aucune des trois.
newserv ne les a qu'en GC, Xbox et BB.

**Correction** : q216, q239, q494 et q222 ne sont pas servies par newserv. Elles sont dans le menu hors ligne de l'image.

### 9.2 Traduction

| | q223 | q224 | q204 |
|---|---|---|---|
| Opcodes inconnus du traducteur | **aucun** | **aucun** | 8 (§4) |
| Script traduit | oui, 1222 instructions | oui, 1349, avec une carte de remplacement | non |
| Placements convertis | oui | oui, sur la mauvaise carte | pas essayé |
| PNJ sans équivalent | 0x31 (salles 10 et 70), 0xF5 (salle 70) | les mêmes | les mêmes types au moins |
| Autre manque | — | carte `map_seabed01_02`, pas portée | position dans un registre (r5) |

- `map_seabed01_02` diffère des variantes 0 et 1 (géométrie, collisions, décor). C'est une carte de plus dans la zone 0x12, comme les
  cartes `_02` du Temple et du Vaisseau (phase 233). Travail de la session Lieux.
- q223 et q224 : `read_counter` et `write_counter` sont aujourd'hui remplacés par 0 et par rien. À remplacer par deux opcodes neufs.
- q204 vide le sac photon par photon (B6). Le B6 du Ver.2 enlève bien **une** unité d'une pile : 99 messages 6x29 au plus.
- q204 teste les groupes de rang S 0x70 à 0x88 et 0xA5 à 0xA9. Les cinq derniers sont 0x89 à 0x8D chez nous : bornes et cas à traduire.
- Les lots de q204 sont des codes GC posés un par un dans des registres : chacun est à passer en code DC, avec un contrôle.

### 9.3 Les compteurs

Au GC, les 16 compteurs sont dans la sauvegarde du personnage. Le format du Ver.2 ne les a pas, et newserv ne les fournit pas à un client DC.

**Proposition** : 0x40 octets dans la réserve de `PSO_V25__SYS` (0x148 octets libres, doc 411), et deux opcodes. Format et taille inchangés, rien
à faire côté serveur. Les réserves sont à zéro dans les sauvegardes actuelles : compteurs à 0, comme un personnage neuf.

### 9.4 Servir la quête à la V2.5

Essai : copie privée des données de newserv, binaire de la phase 263, `check-supermaps`, quatre quêtes traduites (216, 494, 223, 224).

- newserv les **accepte toutes** en version DC et lit leur carte. Pour q223, il reconnaît les monstres de l'épisode 2.
- Il les classe en épisode 1 (pas de `set_episode` au Ver.2). C'est aussi l'épisode d'une partie `V25_EP2_SOLO` : le filtre par épisode ne les cache pas.
- **Conflit** : mêmes numéro et dossier que la version GC → « different episode », et la version GC est écartée. Il faut un autre numéro.
- `ClientCustomizationOnly` cache la quête aux disques d'origine (doc 303 §6).
- Côté jeu, le début d'une quête en ligne passe déjà par `ext190_quest_begin` (mot 8C115A1C, doc 316).
- q223 et q224 : un seul joueur (`AvailableIf : V_NumPlayers == 1`), car les monstres de l'épisode 2 ne sont pas synchronisés (doc 22).
  newserv ne laisse pas rejoindre une partie dont la quête est en cours, sauf option contraire.

Pas vérifié : le comptoir de la guilde en ligne au Labo, le lancement, la mémoire libre en ligne, le retour au salon.

### 9.5 Pile de 99 : relevé

**Fait en phase 415 (doc [515](515-pile-99.md)), avec un dixième lieu qui manquait ici : 8C0E7714, une méthode virtuelle.**

Méthode : toutes les références de l'image aux six fonctions de pile et de place, puis lecture du C prouvé. Un site qui n'appelle aucune d'elles échappe à ce relevé.

| Lieu | Aujourd'hui | À faire |
|---|---|---|
| 8C074894 `item_code_is_stackable` | groupe < 9 sauf 2 | ajouter 0x10 ; toutes les autres fonctions de pile passent par elle |
| 8C022F5C place dans le sac | **10**, deux fois | 99 pour 0x10 |
| 8C02303C ramassage | **10** | idem |
| 8C0E78BC contrôle d'un objet | > **10** : objet marqué invalide | idem |
| 8C15BCB0 dépôt en banque | **10**, deux fois, dans `ext/banque297` | idem |
| 8C1CD090 outil empilable en banque | liste 0 à 8 sauf 2 | ajouter 0x10 |
| 8C19CB4C fenêtre de dépôt | la même liste, en dur | ajouter 0x10 |
| 8C158520 fiche d'un outil | groupe < 15, sinon la fiche « ???? » (rang 15) | lire un groupe 0x10 |
| 8C158E08 outil d'après son id | groupes 0 à 14 | chercher aussi 0x10 (butin) |

Sans changement : retrait, vente, lâcher, achat. Leurs fenêtres prennent la quantité de l'objet ou la place calculée. L'affichage de deux chiffres est à voir à l'écran.
Le codage réseau du Ver.2 (8C1C9980) garde le groupe 0x10 et la quantité, et newserv le décode de la même façon.

### 9.6 Conversion des sauvegardes

- 030E42, 43, 44 deviennent 031000, 01, 02. Quantité 1, puis regroupement en piles de 99 au plus. L'id d'objet du butin (0x2FF) peut rester.
- Moment : au chargement du personnage. Banque : dans `ext297_charger`, les deux moitiés déjà réunies. Sac : point d'accroche à choisir, avant
  la création des objets. Refaire la conversion ne change rien.
- Les codes 030E45 et suivants ne bougent pas : les rangs 0x42 à 0x44 du groupe 0x0E restent occupés, sinon 38 outils changeraient de code.
- **Sans retour** : une image plus ancienne ne connaîtra pas les photons convertis. Garder une copie de la carte mémoire avant le premier essai.

### 9.7 newserv et disque d'origine

**Corrigé en phase 415** : pas besoin d'un choix par client, le Ver.2 d'origine n'a aucun outil du groupe 0x10.

- Limites de pile : choisies par version à une trentaine d'endroits, 1 pour un groupe ≥ 9 en V2. Il faut une limite propre à la V2.5, choisie par client.
  Sans elle, une pile vaut un seul objet pour le serveur : la première unité retirée l'efface chez lui, les suivantes donnent une erreur.
- `139e963c` cherche le Photon Drop en 030E42 : à passer en 031000. Tables à exporter de nouveau, binaire à reconstruire.
- Équipes : la V2.5 et le Ver.2 d'origine sont déjà séparés (docs 303 et 478).
- Salon : un Ver.2 d'origine demande la fiche du groupe 0x10 et reçoit la fiche « ???? » (8C158520). Pas de lecture hors table à cet endroit.
  Lu dans le code, pas essayé.

### 9.8 Armes de rang S

`item_create2` du Ver.2 (8C16F4F8) copie les 12 octets sans contrôle de type. Le constructeur de l'objet refait le mot de contrôle avec l'octet 2 : le spécial est
donc gardé. Le nom gravé est dans les octets 6 à 11, copiés aussi. Lu dans le C prouvé ; à confirmer en jeu, avec une sauvegarde et un rechargement.
F862 n'est pas employé : pas de traduction de groupe en index.

### 9.9 Ordre proposé

1. **Pile de 99** : jeu, conversion, newserv. Utile seule, et la plus risquée : à essayer sur des copies de sauvegardes.
2. **Compteurs et q223** en ligne. Premier essai d'une quête servie à la V2.5.
3. **q224**, après la carte `map_seabed01_02` (session Lieux).
4. **q204** : fenêtre de choix d'un objet, huit opcodes, boutons des mini-jeux, lots.

Gallon's Shop peut sortir avant q224 : il manquerait alors seulement « Enhance weapon's Photon », qui demande les deux bits.
