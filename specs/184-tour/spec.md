# Spec: Phase 184 — La Tour

Demande de l'utilisateur (2026-12-20) : « La tour ». Doc prévue : `docs/dc/298-tour.md`.

## Constat
- Carte GC `map_jungle07`, zone 0x23 (35), cinq variantes `_00` à `_04`. Elle tient en mémoire (`docs/11-etude-ram.md`).
- **Le disque GC n'a aucun placement** pour elle : elle ne sert que dans deux quêtes officielles, n° 223 et 224. Leurs fichiers sont
  dans la copie locale de newserv (`system/quests/tower/`). Ils restent hors dépôt, comme les fichiers du disque.
- Étage 0x11 des deux quêtes : Tour. 223 : 52 ennemis, 233 objets. 224 : 66 ennemis, 290 objets.

| Type | Classe GC | Fabrique GC | État |
|---|---|---|---|
| 0x61 | `TObjEneRe2Flower` (Del Lily dans la Tour) | 800C4440 | classe dans la Ver.2, variante à vérifier |
| 0xD6, 0xD8, 0xDA | Mericarol, Gibbles, Gi Gue | — | faits (154, 167) |
| 0xDC | `TObjEneDellBiter`, `_Eff_Rush`, `_Eff_TpAbsorb1` | 80305BE4 | **à porter, lot A** |
| 0xDF | `TObjEneRecobox`, `TObjEneRecon`, `TObjEneReconBomb` | 8031F570 | **à porter, lot B** |
| 0xE0 | `TObjEneEpsilonBody`, `TObjEneEpsilonGuard`, base `TObjEneEpsilon` | 80361658 (4 enfants) | **à porter, lot C** |
| 0xE1 | `TObjEneIllGill`, `TObjIllGillKage` | 803678A4 | **à porter, lot D** |

Objets sans règle de conversion : 0x103, 0x105, 0x191, 0x193, 0x20F, 0x223, 0x2B9.

## Critères
1. La Tour se charge avec sa texture, sa lumière et sa musique, par une cinquième quête de la guilde.
2. Les placements des quêtes 223 et 224 apparaissent, monstres et vagues compris.
3. Les quatre nouveaux monstres se battent et meurent ; les enfants de Recobox et d'Epsilon ont leurs identifiants réservés.
4. La mémoire suffit ; les quatre quêtes précédentes marchent toujours.

## Hors périmètre
Scénario et dialogues des quêtes 223 et 224, objets rares, mode en ligne, console.
