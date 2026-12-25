# 538 — Coupure pendant l'échange de Gallon (phase 428)

**Suite (phase 428b, choix de l'utilisateur) : option A faite, voir §6.** Les parties 1 à 5 décrivent l'étude, avant correction. Mesures : Flycast, image de la phase 422, serveur local arrêté net pendant l'échange de 99 Photon
Drops. Suite de [534](534-gallon-echange.md) §5.

## 1. Réponse

- **Une coupure seule ne fait rien perdre.** Le script tourne sur la console : il finit de retirer les pièces, donne le lot, et le
  jeu sauve le tout au moment de quitter.
- **La perte existe si le joueur appuie sur START tout de suite**, pendant que les pièces partent encore. Mesuré : 99 → 65 pièces,
  sauvées ainsi, sans lot.
- Une correction courte existe, **dans le fichier de quête du serveur seulement** : retirer les 99 pièces en une image (§4).

## 2. Mesures

| Cas | Pièces à la coupure | Ensuite | Après rechargement de la carte |
|---|---|---|---|
| Serveur arrêté, joueur qui attend | 59 | la boucle finit, un lot arrive (030E40) | 0 pièce, **lot présent** |
| Serveur arrêté, START martelé | 95 | arrêt à 65 ; retour au menu | **65 pièces, pas de lot** |

La carte mémoire n'a pas changé entre la coupure et START. Une console éteinte à ce moment devrait donc retrouver la sauvegarde
d'avant : les 99 pièces, sans lot. C'est déduit, pas essayé.

## 3. Pourquoi

- Retirer (6x29) et créer (6x2B) agissent d'abord sur la console, puis préviennent le serveur. Le serveur n'a rien à accorder.
- La boucle retire une pièce par image, avec une pause (`sync`) à chaque tour ([517](517-boutique-gallon.md) §2). Le lot vient après.
  La fenêtre dure donc une centaine d'images.
- À la coupure, « The line was disconnected. PRESS START BUTTON. » s'affiche par-dessus la scène, qui continue. START ferme la
  partie, range le sac tel qu'il est dans la fiche, et sauve.

Les autres services sont mieux placés, lu dans le script : l'arme améliorée est retirée et rendue dans la même image, et le paiement
(jusqu'à 59 pièces) part en une image. Le paiement vient après l'amélioration : une sortie entre les deux ferait gagner le joueur.

## 4. Options

| Option | Effet | Coût |
|---|---|---|
| **A. Ôter la pause de la boucle** (conseillée) | les 99 pièces partent en une image ; la fenêtre tombe à une ou deux images | une ligne dans `tools/dc/quest417.py`, quête 9204 à refaire et à reposer sur le serveur ; pas d'image neuve |
| B. Donner le lot d'abord, retirer ensuite | jamais de perte ; mais START au bon moment garde le lot **et** des pièces | même coût que A, et une triche facile |
| C. Un seul message pour toute la pile (6x29 porte un nombre) | retrait en une fois, un message au lieu de 99 | retouche d'un opcode de l'extension : image neuve |
| D. Le serveur rend les pièces à la reconnexion | couvre aussi les cas rares | gros : newserv ne garde pas le sac d'un joueur DC, il faudrait un registre et une règle contre la triche |
| E. Ne rien changer | perte seulement si START est pressé dans la seconde qui suit | rien |

**A d'abord.** À vérifier si elle est choisie : 99 retraits font 1 188 octets dans la même image. Le paiement en envoie déjà jusqu'à
708 de la même façon. La boucle du GC, sans fin, avait produit un paquet de 9 910 octets et une déconnexion : il faut mesurer que
1 188 passe. Sinon, deux images de 50 pièces, ou l'option C.

## 5. Pas vérifié

- Console, et vraie coupure de modem : le jeu met peut-être plus de temps à voir la ligne tomber. La fenêtre serait alors plus courte
  encore, car START ne ferme la partie qu'après le message.
- Console éteinte pendant la boucle. Aucune option n'a été essayée.

## 6. Correction (phase 428b, 2026-12-25)

L'utilisateur a choisi l'option A. `tools/dc/quest417.py` n'écrit plus le `sync` de la boucle : les 99 retraits et le lot partent dans
la même image. Seule la quête servie 9204 change ; elle est à refaire et à reposer sur le serveur, hors du dépôt. Pas d'image neuve.

| Essai (Flycast, serveur local, image de la 429) | Résultat |
|---|---|
| Trois échanges normaux | 99 → 0 et un lot, sans valeur intermédiaire ; 99 retraits et une création au serveur, aucune erreur |
| Serveur arrêté et START répété, treize instants avant, pendant et après le retrait | relecture de la carte : 99 pièces sans lot (3 fois) ou 0 pièce avec le lot (10 fois) ; jamais entre les deux |

Les 99 messages dans la même image passent. L'instant exact entre le retrait et le lot n'est pas visé à l'image près : la preuve est
le script, qui n'a plus de pause entre les deux.

Vu en passant : un lot empilable était créé avec la quantité 0. Corrigé au §7.

Pas vérifié : console et vrai modem.

## 7. Quantité du lot (phase 428c, 2026-12-25)

Le script GC laisse à 0 l'octet de quantité, et `item_create2` du DC le garde. Un Monofluid reçu seul valait « x0 », jusque dans la
sauvegarde. `quest417.py` pose maintenant la quantité avec chaque lot fixe : 1 s'il s'empile, 0 sinon. La quête change seule : ni
extension, ni image. Trois lots de l'échange sont concernés (Monomate, Monofluid et un troisième outil) ; les quinze autres gardent 0.

| Essai (Flycast, serveur local, image de la 429) | Sac à la fin | Carte relue, console rallumée |
|---|---|---|
| Ancienne quête, Monofluid seul | quantité 0 | quantité 0 |
| Quête corrigée, Monofluid seul | quantité 1 | quantité 1 |
| Quête corrigée, Monomate, pile de 5 | 6 | 6 |

Le lot est tiré au sort : `boutique417.py` tient le rang voulu (étape `t1:3:1`), le reste se joue à la manette. `--relire` relit la carte.

**Autres quêtes, pas touchées** : les scripts GC de q137 (Monomate, Monofluid) et de q231 (trois lots 0305, un 030002) créent aussi des
lots empilables avec 0. Au serveur, q137 a une version DC ; q231 n'en a pas. Ni jouées, ni corrigées. Recherche limitée aux 63 scripts
GC que notre lecteur sait lire.

Pas vérifié : console, les deux autres lots empilables reçus seuls.
