# 635 — Olga Flow : plantage en ligne à la mort de la première forme (phase 489)

## 1. Le défaut

Vu sur i5, à quatre, en Flycast strict (partie `p488-rolga`). C et D lèvent la même exception : lecture à l'adresse 01601003, pc 8C3B7526
(`njCnkSimpleDrawModel`). L'objet dessiné est `TBoss6Demo11_TYPE1_DEAD`, la mort de la forme 1.

- Le contrôleur (`TBoss6PlotFalz`) passe de l'état 3 (mort de la forme 1) à l'état 4 (salle 2). Il libère alors les modèles de la forme 1 et charge
  ceux de la forme 2. Le GC n'a qu'un fichier pour les deux formes : **le défaut est propre au portage.**
- Le chef change d'état à l'image 257, quand la scène est finie. Les autres suivent le paquet du chef. C en était à l'image 162, D à 176.
- La tâche de la scène était déjà passée quand le contrôleur a changé d'état. Elle est donc dessinée une dernière fois, dans la même image, avec des
  modèles libérés. Au rendu, le jeu saute les objets cachés (drapeau 0x10), pas ceux à détruire (drapeau 1).

Hors ligne et chez le chef, l'état ne change qu'à la fin de la scène : ce défaut n'y arrive pas. En ligne, il suffit d'une console en retard ; arriver
en cours de combat n'est pas nécessaire.

## 2. Le correctif

- `draw11` et `draw10` (`ext/enemy193c/demos193c.cpp`) ne dessinent rien si l'état n'est plus le leur.
- `form_kill` (`ext/enemy193/plot193.cpp`) cache aussi la forme détruite : même risque, en théorie, si une console saute plusieurs états.

La scène en retard est coupée, comme avant ; seule sa dernière image, fautive, n'est plus dessinée.

## 3. Contrôles

Image d'essai i6 : track03 `e49c81dafdb7bc90c33ed567ed0fc262337c9260`, 0 matériau mal aligné sur 75 854. Suite complète : 1 554 tests, 0 échec,
18 sautés. Le serveur n'est pas touché. Pas encore essayé sur la vraie console.

| Essai, Flycast strict | i5 | i6 |
|---|---|---|
| une console, état 4 forcé à l'image 160 de la scène | plantage (pc 8C0C3F3E, dessin d'un modèle) | vaincu, +2 700, butin pris, 0 faute |
| quatre consoles, C et D arrivent en combat, chef éteint | plantage de C et D | vaincu chez les trois restantes, butin demandé, 0 faute, 0 refus |
| autotest des démos (contrôles 6 et 28) | échoue | passe |

À quatre sur i6 : creux du tas 249 792 octets, plus grand bloc 160 640, tampon des paquets 18 644.

**Le banc dit « RATÉ » à quatre**, car il compare les actions une à une. Une console qui arrive joue l'action en cours depuis son début ; le paquet
suivant du chef la recale, et la fin de l'action 0x11E (580 images) lui manque. Rang et points de vie concordent ensuite, à un coup en route près.

## 4. Console muette une minute (ouvert)

Pendant l'essai à quatre sur i6, le serveur n'a rien reçu de C pendant 93 s (16:57:10 à 16:58:43). Il a ensuite reçu d'un coup, dans l'ordre, tous
les messages de cette période, et C a rattrapé le combat. Même chose avec Barba Ray (53 s). **Le jeu continue d'émettre ; c'est la liaison qui
bloque.** Avec le délai normal du serveur (60 s), C aurait été coupée : c'est l'explication probable du premier essai de Barba Ray (doc 634 §5).

- Vu seulement en Flycast strict, à plusieurs consoles très ralenties. Hypothèse : un paquet perdu entre la console et l'émulateur, puis des
  réémissions TCP de plus en plus espacées. Ce n'est pas prouvé, et rien n'est mesuré sur un vrai modem.
- Les bancs longs à plusieurs utilisent un serveur d'essai dont le délai `ClientIdleTimeout` est d'une heure. Celui du vrai serveur ne change pas.
