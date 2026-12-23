# 479 — Étude : apparences spéciales du GC (phase 379)

_2026-12-23. Étude seulement : rien n'est codé ni essayé en jeu. Fichiers des deux disques, code des deux jeux, faits de newserv._

## 1. Réponse courte

- **Deux apparences seulement sont propres au GC : Flowen et Elly.** Les cinq autres sont déjà dans la Ver.2.
- **La place suffit** : elles sont plus petites que les classes déjà importées.
- Aucun moyen de les obtenir dans le jeu n'a été trouvé, ni au GC, ni au DC. **C'est la vraie décision à prendre** (§6).

## 2. Liste

| Numéro (`extra_model`, +0x1C) | Personnage | GC | DC |
|---|---|---|---|
| 0 | Ninja (robe noire) | plY, ligne 18 | PLJ, ligne 9 |
| 1 | Rico | plX, 17 | PLK, 10 |
| 2 | Sonic | plW, 16 | PLL, 11 |
| 3 | Knuckles | plV, 15 | PLM, 12 |
| 4 | Tails | plU, 14 | PLN, 13 |
| 5 | **Flowen** | plT, 13 | absent |
| 6 | **Elly** | plS, 12 | absente |

- Ligne : `18 - numéro` au GC (8028DC0C), `9 + numéro` au DC (8C034C7C).
- Noms : newserv. Flowen, Elly et Rico confirmés par leurs textures de visage. Les autres : par la taille des modèles.
- Rico : la tête du GC est plus grosse (9 480 octets contre 7 824). Pas étudié.

## 3. Comment on les obtient

Même règle des deux côtés. L'apparence s'affiche si :
1. la fiche porte la marque 2 ou 8 (+0x32) : classe, ou choix de tenue, hors bornes ;
2. l'octet de version (+0x33) est positif ;
3. le numéro est dans les bornes : 0 à 4 au DC, 0 à 6 au GC ;
4. **le joueur est en ligne**. Hors ligne, il garde sa classe.

- Le numéro 0 sert donc de sanction : une fiche truquée devient le Ninja. C'est la robe noire vue en phase 378.
- Aucune écriture d'un numéro non nul trouvée dans le code DC relu, ni dans l'écran de création du GC, qui le remet à 0.
- Le seul moyen connu est le serveur : `$edit npc NOM` de newserv écrit le numéro et la marque.

## 4. Place

| | Elly (plS) | Flowen (plT) | Limite ou repère |
|---|---|---|---|
| Corps + tête + cheveux, en fichiers | 34 492 | 33 292 | tranche de 38 144 par joueur |
| Petits modèles, six lus ensemble | 84 540 | 89 748 | FOmar : 98 256 |
| Textures propres, format GC | 28 832 | 28 992 | ~25 Ko pour une classe GC |
| Fichiers sur le disque | 0,7 Mo | 0,7 Mo | 89 096 secteurs libres (doc 473) |

- **Tas** : mêmes tranches, et des petits modèles plus légers que ceux de FOmar. Pas de creux plus bas attendu (doc 476).
- **VRAM** : au plus 4 Ko de plus par joueur, en format GC. À mesurer après conversion.
- **TA** : corps de 24 à 26 Ko, sous ceux de HUcaseal et FOmar. À mesurer.
- **Extension** : deux lignes de plus dans sept tables, une trentaine de noms de textures. **1 à 3 Ko, estimé.** Marge : 39 488 octets.
- **`/PSO/EP2`** : 407 fichiers sur 448 places ; 12 au plus à ajouter.
- `PLZSMPNJ.AFS` : 28 entrées de plus (280 à 307 du fichier GC). Archive : 378 au lieu de 350.

## 5. Travail

| Sujet | Travail |
|---|---|
| Modèles et textures | outils de la phase 373, deux lettres de plus ; GBIX à nous |
| Lignes de modèles | 17 et 18 ; tables à 19 lignes |
| 8C034C7C et 8C034D28 | numéros 5 et 6 vers 17 et 18. Déjà remplacées en 372 |
| Cheveux mobiles | un modèle de cheveux chacun ; deux lignes de la table du GC (8049DE38) à relire |
| Images sans les classes GC | rien : au-delà de 4, le jeu garde la classe |
| newserv, `feature/dc-v25` | accepter 5 et 6 pour un client V2.5 ; aujourd'hui, 0 à 4 pour toute Ver.2 |
| Disque d'origine en face | rien : il garde la classe (lu dans le code, pas essayé) |

Points à surveiller :
- newserv signale que certaines apparences peuvent **planter** le jeu selon la classe du joueur. Il met de côté la tenue pendant l'échange.
- Les mouvements restent ceux de la classe. Un corps d'Elly avec les gestes de RAcast peut mal rendre.
- Le personnage reste marqué invalide tant qu'il porte l'apparence.

## 6. Décisions de l'utilisateur

**Décidé le 2026-12-23 : 1. choix A, par le serveur seulement. 2. Non, pas hors ligne.** Lots 1 à 3, à partir de la phase 400.
Questions d'origine :

1. **Comment les obtenir ?**
   - A. Par le serveur seulement, comme aujourd'hui : `$edit npc flowen`. Le plus simple, fidèle au GC, en ligne seulement. **Conseillé.**
   - B. Un choix dans notre image (menu ou vestiaire), pour les sept. C'est une invention, qui demande un écran et une marque à nous.
2. **Hors ligne aussi ?** Le jeu d'origine l'interdit. Lever la règle montrerait aussi le Ninja hors ligne sur une fiche truquée.

## 7. Lots proposés

| Lot | Contenu | Fini quand |
|---|---|---|
| 1 | Modèles, textures, tables, bornes à 6 | Flycast en ligne : Flowen et Elly en ville et en Forêt, à côté de Dolphin |
| 2 | newserv : 5 et 6 pour V2.5 | trois consoles ; le disque d'origine voit la classe |
| 3 | Mesures à quatre, q216, TA ; chaque classe avec chaque apparence | aucun refus d'allocation, aucun plantage |
| 4 | Choix dans le jeu et hors ligne, seulement si 6.1 B ou 6.2 | à préciser |

Les lots 1 à 3 suffisent pour le choix A.

## 8. Pas vérifié

- Aucun essai en jeu, ni Flycast ni Dolphin.
- La recherche d'un moyen dans le jeu GC porte sur l'écran de création et les accès aux marques, pas sur tout le programme.
- Les gestes, les cheveux et la VRAM réelle.
