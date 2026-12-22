# 264 — Montagne corrigée, avec l'interface arrondie (phase 161)

_2026-12-19. Suite de `256-ennemis-ep2-2.md` §8 et de `261-ui-arrondie.md`. Image : `pso/scratch/p161/gdi/disc.gdi`,
piste 3 `9d5ceb70…`. Outil : `tools/dc/zone161.py`. Code : `ext/zone161/`. Essai console à faire._

## 1. Corrections

| Défaut (phase 154) | Cause | Correction |
|---|---|---|
| redémarrage devant les caisses | `TOContainerAncient_load_assets` (8C1E42A0) ne connaît que les zones 0x10 et 0x11 | son pointeur vers `get_current_map_area` (8C1E43F8) rend 0x11 pour une zone nouvelle ; 0x11 garde son modèle |
| tas écrasé | liste translucide de 0xB0000 octets, trop petite pour le feuillage | 0xF0000 octets (mot 8C01BF68), et garde-fou (§2) ; revu en phase 308 (doc 428) |
| ennemis endormis | trois fonctions rendent la zone (0x12), le jeu compare à l'étage (0x11) | 8C02C0C4, 8C02C100, 8C02C148 et 8C1696F4 rendent `current_floor` si la zone dépasse 0x11 ; règle d'origine sinon |
| mauvais nom sous le viseur | `TWindowLockOn::build_enemy` (8C0FCBC0) lit l'indice de butin | appelle `get_name` (slot 13) |
| « Mounta/in » coupé | ligne trop longue | texte raccourci |

## 2. Le tampon translucide

- **Mesuré** : les 10 sections de la Montagne sont très grandes et visibles à 3 000 unités. Elles portent 26 606
  sommets translucides, plus que toute autre carte du disque (22 488 au plus, coupées à 600 unités).
- **Simulé** : le décor seul peut demander 0xC5200 octets. **Mesuré en jeu** : 0xCB480 dès l'entrée, et jusqu'à 0xDC680
  avec les effets. L'ancienne taille (0xB0000) débordait donc dès l'arrivée.
- Réduire la distance de vue cacherait des sections entières : écarté.
- **Garde-fou** : au-delà de 0xD0000 octets, les éléments animés du décor (feuillage) ne sont plus dessinés. Il reste
  128 Kio pour les ennemis, les effets et l'interface. Ninja ne contrôle pas cette limite (déduit du débordement).
- **Payé par** cinq chargeurs d'ennemis du Temple retirés (Hildebear, Evil Shark, Grass Assassin et son modèle annexe,
  Chaos Bringer). Sinow Beat et Delsaber restent : deux de nos classes copient leur vtable.
- Coût : 256 Kio de tas en moins **dans toutes les zones**. La pire zone d'origine garde environ 0,2 Mo avec
  l'extension (calculé depuis `docs/11-etude-ram.md`, non mesuré en jeu).

## 3. Contrôles

- `tests/test_zone161.py` : vraies fonctions sous `qemu-sh4`. Zones d'origine inchangées, défauts reproduits sans le
  patch, garde-fou aux bornes. Suite complète : 236 tests, 0 échec, 7 sautés.
- GDI relu : 1 711 fichiers identiques, 8 modifiés, 21 ajoutés.
- `zone154.py` a reçu des réglages (vides par défaut). Image 154 reconstruite : les 1 866 fichiers sont identiques.
  Seul le secteur 0 (IP.BIN) diffère (piste 3 `c4b16dbd…` au lieu de `6cbffc19…`) : l'ancienne image date d'avant la
  correction d'IP.BIN dans `gdi_build.py` (phase 158).

## 4. Essai Flycast (agent, écran virtuel)

Le pilote déplaçait le joueur vers les vagues, lui rendait ses PV et mettait les ennemis à 1 PV. Aucune retouche
d'étage, de modèle ou de tampon.

| Contrôle | Résultat |
|---|---|
| 12 vagues, environ 4 min | aucun redémarrage (boîte noire) |
| ennemis | les cinq familles se réveillent seules et blessent le joueur |
| noms | Ul Gibbon, Merillia, Gee, Gibbles, Sinow Berill : exacts |
| caisses | 7 cassées sur 8 visées, débris et objets corrects |
| liste translucide | maximum 0xCEC40 sur 0xF0000 ; aucun élément supprimé |
| tas libre | 721 504 octets après un aller-retour en ville (353 568 en phase 154) ; pas de fuite vue |
| interface | cadres arrondis : menus, guilde, viseur, objets |

0xDC680 vient d'une construction intermédiaire (tampon 0xE0000) : 14 Ko de reste, d'où la taille finale.

## 5. Pas vu

- **Console.** Flycast ne reproduit pas la mémoire vidéo réservée aux listes du PowerVR. La Montagne affiche
  beaucoup de polygones : ralentissement ou polygones manquants possibles sur une vraie Dreamcast.
- Autres zones avec cette image, à part la ville. Ultimate, jeu en ligne, sons, récompense de fin.
- Le téléporteur s'appelle encore « PALACE ». La pierre tombale nomme toujours le tueur par l'indice de butin.
