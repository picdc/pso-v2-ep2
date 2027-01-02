# 646 — Gel sur console dans la quête 5-1 (phase 500)

_2027-01-02. Spec : `specs/500-gel-quete-51/`. Bancs : `tests/jeu/gel500.py`, `tests/jeu/sacs500.py`, `tests/jeu/flycast_strict/maple500.py` et
`son500.py`. Brouillon : `../scratch/p500/`. Image : i8 (`scratch/p492/i8-final`, track03 `d49a8c03…`), serveur `scratch/p492/ns492`._

## En bref

- **Gel non reproduit, cause inconnue.** Rien n'a été changé dans le jeu.
- 29 scènes et 102 cycles au hasard en Flycast strict : 0 gel, 0 faute, 0 refus de mémoire.
- Écartés **en émulation** : les objets du sac, la mémoire, le débordement du TA, et une liste de mauvaises réponses de la manette, de la
  carte mémoire et du vibreur.
- **Le silence pendant le gel ne prouve rien** : à cet étage, dans cette quête, notre version ne joue aucune musique (§4).
- Prochain pas : un essai sans le Bitlink, puis une image de diagnostic (§6).

## 1. La scène

En ligne, HUmar, q9421, trois PNJ recrutés au guichet, étage 1, à côté d'une Lily.

| Forcé (écrit en mémoire ou fonction du jeu appelée) | Naturel |
|---|---|
| place du joueur et des PNJ | réanimation par un PNJ |
| PV à 0 ou à 1 | touches, menu, sac, soins |
| paralysie, dans une partie des essais | paralysie par une vraie Lily dans les autres |
| PV des Lilys gardés au maximum (endurance) | coups des monstres |

## 2. Essais

| Essai | Nombre | Résultat |
|---|---|---|
| Scènes : sac ouvert avant, pendant et après la réanimation ; paralysie forcée, naturelle ou absente | 29 | 0 gel |
| Cycles au hasard : mort, réanimation, paralysie, touches au hasard dans le menu | 102, dont 29 morts par les monstres et 50 paralysies par une Lily | 0 gel |
| Tous les objets de l'ItemPMT dans le sac, 30 par 30, hors ligne | 814 | 0 gel |
| TA pendant la scène | — | 0,41 au plus ; 0,38 menu ouvert |
| Mémoire | — | 0 refus, creux du tas 680 864 octets |

- Dans les premières scènes « sac ouvert pendant la réanimation », Start était ignoré et le menu restait fermé : le jeu le refuse tant que le
  joueur se relève. Le banc insiste maintenant jusqu'à l'ouverture.
- Dans une partie des cycles, aucun PNJ n'a ranimé le joueur à temps ; le banc l'a alors relevé par la fonction du jeu.
- Trois essais d'endurance sont jetés (mauvaise adresse pour les mésètas) et ne sont pas comptés.

**Mésètas.** La mort n'en lâche pas dans cette partie : 54 321 portés, 54 321 après, mort forcée ou par les monstres. La file des objets lâchés
reste vide. Piste écartée pour cette scène.

## 3. Accessoires de la manette

Flycast n'imite ni le VMU Pro ni le Bitlink. Une copie du Flycast strict (`scratch/p500/flycast-maple`) fausse les **réponses** d'un accessoire :
absente, en erreur, lente (50 et 500 ms), trop longue (64 et 250 mots), vide, échange jamais fini.

| Accessoire | Réponses faussées | Résultat |
|---|---|---|
| Carte mémoire | 8 | 0 gel |
| Manette, ou tout le port muet | 5 | 0 gel |
| Vibreur, vibration forcée, sac ouvert | 10 | 0 gel |

- Au pire, échange jamais fini : la manette ne répond plus, mais le jeu continue.
- Le jeu réécrit l'écran de la carte mémoire **environ deux fois par seconde**, tout le temps. Le VMU Pro est donc sollicité sans arrêt.
- Le vibreur ne l'est que sur un coup majeur, une secousse de caméra, un boss ou une sauvegarde.
- **Les bancs jouaient sans vibration** : leur fiche a l'option coupée. Les premiers essais du vibreur n'envoyaient donc rien ; seuls ceux du
  tableau, option remise, comptent.
- **Non couvert** : ce qui est électrique ou de synchronisation sur le vrai bus, deux accessoires tiers ensemble, la consommation, le côté
  Bluetooth du Bitlink.

## 4. Le son

Arrêts provoqués exprès, avec de la musique lancée par le banc, 20 s d'écoute :

| Arrêt | Son ensuite |
|---|---|
| boucle simple, interruptions actives | la musique continue |
| exception | un court morceau de musique se répète |
| boucle, interruptions coupées | un court morceau de musique se répète |

Aucun des trois ne donne le silence. Mais **l'étage 1 de la quête n'a pas de musique** : la dernière lancée est `city.adx`, arrêtée à l'arrivée.
Le script ne lance que de courts morceaux (`bgm 0`, `bgm 1`), et `ext190_area_init` ne lance la musique d'une carte de l'épisode 2 qu'en jeu libre.
Un gel y est donc silencieux, quel que soit l'arrêt.

**Défaut à part, à trancher** : les quêtes de l'épisode 2 dont le script ne lance pas de musique se jouent sans musique. Mesuré sur q9421 étage 1
seulement ; les autres sont à recenser. Sur GC, le script n'en lance pas non plus, donc la carte devrait le faire (déduit, pas écouté sur GC).

## 5. Hypothèses, de la plus à la moins probable

Classement par jugement : aucune n'est prouvée.

1. **Matériel, autour de la manette.** Deux accessoires tiers, jamais essayés avec nos images. Pour : le VMU Pro est sollicité sans arrêt, et un
   coup majeur, juste avant, fait vibrer le Bitlink. Contre : aucune réponse faussée ne gèle le jeu.
2. **Un état que le banc n'a pas** : vrai personnage (armes, mag, techniques, menus rapides), longue partie, mémoire morcelée.
   Il donnerait une exception ou une boucle.
3. **Modem ou disque.** Un blocage de bus arrête tout, et le jeu en ligne sollicite le modem. Flycast n'imite pas ces blocages.
4. **Accès mal aligné**, comme en phase 484. Peu probable : le Flycast strict les voit, et il n'a rien vu dans cette scène.

## 6. Ce qu'il faut essayer sur la console

1. Même quête, même personnage, **sans le Bitlink**, puis avec une carte mémoire Sega à la place du VMU Pro. Un seul changement à la fois.
   Un gel sans ces accessoires écarte l'hypothèse 1. L'absence de gel ne prouve rien avant plusieurs parties.
2. Une image de diagnostic (phase 485) refaite sur l'image du moment. Photographier l'écran figé :

| Écran | Sens |
|---|---|
| fond rouge, code, PC, PR, adresse | exception : le PC donne la fonction |
| `V` monte, `B` monte | boucle du jeu ; `PC` et la pile disent où |
| `V` figé | interruptions coupées ou bus bloqué ; `PC` est le dernier vu, à une image près |

L'image actuelle n'affiche le texte que 20 s après le dernier fichier, et ne dit rien de la manette. À ajouter : la dernière commande envoyée à chaque
accessoire, son état, et l'état du modem. **Pas encore écrit.**

## 7. Limites

- Flycast strict n'est pas une console : ni minutage réel du bus, ni modem réel, ni usure du disque.
- Le personnage du banc n'est pas celui de l'utilisateur, et les parties durent quelques minutes de jeu.
- Les objets ont été montrés hors ligne, sans mort ni paralysie.
