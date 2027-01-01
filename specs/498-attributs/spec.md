# Phase 498 — Attributs des monstres et confusion, comme sur GC

Demande de l'utilisateur : vérifier les attributs des monstres (Olga Flow montrait « Native »).

Relevé : chaque appel GC de l'écriture d'attribut (800195A0, champ +0x2E4) comparé à notre code. Écarts :

| Monstre | GC | Avant |
|---|---|---|
| Olga Flow, 1re forme (TBoss6Type1) | Dark | aucun |
| Mines d'Olga Flow, 1re forme (TBoss6Mine) | Dark | aucun |
| Mines d'Olga Flow, 2e forme (TBoss6MagMine) | Dark | Native |
| Pig Ray et Ul Ray (TBoss7Crawfish) | A.Beast | aucun |
| Gi Gue, Gibbles, Mericarol/Merikle/Mericus | bit 0x10 : insensibles à la confusion | confus possible |

Critères :

1. Les quatre attributs posés comme sur GC, après les paramètres de combat.
2. Gi Gue, Gibbles et Meri* : emplacement 56 de la vtable (inflict_confusion) vide. Rien d'autre ne change.
3. Suite complète verte ; essai en Flycast strict d'Olga Flow (fenêtre de cible « Dark ») si le banc le permet.
