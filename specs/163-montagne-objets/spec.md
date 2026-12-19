# Spec: Phase 163 — Objets de la Montagne

Demande de l'utilisateur (2026-12-19) : « Oui » à l'étape 2 de la Montagne : la porte et sa clé, les pièges, les vraies
caisses et l'anneau de soin.

## But
Remettre les objets du jeu GC dans `map_jungle04_00`, avec leurs modèles, leurs sons et leurs paramètres.

## Critères
1. Chaque type remis est créé, affiché et utilisable dans Flycast, sans plantage.
2. La porte s'ouvre par les vagues GC. Les pièges liés à un événement n'apparaissent qu'avec lui.
3. Rien n'est écrit dans les drapeaux de quête de la sauvegarde.
4. Les images 154 et 161 ne changent pas.

## Hors périmètre
Brouillard (0x0018), icônes radar (0x0027), capsule (0x0229), rochers et herbe, autres parcours, zone `jungle01`, console.
