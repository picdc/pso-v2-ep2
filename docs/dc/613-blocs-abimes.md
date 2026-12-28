# 613 — Blocs abîmés en donnée (q180) ; chiffrage de q501 et q504 (phase 468)

_2026-12-28. Outils seuls, 0 octet de jeu. Suite du doc [611](611-gouvernement-ep1.md) §4._

## 1. La règle

Dans q180 (« 2-1 Infernal Cavern »), l'étiquette 0x1C (0x154D) n'est nommée par aucune instruction. Ses 107 octets sont abîmés :
`41 60 32` suivi d'un texte UTF-16. Le balayage linéaire les lit par hasard comme un `switch_call` vers 29 étiquettes au-delà de
la table (0x3DB3…). Le contrôle DC refusait la traduction.

- `quest216.broken_blocks` : un bloc [étiquette, suivante) **jamais nommé** dont un saut, un appel, un fil ou un switch vise une
  étiquette **au-delà de la table** devient une donnée, recopiée telle quelle. Appliqué après le balayage linéaire et après le
  découpage par étiquettes. Une étiquette vide de la table (q237) reste à `void_targets` ; une étiquette corrigée par
  `LABEL_FIXES` (5-3, 0x8A9 → 0x84F) n'en fait pas un bloc abîmé.
- `quest452.data_spans` (relecture du .bind DC) : même critère, par `jump_targets`.
- `quest452.LOT7` : q180 ajoutée.

## 2. Preuves

- Service complet : 44 quêtes, 145 fichiers. Les 43 déjà servies sont identiques à l'octet aux fichiers de `scratch/p458/ns`. Seuls
  les 3 fichiers de q9180 sont nouveaux.
- q180 à un joueur : réussie (étages 3 et 4, récompense reçue), 0 refus, tas au pire 985 632.
- Installé dans `scratch/p458/ns` ; sauvegarde avant dans `scratch/p458/ns-bak-468`.

## 3. Chiffrage, règle « un joueur et des PNJ »

Essais hors dépôt (`scratch/p468/chiffre*.py`, serveur `scratch/p468/ns-essai`). Rien n'est servi ni commité.

| Quête | Arrêt aujourd'hui | Ce qu'il faut | Essai | Coût |
|---|---|---|---|---|
| q504 « To the Deepest Blue -MA4 Venue- » | PNJ du Labo 0x26 salle 30 | PNJ de la ville du DC gardés tels quels : 0x26 (salles 30 et 80), 0x19 (salle 40), 0x28 (salle 80). Puis 0x33 `TObjNpcEnemy` aux Fonds marins, déjà dans la table de la zone 0x12 (phase 280, Côte de nuit) : à garder dans `zone199` | **finie à un joueur**, étage 10 (variante 20), 0 refus, tas au pire 273 888 ; pas de mésètas | outil seul : 4 entrées de `NPCS_457`, 0x33 gardé aux Fonds marins pour les quêtes. Environ 10 lignes. 0 octet de jeu |
| q501 « Maximum Attack E: VR » | `KeyError: 1` : téléporteur de boss à l'étage 1, sans arrivée | arrivées par quête : étage 1 → 0xE (Gal Gryphon, zone GC 0x20), étage 3 → 0xF (Olga Flow, 0x21) | à un joueur : étages 1, 3 et 14 joués, **Gal Gryphon présent** (photo), fin et mésètas. **L'étage 0xF est retiré** du .dat servi : au DC, l'étage 15 est le salon (Olga Flow est à l'étage 0xD du jeu libre, doc 313) | outil seul si l'arène d'Olga se charge par désignation sur un autre étage : renuméroter 0xF → 0xD dans le script et le .dat, arrivée 3 → 0xD. Environ 30 lignes + banc. À vérifier : Olga Flow créé sur un étage de quête désigné. Sinon, coût au jeu à chiffrer à part |

La mémoire ne bloque aucune des deux. q087 n'est pas chiffrée ici : la phase 446 (Objets) la sert, avec sa propre image.
