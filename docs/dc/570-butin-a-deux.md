# 570 — Le butin de l'épisode 2 à deux en ligne (phase 438)

2026-12-26. Bancs : `tests/jeu/butin438.py`, `tests/jeu/magasin438.py`. Aucun changement du client, du serveur ni des cartes dans cette phase.

> **Corrigé le 2026-12-27 (phase 445, doc [579](579-butin-serveur-fonds-marins.md)).** Les essais « le serveur » de cette phase tiraient en
> fait le butin chez le client : l'ordre `$dropmode shared` était refusé par newserv, et le banc ne le voyait pas. Ils ont été refaits avec
> un mode confirmé par le serveur : étages 3, 4, 7 et 8, 0 écart. Le tableau donne les nouveaux essais.

## 1. Résultat

- **Étages 1 à 11 : les deux consoles et le serveur ont toujours le même objet**, avec le même identifiant et les mêmes valeurs. Les mésètas
  sont égaux aussi. Aucun objet fantôme, 0 « Ignored error ». Le Temple est aux étages 1 et 2.
- **Magasins du vaisseau** : 117 achats et ventes, 42 sortes d'objets, mêmes sacs partout.
- Deux défauts du client trouvés ici, corrigés dans leur phase : les objets au sol perdus en changeant d'étage (440, doc 572), et ceux
  tombés sous les planchers hauts du Vaisseau (441, doc 573).

## 2. Ce que fait le banc

À chaque étage : A tue et casse seul ; B rejoint, puis arrive sur l'étage et doit voir les objets déjà au sol ; les deux tuent et cassent ;
chacun ramasse ; les deux visent le même objet, qu'un seul doit prendre ; chacun jette une épée et un Monomate que l'autre reprend ; B va en
ville et revient. Après chaque étape, le banc compare objets au sol, sacs et mésètas chez A, chez B et au serveur.

## 3. Essais

| Étages | Butin tiré par | Comparaisons | Écarts |
|---|---|---|---|
| 1 et 2 (Temple) | le client | 29 | 0 |
| 3 et 4 (Vaisseau), refaits en phase 445 | le serveur | 29 | 0 |
| 5 et 6, rares forcés | le client | 29 | 0 |
| 7 et 8, rares forcés, refaits en phase 445 | le serveur | 29 | 0 |
| 9 et 10 | le client | 29 | 0 |
| 11 | le client | 15 | 0 |

- « Rares forcés » : la chance de chaque rare est mise au plus haut en mémoire.
- Étage 4 : l'épée jetée ne se posait pas. A était près d'un plancher haut, où l'image d'avant ne trouvait aucun sol. L'essai passe avec la
  phase 441.
- Étage 17 (la Tour) : il n'est pas joué hors quête, donc pas essayé ici.
- Le serveur refuse un ramassage à plus de 30 unités de la place qu'il connaît. Le banc déplace le joueur en mémoire et reçoit parfois ce
  refus. L'objet reste au sol pour tout le monde. Un joueur qui marche n'a pas ce cas.

## 4. Limites de newserv, laissées telles quelles

**Aucune des deux ne peut donner un objet différent entre les joueurs ou avec le serveur.**

- **Compteur de mésètas.** Le serveur ne suit pas les ventes en magasin et calcule un autre prix pour certaines armes. Son compte s'écarte donc
  de celui de la console. Il accepte le découvert : aucun achat n'est refusé. La console garde le bon compte, et c'est elle qui sauvegarde.
- **Une caisse ambiguë.** `map_jungle02_01`, étage 6, objet 0x30 : le serveur ne connaît pas la variante de la carte et prend la caisse la plus
  proche parmi toutes, ici l'objet 0x76 de `map_jungle02_02`. Il donne alors un contenu fixe au lieu d'un contenu tiré au hasard, et le même à
  tous les joueurs. C'est la seule sur 696 caisses.
