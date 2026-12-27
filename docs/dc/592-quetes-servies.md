# 592 — Les quêtes traduites servies par newserv à la V2.5 (phase 452)

_2026-12-27. Lot 2 du doc [590](590-quetes-gc-en-ligne-etude.md). Outil : `tools/dc/quest452.py`, tests `tests/test_quest452.py` (données inventées).
**Aucun changement du jeu ni du serveur. Aucun fichier de quête dans un dépôt.**_

## 1. Résultat

**24 quêtes servies, 24 relues sans erreur** par notre relecture et par newserv. Index du serveur d'essai sans « Failed to index ».

| Dossier (catégorie) | Quêtes | Numéros servis |
|---|---|---|
| `events` (Events) | q201, q216, q239 (image) ; q124 (traduite ici) | 9201, 9216, 9239, 9124 |
| `vr` (Virtual Reality) | q222, q494 (image) | 9222, 9494 |
| `government-console-ep2` (The Military's Hero) | q421 à q438 (image) | 9421 à 9438 |

- Image servie : celle de la phase 372 (`scratch/p372b/gdi`, piste 3 sha1 `0cad07ba…`). Depuis, master n'a changé aucun outil de l'image
  (phases 373 et 450 : bancs et étude seulement).
- Tailles : de 13 360 (q9422) à 154 176 octets (q9222) pour le script ; de 2 336 (q9124) à 167 932 octets (q9494) pour les placements.

## 2. Chaîne

`quest416.served` traduisait une quête de la Tour avec la chaîne de q494. `quest452` prend une autre voie pour les 23 quêtes de l'image :

- **Octets lus dans l'image construite** (`/PSO/QUEST/<NOM>_E.BIN`, `/PSO/EP2/<NOM>_J.DAT`). Le contrôle de la construction les a déjà
  relus égaux à la traduction (`QUEST_CHECK` de zone249, quest320, quest323, zone219 : « contrôle : OK » au journal de la phase 372).
  Le serveur et le disque ont donc **la même quête, à l'octet**. Pas de second chemin de traduction à tenir à jour.
- Anglais seul : l'image écrit l'anglais dans ses cinq fichiers de langue ; newserv se replie sur l'anglais.
- **q124** « St. Valentine's Day » (épisode 1) : script traduit par `quest216` depuis chacune de ses langues GC (anglais, japonais),
  placements du GC décomprimés et pris à l'octet (comme `quest341`). Classes contrôlées contre les tables de création du DC, par la zone
  de chaque étage désigné : aucune absente. Un seul étage : la ville (étage 0).
- JSON : `ClientCustomizationOnly` (cachée aux disques d'origine), `Joinable` faux à cette phase (depuis la 378, vrai pour 14 quêtes, doc 584),
  `AvailableIf` du GC repris : q222 `V_NumPlayers == 1`, q124 `V_Event == 3 && V_NumPlayers == 1`. Le `Joinable` vrai des quêtes du Labo
  au GC n'est pas repris.
- Numéro 9000 + n, comme `quest416` : le numéro GC désigne déjà la version GC (doc 590 §4).

## 3. Relecture

Pour chaque fichier servi :

| Contrôle | Comment | Résultat |
|---|---|---|
| Script | `quest216.check` : opcodes de la table de l'image (et opcodes neufs des extensions), étiquettes sur des débuts d'instruction, sauts vers des étiquettes définies | 24 sur 24 |
| Données du script | sans la traduction, les blocs de données sont retrouvés : un bloc d'étiquette à étiquette qui ne se lit pas seul comme du code est une donnée | 24 sur 24 |
| Étages | étages du .dat ⊆ étages désignés par `map_designate_ex` (F80D), plus l'étage 0 | 24 sur 24 |
| Langue | octet de langue du .bind = lettre du fichier | 24 sur 24 |
| newserv | `disassemble-quest-script --dc-v2 --decompressed` relit chaque .bind | 24 sur 24 |
| Index | serveur d'essai démarré : aucune ligne « Failed to index » | oui |

Étiquette 250 (récompense au guichet, doc 540) : définie dans 12 quêtes (q201, q216, q239, q222, q494, q124, q423 à q425, q428, q436, q437) ;
absente des 12 autres quêtes du Labo, qui finissent autrement (drapeau de fin, PNJ). Voir le banc, doc 593.

## 4. Commandes

```sh
python3 -I tools/dc/quest452.py --gdi IMAGE/disc.gdi --quests NEWSERV/system/quests \
    --out SERVEUR_ESSAI/newserv/system/quests --newserv NEWSERV_BINAIRE [--seulement 421,494]
```

- `--quests` : les sources GC de newserv, lues seulement. `--out` : le `system/quests` d'un serveur d'essai, refusé dans ce dépôt,
  dans pso-v2-decomp et dans tout dossier suivi par git. Un lien symbolique à la place d'un fichier servi est remplacé, sa cible intacte.
- Serveur d'essai de cette phase : `scratch/p451/ns` (liens vers `scratch/p451/newserv/system`, tables et cartes exportées de l'image).

## 5. Limites

- Une image plus ancienne que celle servie peut manquer d'un opcode neuf de ces quêtes (doc 590 §6, « Image ») : newserv ne distingue
  pas les images 0x2A. Servir seulement avec la dernière image publiée.
- Parties à plusieurs : q222 et q124 restent réservées à un joueur (règle du GC).
- Quêtes du Labo en partie de l'épisode 1 : le filtre d'épisode (lot 4) n'est pas fait ; elles y sont offertes.
