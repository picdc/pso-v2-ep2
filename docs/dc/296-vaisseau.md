# 296 — Le Vaisseau, Alpha et Beta (phase 182)

_2026-12-20. Suite de `291-temple.md`. Spec : `specs/182-vaisseau/`. Outil : `tools/dc/zone182.py`, code `ext/zone182/`._

## 1. En jeu

Guilde, quatrième quête « Ep.II VR Spaceship », garde en ville. Trois choix : « Spaceship Alpha » (deux parcours), « Spaceship
Beta » (deux parcours), « Gol Dragon ».

| Parcours | Étage | Carte GC | Variante | Les téléporteurs de fin mènent à |
|---|---|---|---|---|
| Alpha 1 | 0x0A | `map_space01_00` | 13 | Beta 1 (deux téléporteurs) |
| Alpha 2 | 0x09 | `map_space01_01` | 14 | Beta 2 (deux téléporteurs) |
| Beta 1 | 0x11 | `map_space02_00` | 15 | Gol Dragon (interrupteur 36) |
| Beta 2 | 0x10 | `map_space02_01` | 16 | Gol Dragon (interrupteur 43) |
| Gol Dragon | 0x04 | `map_boss08` | 8 | la ville, quête réussie |

Mêmes étages que le Temple, pour la même raison : le sens du passage dépend du numéro d'étage (doc 291 §1).

## 2. Ce qui vient du DC

Sept types d'ennemis, tous présents dans la Ver.2 : Savage et Barbarous Wolf, Pan Arms, Dubchic, Dubwitch, Garanz, Delsaber, Chaos
Sorcerer. Tous les objets aussi, sauf la porte 0x01C0.

- **Archive** `GSL_SPACE.GSL` : celle de la zone de duel 1, sans sept ennemis inutiles, plus les fichiers qui manquent.
- **Objets ajoutés à la table de création** : pièges 0x0153, brouillard empoisonné 0x0160, portes du décor 0x0191 à 0x0193.
  0x0160 = `TObjFogCollisionPoison` : reconnu à ses paramètres (rayon 130, poison 2, entrée de brouillard 45, interrupteur 109),
  confirmé depuis par la table de création du GC (phase 344, doc [543](543-ecarts-392.md)).
- **Combat** : fiches de l'épisode II, comme au Temple. **Lumière** : entrées GC 0x15 et 0x16.
- **Musique** : `S_N.adx`. La musique de quête n° 7 change de nom à l'entrée du Vaisseau et reprend celui du Temple à la sortie.

## 3. La porte (0x01C0, `TODoorFourLightSpace`)

Mêmes règles et mêmes paramètres que celle du Temple, mais jusqu'à quatre interrupteurs. `ext/zone175/zone175.cpp` sert les deux
portes : seuls changent le modèle (`bm_obj_door_space.bml`), l'ordre des nœuds à dessiner, la sphère et le son. Elle se ferme sans
bruit, comme sur GC.

## 4. Les sons

`SE_SPACE.MLT` part de `SE_DUEL01.MLT`. Le jeu y trouve déjà ceux du Garanz et du Delsaber. Les autres monstres ont 62 constantes
dans leur code, changées à l'entrée et remises à la sortie (même mécanisme que le Temple).

La mémoire son ne suffisait pas : il manquait 183 Ko. Remèdes : les échantillons identiques ne sont écrits qu'une fois, et quatorze
échantillons sans boucle passent en ADPCM à 11 025 Hz (`SE_SLIM`). Reste 23 Ko. Leur qualité n'a pas été écoutée.

## 5. `zone175.py` partagé

Les fonctions de `tools/dc/zone175.py` lisent leurs réglages dans un objet `z` (par défaut le Temple). `zone182.py` ne contient que les
réglages du Vaisseau.

## 6. Défaut trouvé et corrigé : des ennemis morts restaient dans la liste

**Vu** : après avoir joué dans la Beta 1, les coups du joueur ne touchaient plus le Gol Dragon. Arrivé directement, ils portaient.

**Cause** : certains ennemis créent des enfants (Pan Arms 2, Chaos Sorcerer 2, Mothmants du nid 30). Le jeu leur réserve des
identifiants au chargement de la quête (`map_sets_assign_entity_ids`, 8C14FCE8). Il cherche leur nombre dans
`enemy_create_tables[étage]`. Dans l'épisode I, étage et zone sont le même numéro ; ici, non. À l'étage 0x11, rien n'était réservé :
un Pan Arms et un Chaos Sorcerer voisins partageaient leurs identifiants. La liste des entités, lue par dichotomie, n'était plus
triée ; cinq ennemis détruits y restaient, et les suivants n'étaient plus trouvés.

**Remède** : `zone154.children` écrit ce nombre dans la fiche de placement (+6), que le jeu lit en premier. Cela vaut pour **toutes** les
quêtes Ep2 : les nids du Temple et les bosses avaient le même défaut en puissance. Test : `test_zone182.Fichiers.test_enfants`.

## 7. Écarts avec le GC

- Capsules 0x0229 retirées (trois par parcours), comme au Temple.
- Plafond piégé et pièges : modèles des Cavernes et des Ruines.
- `S_B.adx` (musique de combat) non jouée.
- Pas de synchronisation en ligne de la porte.

## 8. Essais dans Flycast

Écran virtuel, image construite par `zone182.py`, « contrôle : OK ».

- Quatre parcours : arrivée, tous les déclencheurs, portes à 1 et à 4 interrupteurs. Parcours 1 : Alpha vers Beta, retour, retour en ville.
- Les sept types de monstres sortent. Garanz vus en troisième vague. Dubwitch présent (300 PV) ; détruit, les Dubchic de la salle
  quittent le radar.
- Après le remède du §6 : liste triée sur la Beta 1 et sur Temple Alpha 1 et Beta 1 ; dans l'arène, un seul ennemi compté.
- Gol Dragon en venant de la Beta 1, après combat : démo, 11 coups sur 14 portent, mort (PV mis à 1 par l'outil), sortie vers la ville.
- Tas libre : 404 Ko au plus bas. En ville après le Vaisseau : mémoire, fiches et sons d'origine, identiques.
- Ultimate forcé : modèles et PV Ultimate (Gulgus 2 135 PV), 453 Ko libres.
- Quêtes 1 et 2 : arrivée normale. Quête 3 (Temple) : Alpha 1 et Beta 1 parcourus.

**Non vus** : la console ; les sons et la musique (jamais écoutés) ; le brouillard et son poison ; le téléporteur du boss de la Beta 2 ;
une partie à plusieurs ; un parcours entier à pied.
