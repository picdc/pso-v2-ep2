# 387 — Essais : objets portés et butin tiré par newserv (phase 268)

_2026-12-22. Spec : `specs/268-essais-butin-serveur/`. Essai : `tests/jeu/butin_serveur.py`._

## 1. Banc

- Image : `zone249.py build … --equilibrage gc` (master 4916acb), `../scratch/p263/gdi/disc.gdi/disc.gdi`.
- newserv : `../scratch/p263/build-newserv` (commits locaux `d4703b64`, `b623fd8d`, `645f6510`), lancé par l'essai dans le
  même espace réseau vide que Flycast (`unshare -rn`), console inventée (`base-essai`). Dossier de lancement à part :
  `../scratch/p263/ns` (tables de l'image par liens, doc 383 §2). Le dépôt newserv n'est pas touché.
- Témoin : le binaire d'avant (`../scratch/p181/build-newserv`), mêmes données (`../scratch/p263/ns-avant`).
- Sous-commandes : envoyées par le jeu lui-même, `send_subcommand` (8C036BEC) appelé par `Appel.s` ; le jeu les traite
  aussi chez lui. Objets créés par `player_create_inventory_item` (8C023BB4, 6x2B) : le serveur les a dans sa copie.
  Achat : `item_buy_with_new_id` (8C074044). Demandes de butin : `send_to_leader_or_dispatch_offline` (8C036CA8),
  le chemin de `enemy_request_item_drop` et `box_request_item_drop` (0x62 au chef).

## 2. Partie V2.5 Ep1 (mode CLIENT)

| Cas | Objet | newserv 263 | Témoin (avant 263) |
|---|---|---|---|
| 6x27 Grinder, arme équipée | rang S `008A00` | connecté ; arme +1 dans la copie serveur (ItemPMT V2.5) | « Error processing client command: vector::_M_range_check » (groupe 0x8A = 138) : déconnecté |
| 6x27 outil porté | Easter Egg `030E2B` | connecté ; « has no known effect … leaving it to the client » | « no combinations apply » : déconnecté |
| 6x28 nourrir | mag `023A` + Monomate | connecté ; erreur rattrapée : `mag_metadata_table` v2 n'a pas le mag 0x3A (58), copie serveur du mag inchangée | même erreur : déconnecté |
| 6x27 disque | Foie niveau 20 | connecté ; niveau pris tel quel | « technique level too high » : déconnecté |
| 6x5E achat | arme `008B00` | connecté ; prix 80 mesetas (ItemPMT V2.5) | « item sale divisor is zero » : déconnecté |

Le doc 381 §2.2 avait raison sur les cinq lignes (lues, non essayées). Témoin : le serveur ferme la connexion
(« Attempted to send command on closed channel ») ; la console ne le voit pas tout de suite.

Reste en gravité 3 : la copie serveur d'un mag porté n'évolue pas (table des mags v2 de newserv). Sans effet sur le
jeu : en V2, le client tient l'inventaire.

## 3. Partie « Ver.2 Episode 2 » (V25_EP2_SOLO)

| Étape | Vu |
|---|---|
| Création | « Episode 2 game … client drops (server drops allowed) » |
| `$itemnotifs rare`, 6x5F d'un rang S porté (ennemi inconnu, mode CLIENT) | objet posé côté serveur ; « Rare item dropped: !ID:008A0000 » envoyé ; connecté |
| Temple Alpha, mode CLIENT, caisse 6 | le jeu tire (37 mesetas), 6x5F reçu par le serveur ; la demande est notée « déjà tirée » |
| `$dropmode shared` | accepté |
| Temple Alpha, Merillia (rt 0x34), index 0x10 | « Episode 2 drop check … type MERILLIA, area 13 » ; pas d'objet (taux) |
| même demande | « Drop check has already occurred » |
| caisse 5 | table 0 (Temple Alpha) : 58 mesetas, envoyés au client |
| arène de Barba Ray (étage 0xE), rt 0x49 | type BARBA_RAY_JOINT, zone 0x20 ; un essai : Moon Atomizer ; un autre : rien (classe 255 des boss Ep2, doc 320 §5) |

En mode serveur, le jeu de l'hôte ne tire plus : sa demande part au chef par le serveur (0x62), qui ne la relaie pas.
Aucun objet en double. Premier essai faux : `send_subcommand` (0x60) traite aussi la demande chez soi, et l'hôte tirait
en plus ; corrigé dans l'essai.

## 4. Commandes

```
PSO_NEWSERV=../scratch/p263/ns python3 tests/jeu/butin_serveur.py ../scratch/p263/gdi/disc.gdi/disc.gdi p268-ep1 ep1 --ecran 151
PSO_NEWSERV=../scratch/p263/ns python3 tests/jeu/butin_serveur.py ../scratch/p263/gdi/disc.gdi/disc.gdi p268-ep2 ep2 --ecran 152 --coeurs 6-7
PSO_NEWSERV=../scratch/p263/ns-avant python3 tests/jeu/butin_serveur.py … ep1 --seul achat --ecran 153     (témoin)
```

Résultats et photos : `../scratch/p160/flycast/parties/p268-*`.

## 5. Non vu

- Objets portés au sol chez le client (photo à (0, 0), hors champ) : seul le journal du serveur le dit.
- Vrais combats : les demandes sont fabriquées (index, positions). Un vrai Merillia, un vrai Barba Ray tués en ligne :
  à faire en jouant (TODO-essais).
- Rare en quête en ligne en mode serveur (doc 386) ; caisses à contenu fixe de l'Ep2 (objet au hasard).
- Plusieurs joueurs : `V25_EP2_SOLO` est fermé aux autres ; partie V2.5 Ep1 à deux non essayée.
