# Phase 499 — PNJ du guichet : équipement et techniques selon le niveau, douze PNJ

Demande de l'utilisateur (2027-01-01) : des PNJ recrutés avec une arme adaptée à leur niveau, même non rare ; armure et bouclier aussi,
pas les mates ; un PNJ par classe, donc aussi les trois classes du GC ; techniques selon le niveau.

Critères :

1. Au recrutement, arme : le meilleur cran non rare (00 XX 00..04) de la famille du PNJ qu'il peut porter (classe, ATP, MST, ATA
   de ses stats au niveau du recrutement), exigences lues dans l'ItemPMT de l'image. Une arme rare de la table reste si son ATP max
   est au moins celle du choix. Rien de portable : l'arme de la table.
2. Armure et bouclier : même règle (niveau requis, classe ; force = DFP + EVP). Mates et fluids : ceux des tables (règle 22 déjà
   active). La recharge en ville (doc 290) ne remet pas l'ancien équipement.
3. Douze PNJ au guichet : les neuf + HUcaseal, RAmarl, FOmar, sur trois modèles de npcplayerchar.dat qu'aucune quête n'emploie
   (disque construit et quêtes servies, vérifié à la construction). Apparence par défaut de la classe GC, noms provisoires réglables
   (`--guichet-noms`). Tables d'objets et réglages d'IA adaptés. Sans les classes GC : neuf PNJ, rien de réécrit.
4. Techniques des recrues : niveau selon le niveau du PNJ (règle simple, plafond de la classe en Ver.2 : 15, forces 30).
5. Rien ne change pour les PNJ des quêtes ni pour `$npc` tapé au clavier (hors des trois modèles réécrits). En ligne, newserv accepte
   les trois numéros sans changement.
6. Règle mémoire (1 joueur + 3 PNJ : creux ≥ 65 536, 0 refus, TA < 0,9) ; marge de l'extension relevée ; suite complète verte ;
   banc Flycast strict : les 12 recrutés au niveau 5 (Normal) et 200 (Ultimate), équipement et techniques relus en mémoire,
   combat court, photos.
