# 571 — Telepipe et Ryuker en épisode 2 : les cas restants (phase 439)

2026-12-26. Banc : `tests/jeu/telepipe439.py`. Suite du doc 562. Aucun changement du jeu ni du serveur.

## 1. Résultat

**Tout marche** : Ryuker lancée par une FOnewm, Telepipe du sac d'un HUcast, et Telepipe dans une quête. L'action part au vrai bouton de la palette.

| Cas | Étages | Résultat |
|---|---|---|
| Ryuker, hors ligne | 1, 7 | 2 sur 2 |
| Ryuker, à deux en ligne | 1, 7 | 2 sur 2 |
| Telepipe du sac, hors ligne | 1, 7 | 2 sur 2 |
| Telepipe du sac, à deux en ligne | 1, 7 | 2 sur 2 |
| Telepipe dans une quête hors ligne (`labo425`) | 1, 2 | 2 sur 2 |
| Telepipe dans une quête à deux en ligne (223, The East Tower) | 5 | 1 sur 1 |

Dans chaque cas : le coût est payé, chacun va en ville et revient au bon étage, au point du Telepipe ; il se ferme au retour de A.

## 2. Des quêtes qui interdisent le Telepipe

Dans `vr494`, l'icône reste grise et rien ne part. **Ce n'est pas un défaut** : la quête emploie l'instruction `p_disablewarp` (0x6B), déjà
présente dans la version GC, et ne rend jamais le Telepipe. D'autres quêtes l'emploient à un moment de leur script, dont 201, 216, 239, 223,
224 et la plupart des quêtes du Labo.

## 3. À savoir pour les bancs

- En ligne, le guichet attend que toute l'équipe soit devant lui (« Wait until all of your members are ready »).
- Une quête du Labo n'est dans la liste qu'une fois la précédente finie : le banc pose son drapeau.
