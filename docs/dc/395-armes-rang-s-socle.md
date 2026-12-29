# 395 — Armes de rang S : socle (phase 275)

_2026-12-21. Étude : doc 394. Code : `tools/dc/srank275.py`. Test : `tests/test_srank275.py`. Toujours lié (ep et gc) :
c'est du contenu. Seules les stats des armes suivront `--equilibrage` (276)._

## Ce qui change

- Cinq groupes d'arme : 0x89 SWORDS, 0x8A LAUNCHER, 0x8B CARDS, 0x8C KNUCKLE, 0x8D AXE (GC A5 à A9). « ???? » passe
  de 0x89 à 0x8E.
- **Aucun détour.** 13 demi-mots changés, posés par le talon au démarrage (`zone154.EDITS`, relocate.py) :

| Mot | Fonction | Avant → après |
|---|---|---|
| 8C158588, 8C15858C | `item_pmt_get_weapon` 8C158550 | borne 0x89 → 0x8E ; « ???? » 0x44C → 0x474 |
| 8C158C94, 8C158C98 | `item_pmt_get_stat_boost` 8C158BC8 (8C158550 en ligne) | idem |
| 8C15882C | `item_pmt_get_weapon_kind` 8C158810 | 0x89 → 0x8E |
| 8C15888C | `item_pmt_get_sale_divisor` 8C158834 | 0x89 → 0x8E |
| 8C158A1C, 8C158B08 | sons d'arme 8C15898C, 8C158A7C | 0x89 → 0x8E |
| 8C0758D0 | `TItemWeapon::__ct` 8C0756F4 | 0x89 → 0x8E (genre lu par groupe) |
| 8C1CA234 | `item_get_icon_index` 8C1CA1A0 | 0x89 → 0x8E |
| 8C16356C | `item_create_weapon_by_code` 8C16351C | 0x89 → 0x8E |
| 8C1C9F10 | `item_is_srank_weapon` 8C1C9EE0 | 0x88 → 0x8D |
| 8C1CA020 | `srank_weapon_build` 8C1C9FDC (quêtes) | `mov #26` → `mov #31` : genre 26 à 30 → 0x89 à 0x8D |

- Chaque mot de pool n'est lu que par une instruction (mesuré sur toute l'image).
- `weapon_create_funcs` (8C322AD0, 0x89 mots) : copiée dans l'extension avec 0x8E entrées ; un seul mot la vise
  (8C163570). Le mot 8C163578 vise la table suivante (`weapon_v2_create_funcs`) : ignoré.
- ItemPMT (`items176.build_pmt` → `srank275.add_groups`) : cinq références vides (0 variante) avant « ???? », qui
  visent l'entrée « ???? ». Genre, diviseur et sons : 5 entrées de plus. Portées inchangées. 30 688 + 245 octets.

En attendant 276 et 277, chaque groupe copie un groupe de rang S du Ver.2 de même genre (genre, diviseur, sons, fabrique) :

| Groupe | GC | Copie | Genre DC |
|---|---|---|---|
| 0x89 SWORDS | A5 (genre 15) | 0x72 ON-BLADE | 3 |
| 0x8A LAUNCHER | A6 (17) | 0x76 ON-RIFLE | 7 |
| 0x8B CARDS | A7 (18) | 0x74 ON-SLICER | 5 |
| 0x8C KNUCKLE | A8 (0, poings) | 0x84 ON-ROCKET PUNCH ; **0x0F (poings) depuis la phase 476, doc 623** | 8 ; 0 depuis la 476 |
| 0x8D AXE | A9 (1) | 0x70 ON-SABER | 1 |

Les groupes sont vides : une arme 0x89 à 0x8D a la fiche « ???? » (276 les remplit).

## Inchangé exprès

- `item_encode_v2_data` 8C1C9980, `item_decode_v2_data` 8C1C9C98. Leur voie « ≥ 0x89 » existe déjà (objets V3).
- `TItemWeapon::get_item_data` 8C075F48 : au-delà de 0x88, il range le genre en data1[5]. Cela sert au client non
  patché (ci-dessous).
- `activate`, `load_model_data` (copies d'ext/items176) : au-delà de 0x88, texture du genre, pas de photon, sauf une arme
  de `ext176_find`. 277 y mettra les modèles et les photons. **`weapon_photon_nodes` (8C290300) n'est donc pas
  déplacée** (écart au découpage du doc 394 : rien ne la lit pour ces groupes).
- Portée 8C1585BC (au-delà de 0x88 : portée du genre ; les entrées 137 à 142 sont des portées spéciales).
- `item_get_version_class` 8C1CA500 : couleur d'icône seulement ; le test de rang S passe avant.

## Aller-retour de l'encodage v2

Mesuré sous qemu, fonctions du jeu, 90 cas (5 groupes, data1[5] de 0 à 14, variantes) : **exact**, image d'origine et
image patchée. Forme envoyée : data1[1] = genre (data1[5]) ou 15, data1[5] = groupe. C'est la forme de newserv pour les
objets V3 vers un DC v2 (ItemData.cc, encode/decode_for_version : mêmes règles, faits).

## En ligne

- **Autre Ver.2, non patché.** Il décode : data1[1] = groupe, data1[5] = genre. `item_create_weapon_by_code` (≥ 0x89)
  crée `weapon_v2_create_funcs[genre]` : un TItemWpnUnknown du genre (« ???? »). Fiche « ???? », texture du genre,
  pas de nom de rang S. Mesuré sous qemu (fabrique). `item_data_is_valid` passe (fiche de repli non nulle). Pas de
  plantage attendu : c'est la voie prévue par le jeu pour les objets V3. Pas de filtre.
- **newserv** (branche feature/dc-v25, lu seulement). Il code et décode comme le jeu. Ses tables DC v2
  (`item-parameter-table-dc-v2.json`) s'arrêtent à 0x89. `get_weapon` lève une exception hors table. Seul appel sur une
  arme d'un joueur DC : l'emploi d'un Grinder (Items.cc, toutes versions). Avec 0x8A à 0x8D équipée, le serveur rejette
  la commande 6x27 (hors partie Episode 2 solo, où l'erreur est ignorée). Le jeu ne plante pas. Même risque déjà pour
  les armes des phases 176+ en variantes libres. Les noms (journal) sont sûrs.

## Contrôle de l'image

- L'image `ep` n'est plus identique à celle de la 260. Nouveau contrôle : « ep = 260 + rang S ». Les écarts : ItemPMT,
  13 demi-mots, une table de l'extension. Le reste suit les phases d'avant.
- Mesuré (base bc4eef5, avant rebase) : ep, ItemPMT 30 592 → 30 816 octets ; extension 305 184 → 305 760 octets
  (+568 de table) ; mots posés 300 → 314 (13 bornes + 1 référence) ; aucun autre branchement changé. gc : mêmes écarts
  (ItemPMT 30 912, 323 mots). track03 : ep 5c140b7f…, gc 1c5898d1….
- Construction : `bash ../scratch/p257/build.sh ep p275` et `… gc p275` (image260 build, `--equilibrage ep|gc`). Le
  journal doit dire « phase 275 : 13 mots de borne », la copie `weapon_create_funcs` « entrées posées [137 … 141]
  conformes », « groupes d'arme 0x89..0x8d ajoutés », et finir par « contrôle : OK ».

## Essai Flycast

Voir `docs/TODO-essais.md`, « Armes de rang S ».

## Essai dans Flycast (2026-12-22)

Image `ep` rebasée sur 7ea0828 (piste 3 `5c140b7f…`), hors ligne, Labo. Sur le Saber équipé (W = 8CF24590) : octet W+0x136 = 0x89,
nom W+0x1E8 = « PSOGC », mot de contrôle W+0x130 = 0x008900 XOR adresse. Puis « Quit Game », oui, et rechargement du personnage.

- Après rechargement, l'arme garde 0x89 en W+0x136 et le nom : la sauvegarde fait bien l'aller-retour.
- Liste d'équipement : « PSOGC ???? », en couleur de rang S ; fiche vide, « Cannot Equip » (la 276 la remplira). Pas de plantage.

Pas vus : 0x8D (AXE), 0x8E, l'envoi en ligne.
