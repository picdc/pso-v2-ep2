# 602 — Plusieurs rares par monstre : proposition (phase 462)

_2026-12-27. Étude seulement : aucun code, rien essayé en jeu. Demande de l'utilisateur : plusieurs rares par monstre, pour mieux répartir
le butin et ne plus avoir de manque. Le client et le serveur changeraient : accord de l'utilisateur nécessaire._

## 1. Ce que fait le jeu

- Un monstre : tirage du lâcher (ItemPT), puis **un** rare, puis sinon un objet ordinaire (`item_drop_generate_enemy_item`, 8C219B04).
- Une caisse : une **liste** de rares, chacun avec son propre tirage ; le premier réussi gagne (8C2199F0).
- Les deux passent par la même fonction, `item_drop_create_rare_item` (8C219200).
- newserv : une liste possible pour les deux, avec **un seul** tirage pour toute la liste (chances empilées). Mais son lecteur AFS ne
  rend qu'un rare par monstre.

## 2. Données : la liste des caisses, étendue

Chaque ligne de caisse porte un octet de zone (1 et plus). On ajoute à la même liste des lignes dont l'octet vaut **0x80 + monstre**.

- Une zone n'atteint jamais 0x80 : le code des caisses les ignore, sans changement.
- 5 octets par ligne. L'entrée fait 640 octets dans un secteur de 2 048 : **280 lignes de plus sans grossir le disque**.
  Il en faut 194 au plus pour une classe, 317 pour Whitill si elle porte tout (un secteur de plus ; le fichier a la place).
- Chargées par la même lecture, avec la même table. Mémoire : environ 1 Ko de plus dans le tas, 1,6 Ko pour Whitill.
- 0x80 + monstre tient dans un octet : numéros 0 à 0x64.

## 3. Client

Un seul endroit : dans 8C219B04, le tirage du rare. La fonction est déjà détournée par l'extension.
Estimation : 150 à 250 octets de code, sur 25 280 libres. À mesurer.

**Tirage proposé : empilé, comme le serveur.** Un seul nombre au sort, dont on retire la chance de chaque ligne.
- L'ordre des lignes ne compte pas, et chaque rare a exactement la chance écrite.
- Avec un tirage par ligne, les dernières lignes seraient plus rares qu'écrit, et le serveur devrait changer sa règle.
- Un monstre à un seul rare garde le tirage d'aujourd'hui.

Client et serveur ne tirent jamais tous les deux pour le même objet. Une différence ne casserait pas la partie : seules les chances
s'écarteraient.

## 4. Serveur

| Voie | Travail | Avis |
|---|---|---|
| JSON | un export, avec la correspondance numéro → monstres ; et un changement de code : la clé cherchée est `ItemRT-dc-v25`, or un JSON doit s'appeler `…-v2.json` | deux fichiers à garder d'accord |
| Même AFS | le lecteur AFS range les lignes 0x80 et plus chez les monstres : une dizaine de lignes | **conseillé** : un seul fichier, disque et serveur identiques par copie |

Le tirage empilé du serveur ne change pas. Un serveur non modifié lirait les lignes en plus comme des caisses de zones qui n'existent
pas : pas de plantage attendu, mais un seul rare par monstre. À essayer.

## 5. Tables : une seule par classe

Les trois sections d'une classe auraient la même table. Pour chaque monstre : toutes les armes du GC utiles à la classe et tous les objets
neutres, venus des dix sections. Whitill aurait tout.

**Épisode 2**, monstres seulement. « Échange » = phase 460.

| | Objets différents, échange → liste | Dont neutres | Rares par monstre | Lignes en plus |
|---|---|---|---:|---:|
| HU, Hard | 30 → 31 | 13 → 15 / 15 | 2,9 | 95 |
| HU, Very Hard | 34 → 44 | 12 → 24 / 24 | 4,2 | 159 |
| HU, Ultimate | 66 → 93 | 17 → 45 / 45 | 4,8 | 194 |
| RA, Hard | 28 → 25 | 9 → 15 / 15 | 2,6 | 73 |
| RA, Very Hard | 38 → 37 | 16 → 24 / 24 | 3,5 | 113 |
| RA, Ultimate | 67 → 65 | 32 → 45 / 45 | 3,3 | 115 |
| FO, Hard | 34 → 25 | 11 → 15 / 15 | 1,7 | 31 |
| FO, Very Hard | 49 → 35 | 23 → 24 / 24 | 2,6 | 73 |
| FO, Ultimate | 70 → 63 | 30 → 45 / 45 | 3,1 | 101 |
| Whitill, Ultimate | 40 → 131 | 13 → 45 / 45 | 7,2 | 317 |

- **La baisse des neutres disparaît** : chaque classe a tous les neutres des monstres, dans une seule section.
- **Aucun rare perdu** : chaque rare est dans la table d'au moins une classe, aux quatre difficultés, dans les deux épisodes.
- Les totaux RA et FO qui baissent sont des armes d'une autre classe, retirées de leurs tables.
- Quelques monstres n'ont alors plus de rare pour une classe (FO : 3 en Hard, 4 en Very Hard et Ultimate ; RA : 3, 3 et 1). On peut leur
  laisser une arme d'une autre classe, pour ne pas les laisser vides.
- En épisode 1, même résultat : HU en Ultimate, 24 → 48 neutres sur 48.
- Les caisses gardent leur liste d'aujourd'hui dans ces chiffres.

## 6. Taux : deux options

**(a) Chaque rare garde son taux du GC.** Le butin rare devient plus fréquent. Rares lâchés, par rapport à la moyenne du GC :

| | Normal | Hard | Very Hard | Ultimate |
|---|---:|---:|---:|---:|
| Ép. 2, HU / RA / FO | 1,8 / 1,8 / 1,8 | 2,2 / 2,0 / 1,5 | 2,9 / 3,0 / 2,3 | 3,3 / 1,9 / 2,1 |
| Ép. 2, Whitill | 1,8 | 4,4 | 5,0 | 3,8 |
| Ép. 1, HU / RA / FO | 2,6 / 2,6 / 2,6 | 4,0 / 2,4 / 1,4 | 5,2 / 5,2 / 5,1 | 5,4 / 4,2 / 3,4 |
| Ép. 1, Whitill | 2,6 | 7,7 | 6,7 | 7,7 |

Ces facteurs comptent toute la somme. Or elle dépasse 100 % pour certains monstres dont le rare est presque sûr (jusqu'à 875 %) :
il faut la plafonner, donc partager quand même pour eux. Le facteur réel sera un peu plus bas.

**(b) Le taux du monstre est partagé.** La somme de la liste vaut la moyenne des dix sections du GC pour ce monstre.
- Autant de rares qu'au GC, et presque tous utiles à la classe.
- Un rare précis tombe moins souvent que dans « sa » section du GC : la liste se partage la chance. En contrepartie, il est dans les
  trois sections de sa classe, sans avoir à changer de personnage.
- Ne dépasse jamais 100 %.

**Conseil : (b)**, la plus proche du GC. Un multiplicateur commun (par exemple 1,5 ou 2) peut s'ajouter ensuite, plafonné à 100 %.

## 7. Mode « gc »

Aucune ligne ajoutée : même fichier qu'aujourd'hui, à l'octet. Une liste vide ne change ni le tirage ni le nombre de nombres au sort. À
prouver par un test sous qemu, ancien et nouveau code côte à côte.

## 8. À trancher par l'utilisateur

1. Changer le client et le serveur pour cela ?
2. Taux : (b) partagés (conseillé), (a) gardés avec plafond, ou (b) avec un multiplicateur ?
3. Une seule table par classe (conseillé), ou trois différentes ?
4. Whitill : tous les rares (conseillé), ou ses cases de la phase 460 ?
5. Monstres sans rare pour une classe : leur laisser une arme d'une autre classe (conseillé), ou rien ?
6. Pour les deux épisodes à la fois (conseillé) ?

## 9. Limites

- Taille du code estimée, non mesurée. Rien n'est compilé ni essayé.
- Doublons d'un même objet chez un monstre : le taux le plus haut est pris dans le calcul (a).
- Un client V2.5 plus ancien ne lira pas les listes : tous les joueurs doivent avoir la même image, comme aujourd'hui.
