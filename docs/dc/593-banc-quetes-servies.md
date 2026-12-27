# 593 — Banc en ligne des quêtes servies (phase 453)

_2026-12-27. Lot 3 du doc [590](590-quetes-gc-en-ligne-etude.md). Banc : `tests/jeu/quete453.py`. **Aucun changement du jeu ni du serveur.**_

## 1. Résultat

**21 quêtes sur 24 passent le banc à un joueur. Les trois essayées à deux passent aussi** (q201, q421, q436).

- Toutes : visibles au menu, prises au guichet, chaque étage du .dat chargé, **règle mémoire tenue** (creux le plus bas 132 896 octets, q437
  étage 11 ; plus grand bloc le plus bas 132 864), **0 refus**, **0 « Ignored error »** et 0 erreur au journal du serveur.
- Fin (registre 255 posé, retour à l'étage 0, guichet de la guilde) : 21 quêtes. Les 18 du Labo posent leur drapeau de fin (0x213 à 0x235,
  deux par quête) ; 7 d’entre elles (q431 à q437) donnent aussi des mésètas, comme q201 et q494. q124 se termine (retour au salon) sans mésètas.
- Trois ratées, à la fin seulement ou avant (§3) : q216, q239, q222. Aucune pour la mémoire ni le serveur.

## 2. Tableau

« Étages » : étages du .dat (hors 0) chargés sur le nombre attendu. Mémoire : pire relevé de la sonde (doc 542) de toute la partie, toutes
consoles. « Fin » : drapeau de quête posé au guichet (journal du serveur), récompense en mésètas, ou quête quittée.

| Quête | Cons. | Menu | Prise | Étages | Creux du tas | Plus grand bloc | Refus | Serveur | Fin | Récompense | Verdict |
|---|---:|---|---|---|---:|---:|---:|---|---|---|---|
| q201 | 1 | oui | oui | 1/1 | 480 672 | 480 640 | 0 | 0 erreur | récompense | +2000 mésètas | réussi |
| q216 | 1 | oui | oui | 2/2 | 438 272 | 438 240 | 0 | 0 erreur | non | non | raté : guichet sans effet, écran noir |
| q239 | 1 | oui | oui | 5/5 | 494 304 | 494 272 | 0 | 0 erreur | non | non | raté : le script repart d’office au retour |
| q222 | 1 | oui | oui | 6/6 | 257 504 | 204 768 | 0 | 0 erreur | non | non | raté : refusée par son propre script (drapeau 0x52) |
| q494 | 1 | oui | oui | 9/9 | 155 360 | 155 328 | 0 | 0 erreur | récompense | +1000 mésètas | réussi |
| q421 | 1 | oui | oui | 1/1 | 705 472 | 705 472 | 0 | 0 erreur | drapeau 0213 | non | réussi |
| q422 | 1 | oui | oui | 1/1 | 678 016 | 678 016 | 0 | 0 erreur | drapeau 0215 | non | réussi |
| q423 | 1 | oui | oui | 2/2 | 1 124 256 | 1 124 256 | 0 | 0 erreur | drapeau 0217 | non | réussi |
| q424 | 1 | oui | oui | 2/2 | 668 832 | 668 832 | 0 | 0 erreur | drapeau 0219 | non | réussi |
| q425 | 1 | oui | oui | 3/3 | 682 144 | 682 144 | 0 | 0 erreur | drapeau 021B | non | réussi |
| q426 | 1 | oui | oui | 1/1 | 455 360 | 455 360 | 0 | 0 erreur | drapeau 021D | non | réussi |
| q427 | 1 | oui | oui | 1/1 | 463 744 | 463 744 | 0 | 0 erreur | drapeau 021F | non | réussi |
| q428 | 1 | oui | oui | 2/2 | 612 704 | 612 704 | 0 | 0 erreur | drapeau 0221 | non | réussi |
| q429 | 1 | oui | oui | 2/2 | 408 224 | 408 224 | 0 | 0 erreur | drapeau 0223 | non | réussi |
| q430 | 1 | oui | oui | 3/3 | 415 488 | 415 392 | 0 | 0 erreur | drapeau 0225 | non | réussi |
| q431 | 1 | oui | oui | 3/3 | 195 488 | 195 456 | 0 | 0 erreur | drapeau 0227 | +1000 mésètas | réussi |
| q432 | 1 | oui | oui | 2/2 | 198 240 | 198 208 | 0 | 0 erreur | drapeau 0229 | +1000 mésètas | réussi |
| q433 | 1 | oui | oui | 2/2 | 485 888 | 485 856 | 0 | 0 erreur | drapeau 022B | +1000 mésètas | réussi |
| q434 | 1 | oui | oui | 1/1 | 1 017 600 | 1 017 568 | 0 | 0 erreur | drapeau 022D | +1000 mésètas | réussi |
| q435 | 1 | oui | oui | 6/6 | 193 024 | 192 992 | 0 | 0 erreur | drapeau 022F | +2000 mésètas | réussi |
| q436 | 1 | oui | oui | 2/2 | 254 272 | 254 272 | 0 | 0 erreur | drapeau 0231 | +2000 mésètas | réussi |
| q437 | 1 | oui | oui | 2/2 | 132 896 | 132 864 | 0 | 0 erreur | drapeau 0233 | +2000 mésètas | réussi |
| q438 | 1 | oui | oui | 3/3 | 226 400 | 226 368 | 0 | 0 erreur | drapeau 0235 | non | réussi |
| q124 | 1 | oui | oui | 0/0 | 2 033 344 | 2 026 752 | 0 | 0 erreur | quête quittée | non | réussi |
| q201 | 2 | oui | oui | 1/1 | 480 672 | 480 640 | 0 | 0 erreur | récompense | +2000 mésètas | réussi |
| q421 | 2 | oui | oui | 1/1 | 704 832 | 704 832 | 0 | 0 erreur | drapeau 0213 | non | réussi |
| q436 | 2 | oui | oui | 2/2 | 253 952 | 253 952 | 0 | 0 erreur | drapeau 0231 | +2000 mésètas | réussi |

Image : la plus récente de master (phase 372, `scratch/p372b/gdi`, piste 3 sha1 `0cad07ba…`). Serveur : newserv `phase451-reunion`
(129215cda, doc 591), quêtes de la phase 452 (doc 592). Équipe : RAcaseal (et FOnewm à deux), niveau 200, partie Hard.

## 3. Les trois ratées

- **q222 « Seat of the Heart »** : son script lit le drapeau d'événement 0x52 (`gget`) au départ. À 0, le PNJ dit « I am sorry. But you
  are not permitted to play this quest » et la quête s'arrête (`qexit`) : « il faut être à un certain point de l'épisode 2 ». La fiche
  d'essai ne l'a pas. Le banc force quand même les six étages : tous chargés, mémoire dans la règle (257 504 / 204 768). Ni le jeu ni le
  serveur ne sont en cause ; à refaire avec le drapeau posé. Un premier passage a aussi vu newserv couper la console (« Idle timeout »,
  60 s sans réponse pendant ce dialogue), machine très chargée (charge 25 à 30) ; pas revu au passage suivant.
- **q216 « Singing by the beach »** : étages chargés ; au retour au Labo, le guichet le plus proche de celui du menu donne un écran noir,
  sans texte ; les deux autres « Cloakroom » (consigne) n'y font rien. Quête toujours en cours. Cause non cherchée (scène de fin du
  script ? fondu jamais rouvert ?).
- **q239 « Beach Laughter »** : étages chargés (l'étage 8 après une reprise). Au retour au Labo, le script relance aussitôt un changement
  d'étage ; le banc ne trouve plus de guichet. Fin non vue. Aux étages 5 à 8 (Montagne, variante 0), le jeu ne compte qu'un objet et un
  monstre : les PNJ de la quête n'y sont pas créés (doc 441, PNJ 0x33 hors variante 27). Pas cherché plus loin.

Aucune correction faite : ni le jeu, ni le serveur, ni l'outil de service.

## 4. Comment

1. A crée la partie : ligne « Ver.2 Episode 2 » du comptoir (q124 : épisode 1, compte sans conditions de quête, car son `AvailableIf`
   demande l'événement 3). B la rejoint pour les essais à deux, puis vient au guichet.
2. Menu : A au guichet jusqu'à la liste des catégories, **lue dans le journal du serveur** (commande A2 envoyée à la console) ; un appui de
   plus (le texte « We can assist you… » arrive avec elle) ; la catégorie du dossier GC à son rang, puis la quête q9000+n à son rang dans
   la liste suivante. Visible = présente dans la liste envoyée.
3. Départ sur toutes les consoles, introduction passée (A).
4. Chaque étage du .dat servi : toutes les consoles y vont (`area_dispatch`, comme un téléporteur), marchent. Si l'étage ne vient pas
   (dialogue encore ouvert), A une vingtaine de fois et nouvelle demande, trois fois au plus. Sonde mémoire relevée à chaque étage.
5. Fin, comme au doc 540 : registre 255 posé, retour à l'étage 0, mésètas mises à 1 000 (la fiche est au plafond), puis chaque guichet
   « Cloakroom », le plus proche de celui du menu d'abord, jusqu'à des mésètas en plus, un drapeau posé ou la fin de la quête.
   La quête n'est pas jouée : ce banc vérifie qu'elle tourne en ligne, pas qu'on peut la finir à la loyale.

Commande :

```sh
PSO_NEWSERV=../scratch/p451/ns python3 -I tests/jeu/quete453.py IMAGE/disc.gdi NOM --quete 421 [--nb 2] [--coeurs 12,13] [--sortie DIR]
```

Flycast sans fenêtre (Xvfb), dans un espace réseau vide (`unshare`), consoles inventées (`base-essai*`). Deux passages à la fois, un cœur
chacun (12 à 15). Durée : 5 à 15 minutes par quête.

## 5. Ce que le banc ne dit pas

- Les quêtes ne sont pas jouées de bout en bout (comme au doc 540) : scripts d'étage, minuteries, boss, objets donnés à la fin.
- Récompense : seules les mésètas et les drapeaux sont vus ; un objet donné n'est pas compté. 11 quêtes du Labo (q421 à q430, q438) posent leur drapeau sans
  mésètas : normal ou non, pas vérifié contre le GC.
- À deux, seuls q201, q421 et q436. Joignables (arrivée en cours) : non, `Joinable` faux (doc 592).
- Les étages de l'épisode 1 de q124 : la quête se passe en ville, rien d'autre à charger.
