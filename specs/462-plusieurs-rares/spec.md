# Phase 462 — Plusieurs rares par monstre, une table par classe

- Demande de l'utilisateur : plusieurs rares par monstre, pour mieux répartir le butin et ne plus avoir de manque.
- Choix de l'utilisateur : client et serveur changés ; une seule table par classe ; Whitill a tout ; un monstre sans
  rien pour une classe garde une arme d'une autre ; les deux épisodes. Remplace l'échange de la phase 460 ; `gc` reste.
- Taux (décision de l'utilisateur) : sections de classe, chaque rare au taux de sa meilleure section du GC, total plafonné à 87,5 % ; Whitill,
  taux partagés, total du GC. Facteurs et plafond dans la table JSON `ext/rares462/taux.json` ; `gc` ne la lit pas.
- Données : `ITEMRT.AFS`, même taille. Rares en plus dans la liste des caisses, zone 0x80 + monstre.
- Client : `ext/items176/loot462.cpp`, appelé par le tirage des monstres (8C219B04). Serveur : lecteur AFS de newserv.
- Contrôles :
  - chaque rare reste accessible, dans chaque épisode et difficulté ; Whitill les a tous ; tous les neutres et toutes les armes d'une classe chez elle ;
  - sections de classe : meilleur taux du GC, exactement, hors cas plafonnés (liste dans le doc) ; Whitill : tous les rares, total du GC, écart chiffré ;
  - tirage sous qemu, bornes exactes de chaque rare ; sans liste, mêmes appels que le jeu ;
  - `gc` : tables à l'octet, image construite, essai en jeu ;
  - en jeu : fréquences du client, liste du serveur, butin à deux dans les deux modes ; mémoire ; suite complète.
- Doc : `docs/dc/602-plusieurs-rares-etude.md`.
