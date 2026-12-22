# 393 — Bonus de technique des armes (phase 273)

_2026-12-21. Option : doc 377 (`gc_any()`). Code : `ext/equilibrage271/eq273.cpp`._

## Le jeu (GC)

- Arme et bouclier inscrivent leurs trois (technique, drapeaux, gain) (ItemPMT, racine +0x4C) dans une table par joueur
  (8010AA8C → 8022BF18). 8022BE64 somme les gains d'une technique.
- `TObjAction_receive_attack` (80013194) : dégâts (puissance + MST) x (1 + somme), lanceur joueur. Les `on_hit_target`
  passent le numéro de technique (Foie à Razonde, Grants, Jellen, Zalure, Megid, Resta, Shifta).
- `tech_get_level_params` (8022D45C) : portée de Deband, Shifta, Resta, Anti x (1 + somme).
- Pas de gain : soins (cas 6, puissance + MST x 0,5), Megid (cas 5, puissance seule).
- Drapeau 1 (Megid) : la Megid traverse au lieu de s'arrêter au premier touché (80234D28).

## Le Ver.2

- Pas de table. Les MERGE (16 boucliers, phase 183) le font déjà, en `ep` aussi : `ext183_power` dans les neuf
  `init_params` d'attaque, `ext183_lockon_configure` pour la portée.
- Megid (8C0B59A4) traverse toujours : le drapeau du GC n'a rien à faire.

## Ce qui change (`--equilibrage gc` seulement)

- Table de 24 armes (code DC, trois techniques, trois gains), contrôlée contre l'ItemPMT du GC. Les 16 « armures » du
  doc 376 sont les MERGE : déjà faits.
- `ext273_power` = `ext183_power` avec gain du bouclier **plus** gain de l'arme tenue (place 6). Depuis la phase 326 (doc 445) : plus gain de
  la classe, et le gain porte sur puissance + MST entière, plus sur puissance + MST x 0,5. Dans la copie de travail
  d'ext/items176 : `ext183_power(` → `ext273_power(` (9 fonctions), le mot 8C0DA17C vers `ext273_lockon_configure`.
- Grants (8C0B3C58, `init_params`) : nouveau détour, `ext273_power(owner, 9, …)`.
- SORCERER'S CANE (GC) = C-SORCERER'S CANE (Ver.2) : même code 001700.

## Écarts

- Gain pris au lancer (Ver.2), pas à chaque coup (GC) : même résultat sauf changement d'arme pendant le vol.
- Jellen, Zalure : pas de gain d'arme au GC ; rien à faire.
- Portée des techniques de soutien : seulement le curseur de visée, comme la phase 183.

## Tests

`test_gain_de_l_arme` (qemu : AGNI, DARK BRIDGE, NEI'S CLAW, avec et sans FOIE MERGE, monstre), `test_curseur`
(MADAM'S PARASOL, STRIKER OF CHAO, RESTA MERGE), `test_tables_du_gc`.
