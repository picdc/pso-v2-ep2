# Spec: Phase 186 — Objets du Vaisseau

Deuxième zone de l'épisode 2 (`docs/17-objets-absents.md` §2, Vaisseau alpha et beta). Les autres objets de ces deux zones sont déjà faits
(phases 176 à 185).

## Faits GC
- GUILTY LIGHT 008B01 : même genre et même classe que RED SCORPIO (17). DB's SWORD 009006 : même modèle que 009001.
- GREENILL CARD 009301, REDRIA CARD 009306 : genre 18, comme MAHU ; un modèle (178), une texture par carte (206, 211).
- Amplifier of Anti 030E17 + RECOVERY BARRIER → ANTI MERGE 01023B ; Shifta 030E18 + ASSIST BARRIER → SHIFTA MERGE 01023C ;
  Foie 030E1A + RED BARRIER → FOIE MERGE 01023E ; Gibarta 030E1E + BLUE BARRIER → GIBARTA MERGE 010243. Aucune condition.
- Gains : portée d'Anti et de Shifta +100 %, puissance de Foie et de Gibarta +30 %.

## Faits Ver.2
- `LockOn_configure_entry_for_action` (8C0D98CC) règle de la même façon les cibles de Shifta (13), Resta (15) et
  Anti (16), portée comprise. La liste part avec la commande.
- `init_params` de Foie 8C0B1448 et de Gibarta 8C0B1F5C : même forme que Barta.
- `item_texture_request` (8C19373C) prend le modèle sur un octet et la texture sur 32 bits. Avec ce lot : 247 modèles, 254 textures.

## Choix
- Classes : Rifle pour GUILTY LIGHT, Saber pour DB's SWORD, Slicer pour les cartes (phase 178).
- Codes DC : 000709, 00010A, 000509, 00050A ; amplificateurs 030E2D à 030E30 ; MERGE 010242 à 010245. Ids à la suite, 277 à 282.

## Critères
1. Douze objets, fiches, textes et modèles du GC ; tous les objets d'avant gardent leur code et leur id.
2. Tables (armes, combinaisons, gains) contrôlées contre le GC.
3. En jeu : les quatre armes tirent ou frappent, les quatre combinaisons se font.
4. Mesuré : portée × 2 pour Shifta et Anti seulement, Foie et Gibarta × 1,3 ; rien sans le bon MERGE.
