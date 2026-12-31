# 641 — Connexion rapide dans l'image commune ; l'écran d'épisode vu après ONLINE MODE (phase 495)

## 1. La connexion rapide

La phase 157 ([259](259-connexion-rapide.md)) entre dans l'image commune, **active par défaut**. Après ONLINE MODE, la numérotation part sans autre appui :
avis des frais, avis du serveur, choix du FAI et confirmation, règles du serveur sont validés d'office.

- `tools/dc/connexion495.py`, appelé par `image260.py`, lie `ext/connect157/connect157.cpp` dans l'extension. Rien n'est écrit en 8C297040.
- Quatre mots, posés par le talon avec « expect » : 8C1E5E58, 8C23D304, 8C23DDB4, 8C260FA0. Aucun autre manifeste de `ext/` ne les prend.
- `--connexion-rapide off` l'éteint : piste 3 identique à celle d'i7 (`d817d12b…`). `--connexion-rapide LISTE` choisit les écrans.
- `--connexion-fai auto|1|2` : depuis la phase 497, le premier réglage complet par défaut ([643](643-connexion-fai-auto.md)) ; avant, le 1.
- Repli, comme en 157 : aucun réglage, ou FAI forcé incomplet → l'écran normal.
- Extension : 457 024 octets (+320).

| Essai (image d'essai, Flycast strict, modem simulé) | Résultat |
|---|---|
| A sur ONLINE MODE, puis aucun appui | connecté ; partie Ep2 au comptoir, Labo, 0 faute |
| OFFLINE MODE | écran d'épisode, épisode 2, Labo, 0 faute |

Image d'essai : track03 `39cc9ad8dea78e8b0148985003fc303f480ed128`, 0 matériau mal aligné sur 75 854. Ce n'est pas une image à distribuer.
Suite complète : 1 562 tests, 0 échec, 18 sautés.

## 2. SELECT EPISODE après ONLINE MODE : cause toujours inconnue

L'utilisateur le voit sur sa console, avec le modem d'origine et une passerelle, tout de suite après ONLINE MODE. L'épisode 1 mène ensuite à la
connexion normale. **Pas reproduit.** Lu dans le code, sur l'exécutable d'i6 et d'i7 :

- **Places inversées ?** Non. ONLINE est en haut, curseur 0 ; la sortie de l'écran (8C0EC19C) envoie 0 à l'avis des frais et 1 à l'épisode. Vu aussi à
  l'écran, en anglais. Aucun de nos patchs ne touche ce code ; seul le mot de la branche OFFLINE (8C0EC228) change.
- **Chemin commun, mauvais test de mode ?** Non. L'écran d'épisode n'est pas sur la branche ONLINE, et cette branche ne lit ni la flash ni le modem
  avant d'ouvrir l'avis des frais.
- **Carte mémoire ?** Non. Le constructeur met toujours le curseur à 0. L'épisode choisi n'est pas sauvé ; il est remis à 0 au titre.
- Et depuis l'écran d'épisode, les deux choix ont la même suite : ils ne peuvent pas donner l'un la connexion, l'autre le hors ligne.

Essayé en Flycast normal, sur i7 :

| Réglage | Suite d'ONLINE MODE |
|---|---|
| modem, FAI réglé (cas par défaut de Flycast) | connexion |
| adaptateur réseau (drapeau forcé en RAM) | numérotation, sans choix de FAI |
| aucun FAI (RAM vidée) | « pas de réglage », puis retour au choix du mode, sur ONLINE |
| serveur absent | message d'échec, puis retour au titre |

Aucun ne passe par l'écran d'épisode. Il manque l'empreinte du GDI lancé sur la console et une vidéo depuis le titre. Rien n'est corrigé pour ce point.
Si le symptôme reste avec la connexion rapide, il dira de quel côté chercher : la numérotation doit suivre ONLINE MODE sans autre écran.
