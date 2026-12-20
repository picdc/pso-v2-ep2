# 287 — L'arène du Barba Ray (phase 173, lot B)

_2026-12-20. Code : `ext/arena173/`. Outil : `tools/dc/zone173.py`. Test : `tests/test_zone173.py`. Le boss est dans
`286-barba-ray.md`._

## 1. Ce qui est porté

| Objet GC | Comportement |
|---|---|
| Tunnel (802F1E04, 802F1CB8) | tronçons de 800 unités, de cinq types ; 0,05 par image jusqu'à 9,26 ; suite de 31 tronçons en boucle |
| Déport latéral (802F1B18) | 150 unités à gauche ou à droite, à la demande du boss |
| Arrêt (802F17D8) | suite de fin ; le tronçon 4 porte un quai ; trois paliers de vitesse, puis arrêt à x = −50 |
| Ciel (802F0EB8) | trois calottes animées, sans brouillard |
| Collision (802F0FC4) | boîte de 200 × 18 qui ferme le bord droit du radeau pendant le combat |
| Téléporteur (802F03E8) | apparaît au bout du quai, (285, 25, 0), une fois le tunnel arrêté |
| Gerbes, poussière | classes du jeu DC (`TObjBoss2RaftSplash`, `TObjBoss2Dust`), appelées telles quelles |

Le radeau et le quai sont dans la carte `map_boss07` : le radeau va de −70 à 70, le quai de 70 à 317.

## 2. Branchement

- Carte : **variante 7** de la zone 0x12, étage 5 de la deuxième quête, entrée « Barba Ray » du garde.
- `ext173_area_init` et `ext173_area_release` enveloppent celles de la phase 172. La libération suit la carte chargée.
- Caméras de démo : `bo07opcam.rel` (150 images) et `Bo07EnCam.rel` (200), absolues toutes les deux (80488F48). La table de
  caméras de la zone est donc recopiée en mémoire vive selon la carte.
- `is_boss_area` (phase 168) accepte les variantes 6 et 7.
- Musique : `delo2.adx`. Lumière : entrée GC 0x20. Sons : `SE_BOSS02.MLT` du DC, plus ceux du boss.

**Placements.** Le disque GC n'a pas de fichier de placements pour cette carte. Départs, déclencheur et événement sont ceux du
De Rol Le GC (`map_boss02jm`) ; les joueurs sont posés sur le radeau.

**Textures du tunnel.** 976 Ko : trop pour le tampon du chargeur de BML. Elles sont dans un PVM à part, comme pour De Rol Le.

## 3. Écarts voulus avec le GC

- Tronçons dessinés jusqu'à 2 400 unités, au lieu de 8 000. Le quai arrive donc plus tôt : une vingtaine de secondes.
- Pas de son de tunnel : la classe GC n'en joue pas non plus.

## 4. Essais Flycast (2026-12-20)

- Le quai se raccorde en 12 s environ ; on y monte à pied ; le téléporteur ramène en ville.
- Tas : 2 109 696 octets libres en ville avant et après ; 1,26 Mo libres pendant le combat.
- Défaut corrigé : les créations d'objets reçoivent la fiche **+ 4 octets** (position à +0xC, 8C01D694).
- Défaut trouvé pendant la phase 174, corrigé : la ligne du boss dans la table de création réservait 0 rang d'ennemi. Le GC en
  réserve **47**. Sans eux, les articulations et les écrevisses marquaient l'état des monstres suivants de la quête.
  L'image de la phase 173 a ce défaut ; celle de la phase 174 ne l'a plus.
