# 355 — Phase 235 : vérification du Dolmolm et du Morfos (banc GC/DC, gestes)

_2026-12-21. Demande de la coordination. Spec : `specs/235-verification-fonds-marins/`. Scripts et relevés hors dépôt :
`../scratch/p235/banc/` (`mesure_gc235.py`, `mesure_dc235.py`, `analyse235.py`, `res/`)._

Aucun fichier du jeu n'est modifié par cette phase. Aucun vrai écart trouvé.

## 1. Gestes du Morfos (Flycast, image de la 234)

Morfos du bas (salle 70), PV mis à moitié (le mur et la toupie ne viennent qu'à mi-vie), personnage de niveau 200 qui frappe.

| Geste | Phase | Vu |
|---|---|---|
| marche | 4 | oui (phase 231) |
| bras | 5 | oui, coups de 75 au personnage |
| tir | 6 | oui, coups de 42 au personnage |
| toupie | 9 | oui |
| mur dressé (drapeau 0x10) | 9 et 5 | oui, reflet irisé, coups de face arrêtés |
| recul | 10 | oui, coups de dos |

Photos hors dépôt : `scratch/p235/morfos-gestes.png`.

## 2. Banc GC (Dolphin) / DC (Flycast)

Protocole (doc 343) : même personnage des deux côtés (Tali, fiche GC recopiée), Normal, Fonds marins bas, variante de carte 0,
placements 0. Arrivée en salle 70 : deux Morfos (première vague). Joueur à 40 du premier Morfos, PV 999 remis après chaque
coup, 3 600 trames. Puis la première vague est abattue (PV 0 et drapeau 0x800 en +0x34 DC, +0x30 GC) : la deuxième arrive
(trois Dolmolm/Dolmdarl, un Morfos) ; joueur à 25 du premier Dolmolm, 3 600 trames. Quatre essais par côté. Phase de
l'attaquant notée à chaque coup (DC +0x30A ; GC +0x326, lue dans dc_TObjEnemy_set_phase 800BB9E0).

### Fiches (identiques)

| | PV | ATP | EVP | DFP | ATA | EXP |
|---|---:|---:|---:|---:|---:|---:|
| Morfos | 320 | 411 | 95 | 210 | 230 | 25 |
| Dolmolm | 300 | 380 | 109 | 100 | 93 | 18 |
| Dolmdarl | 333 | 402 | 115 | 120 | 100 | 21 |

### Coups

Relevés : DC `res/s1/dc.json` (4 essais) ; GC `res/s1/gc.json` (Morfos, 1 essai) et `res/s2/gc.json` (4 essais). Sur GC, les
Morfos ne sont pas apparus dans deux essais de la série 2 (machine chargée) : ces essais sont écartés.

| | Essais | Coups par essai | Dégâts (nombre) | Phase de l'attaquant |
|---|---|---|---|---|
| Morfos, DC | 4 | 35, 35, 35, 38 (35,8) | 42 ×60, 75 ×80, 113 ×3 | tir (6) 60, bras (5) 83 |
| Morfos, GC | 3 | 37, 30, 44 (37,0) | 42 ×20, 75 ×43, 113 ×4 ; avec un seul Morfos (essai 2 de s2), des Dolmolm voisins ajoutent 69 et 73 | tir et bras |
| Dolmolm, DC | 4 | 49, 50, 47, 50 ; **40,3** sans les 35 coups du Morfos de la vague 2 (42, 75) | 69 ×84, 73 ×68 | 5 |
| Dolmolm, GC | 4 | 42, 33, 45, 43 (40,8) | 69 ×94, 73 ×61 | 5 (163 sur 163) |

- Mêmes dégâts des deux côtés : Morfos 42 (tir) et 75 (bras) ; Dolmolm 69 et 73. 104, 110, 113, 142 : deux coups dans la
  même trame, des deux côtés.
- Même cadence : écart sous l'écart type des essais GC (5,3 coups).
- Sur le DC, le Morfos de la deuxième vague n'est pas suivi par le relevé (phase « ? »). Sur le GC, il est souvent hors de
  portée au même endroit. Ce n'est pas un écart de jeu : le relevé ne voit pas les mêmes ennemis.

## 3. Ul Gibbon : touche à la réception du saut arrière (gibbon.cpp, l. 1590-1600)

Pas un vrai écart, rien de changé.
- Bit de la sphère : GC 0x80000, DC 0x100000. C'est le décalage d'un rang déjà connu des bits de sphère (doc 331 : GC
  0x8000000 → DC 0x10000000). Les ennemis du DC testent 0x100000 après `entity_collide_with_players` (8C11xxxx, 8C13xxxx).
- Filtre GC 800195E8 : lit le champ +0x96 de l'objet touché, mis à 1 par le constructeur de tout objet GC (obj_setField96_1),
  à 0 par quelques fonctions du joueur. Aucune boucle de coups du DC ne lit d'équivalent ; le Gibbles (même motif GC,
  802D8DD8) est porté de même et vérifié en jeu.
