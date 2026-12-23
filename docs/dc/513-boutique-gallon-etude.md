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
